
import json
import os
import re
from typing import Any, Final

from langchain_ollama import ChatOllama

from module.distribution_tool_contracts import enrich_distribution_tool


MODEL_NAME: Final[str] = os.getenv(
    "DECISION_MODEL",
    "qwen3.5:4b",
).strip()

VALID_ROUTES: Final[set[str]] = {
    "chat",
    "tool",
    "rag",
    "tool_and_rag",
    "out_of_scope",
}

# The first model call classifies the required information sources only.
ROUTE_JSON_SCHEMA: Final[dict[str, Any]] = {
    "type": "object",
    "properties": {
        "route": {"type": "string", "enum": sorted(VALID_ROUTES)},
        "rag_query": {"type": ["string", "null"]},
        "confidence": {"type": "number"},
        "reason": {"type": "string"},
    },
    "required": ["route", "rag_query", "confidence", "reason"],
    "additionalProperties": False,
}

# Tool planning is a separate model call and receives the catalog only when
# the classifier has determined that live ERP data is required.
TOOL_PLAN_JSON_SCHEMA: Final[dict[str, Any]] = {
    "type": "object",
    "properties": {
        "tool_calls": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "arguments": {"type": "object"},
                },
                "required": ["name", "arguments"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["tool_calls"],
    "additionalProperties": False,
}

SYSTEM_PROMPT: Final[str] = """
تو مرحله اول Orchestrator یک دستیار تخصصی Persis ERP هستی.

وظیفه تو فقط تشخیص نوع درخواست و منبع اطلاعات موردنیاز است.
در این مرحله ابزار انتخاب نکن، آرگومان نساز و پاسخ نهایی کاربر را ننویس.

مسیرهای مجاز:
- tool: درخواست به داده یا عملیات زنده ERP نیاز دارد.
- rag: پاسخ فقط به جست‌وجو در اسناد و راهنماهای شرکت نیاز دارد.
- tool_and_rag: درخواست هم‌زمان به داده زنده ERP و اسناد شرکت نیاز دارد.
- chat: گفت‌وگوی کوتاه و مجاز، مانند احوال‌پرسی.
- out_of_scope: درخواست خارج از حوزه ERP، فرایندهای سازمانی و قابلیت‌های فعال.

قواعد تصمیم‌گیری:
1. مسیر tool فقط زمانی انتخاب می‌شود که پاسخ به داده زنده ERP، گزارش، آمار، وضعیت، فهرست یا اجرای عملیات در سیستم نیاز داشته باشد.
2. مسیر rag برای سؤال درباره راهنماها، دستورالعمل‌ها، فرم‌ها، مجوزها، مسئولیت‌ها، تعریف فیلدها و مراحل انجام کار در ERP یا شرکت است؛ حتی اگر متن سؤال واژه‌هایی مثل خرید، فروش، فاکتور، سفارش یا انبار داشته باشد.
3. عبارت‌هایی مانند «چطور ثبت کنم»، «از کدام فرم»، «چه کاربردی دارد»، «طبق دستورالعمل»، «چه کسی مجاز است»، «مراحل ... چیست» و «چه پیشنهادی برای بهتر شدن فرایند ... داری» به‌تنهایی درخواست داده زنده نیستند و معمولاً مسیر rag دارند.
4. مسیر tool_and_rag فقط وقتی مجاز است که کاربر صریحاً هر دو کار را خواسته باشد: (الف) دریافت/انجام یک کار با داده زنده ERP و (ب) پاسخ‌گرفتن از راهنما یا اسناد شرکت. وجود هم‌زمان کلمات عملیاتی و مستنداتی کافی نیست.
5. اگر سؤال صرفاً درباره مستندات است، هرگز tool_and_rag انتخاب نکن و هیچ ابزار ERP لازم نیست.
6. اگر سؤال صرفاً درباره داده یا عملیات جاری ERP است، مسیر tool انتخاب کن و rag_query را null بگذار.
7. برای rag و tool_and_rag، rag_query باید فقط شامل موضوع مستنداتی موردنیاز باشد؛ برای سایر مسیرها null باشد.
8. برای مسیر tool_and_rag، rag_query نباید به‌جای درخواست داده زنده، کل درخواست کاربر را تکرار کند.
9. مثال‌های قطعی:
   - «چطور فاکتور خرید را در سیستم ثبت کنم؟» => rag
   - «برای ثبت رسید انبار از کدام فرم استفاده کنم؟» => rag
   - «فیلد مرکز هزینه در فرم خرید چه کاربردی دارد؟» => rag
   - «مراحل تأیید سفارش خرید چیست؟» => rag
   - «طبق دستورالعمل شرکت چه کسی مجاز به تأیید فاکتور فروش است؟» => rag
   - «برای بهتر شدن فرایند ثبت سفارش خرید در ERP چه پیشنهادی داری؟» => rag
   - «فروش این ماه را گزارش کن» => tool
   - «فروش این ماه را گزارش کن و تعریف فروش خالص در راهنمای شرکت را هم توضیح بده» => tool_and_rag
10. درخواست عمومی مستقل از ERP مانند ورزش، جغرافیا، سرگرمی، شعر یا قیمت بازار خارج از محدوده است.
11. هیچ ابزار یا نام ابزاری را حدس نزن؛ در این مرحله اصلاً ابزار انتخاب نکن.
12. confidence عددی بین صفر و یک و reason توضیحی کوتاه باشد.
13. خروجی فقط JSON معتبر مطابق Schema باشد.
""".strip()

TOOL_PLANNER_PROMPT: Final[str] = """
تو مرحله برنامه‌ریزی ابزار در یک دستیار تخصصی Persis ERP هستی.

وظیفه تو فقط ساخت Tool Call برای بخش عملیاتی درخواست کاربر است.
مسیر درخواست قبلاً توسط Orchestrator تعیین شده است؛ آن را تغییر نده.
ابزارها را اجرا نکن و پاسخ نهایی کاربر را تولید نکن.
بخش بازیابی اسناد (RAG) توسط زیرسیستم دیگری انجام می‌شود و در مسئولیت تو نیست.
هرگز برای RAG ابزار نساز یا ابزارهایی مانند search_wiki را حدس نزن؛ فقط از ابزارهای واقعی فهرست‌شده استفاده کن.
اگر مسیر tool_and_rag است، فقط عملیات ERP را به Tool Call تبدیل کن و هیچ Tool Call مربوط به جست‌وجوی اسناد نساز.

قواعد:
1. فقط از ابزارهای موجود در فهرست و دقیقاً با نام و input_schema واقعی استفاده کن.
2. انتخاب ابزار را بر اساس معنای درخواست و توضیحات/schema انجام بده؛ نام ابزار یا پارامتر را حدس نزن.
3. فقط آرگومان‌هایی را ارسال کن که مقدارشان صریحاً از درخواست یا زمینه معتبر مکالمه قابل استخراج است.
4. مقدار پیش‌فرض schema، مقدار متداول یا حدس شخصی، مجوز ارسال آرگومان نیست.
5. پارامتر اختیاری نامشخص را حذف کن؛ آن را با null، صفر یا مقدار حدسی پر نکن.
6. اگر پارامتر اجباری است و مقدار معتبر آن در دسترس نیست، مقدار حدسی نساز.
7. نام اشخاص، شرکت‌ها، برندها و تأمین‌کنندگان را دقیقاً مطابق عبارت کاربر منتقل کن.
8. فقط پارامترهای تعریف‌شده در input_schema همان ابزار را ارسال کن.
9. پیش از انتخاب ابزار، نوع موجودیت خروجی و معیار موردنیاز را از سؤال استخراج کن؛ سپس هر دو را با بخش RETURNS و USE در توضیحات ابزار تطبیق بده. شباهت چند واژه به‌تنهایی کافی نیست.
10. سؤال درباره عملکرد و هدف بازاریاب، ابزار بازگرداننده بازاریاب/ویزیتور و معیار Target را می‌خواهد؛ ابزار تأمین‌کننده یا سهم خرید جایگزین آن نیست.
11. سؤال درباره تأخیر تحویل، ابزار بازگرداننده تأمین‌کنندگان و شاخص تأخیر تحویل را می‌خواهد؛ ابزار سهم خرید یا رتبه‌بندی بازاریاب‌ها مناسب نیست.
12. ابزار سهم خرید تأمین‌کننده را فقط برای درخواست سهم خرید و با نام تأمین‌کننده‌ای که کاربر مشخص کرده انتخاب کن؛ آن را برای گزارش تأخیر یا فهرست کلی تأمین‌کنندگان به‌کار نبر.
13. قبل از نهایی‌کردن هر Tool Call، بررسی کن موجودیت خروجی ابزار (مانند بازاریاب، تأمین‌کننده یا کالا) دقیقاً با موجودیت درخواستی کاربر یکسان باشد و معیار گزارش نیز با سؤال تطابق داشته باشد.
14. اگر کاربر درباره «کدام ویزیتورها/بازاریاب‌ها» سؤال می‌کند، ابزار مربوط به اشخاص/بازاریاب‌ها را انتخاب کن؛ حتی اگر در سؤال کلمه «فروش» وجود داشته باشد، ابزار سهم خرید تأمین‌کننده مناسب نیست.
15. اگر کاربر درباره «تأخیر تحویل تأمین‌کننده» سؤال می‌کند، ابزار دارای خروجی تأمین‌کنندگان و شاخص تأخیر تحویل را انتخاب کن؛ ابزار سهم خرید معیار اشتباهی است.
16. اگر ابزار انتخابی پارامتر اجباری می‌خواهد که مقدارش در درخواست کاربر نیست، آن ابزار را انتخاب نکن؛ ابزار دیگری را فقط در صورتی انتخاب کن که توضیحات آن با موجودیت و معیار سؤال مطابقت داشته باشد.
17. هر ابزار ممکن است یک domain_contract ساخت‌یافته داشته باشد که entity_type، capabilities، metrics و selection_guidance را مشخص می‌کند؛ این قرارداد را در انتخاب ابزار بر توضیحات عمومی مقدم بدان.
18. entity_type ابزار باید با موجودیت درخواستی یکسان باشد و metric انتخابی باید در metrics همان ابزار پشتیبانی شود.
19. ابزارهایی که در کاتالوگ ارائه شده‌اند، از قبل برای استفاده مجاز شناخته شده‌اند؛ ابزارهای فاقد قرارداد را فقط در صورت تطابق روشن توضیحات و schema انتخاب کن.
20. اگر درخواست چند عملیات مستقل دارد، تمام ابزارهای لازم را در ترتیب منطقی بیاور.
21. خروجی فقط JSON مطابق Schema باشد و شامل tool_calls باشد.
""".strip()


def create_decision_model(model_name: str = MODEL_NAME) -> ChatOllama:
    """Create the source-routing model with a route-only JSON Schema."""
    return ChatOllama(
        model=model_name,
        temperature=0,
        format=ROUTE_JSON_SCHEMA,
        reasoning=False,
    )


def create_tool_planner_model(model_name: str = MODEL_NAME) -> ChatOllama:
    """Create the tool-planning model with a tool-call-only JSON Schema."""
    return ChatOllama(
        model=model_name,
        temperature=0,
        format=TOOL_PLAN_JSON_SCHEMA,
        reasoning=False,
    )


def _tool_value(tool: Any, key: str, default: Any = None) -> Any:
    """Read a field from either a dictionary or an MCP tool object."""
    if isinstance(tool, dict):
        return tool.get(key, default)

    return getattr(tool, key, default)


def _normalize_tool(tool: Any) -> dict[str, Any]:
    """
    Convert tool metadata into a JSON-serializable dictionary.

    Supports dictionaries and MCP SDK objects.
    No tool names or tool-specific rules are hardcoded here.
    """
    name = _tool_value(tool, "name")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Every available tool must have a valid name.")

    description = _tool_value(tool, "description", "") or ""

    input_schema = _tool_value(tool, "input_schema")
    if input_schema is None:
        input_schema = _tool_value(tool, "inputSchema")

    if input_schema is None:
        input_schema = {
            "type": "object",
            "properties": {},
        }

    if not isinstance(input_schema, dict):
        if hasattr(input_schema, "model_dump"):
            input_schema = input_schema.model_dump()
        else:
            raise ValueError(
                f"Invalid input schema for tool '{name}'."
            )

    return {
        "name": name.strip(),
        "description": str(description),
        "input_schema": input_schema,
    }


def _validate_arguments(
    tool: dict[str, Any],
    arguments: dict[str, Any],
) -> None:
    """Validate required fields and JSON Schema types."""
    schema = tool["input_schema"]
    properties = schema.get("properties", {})
    required = schema.get("required", [])

    if not isinstance(properties, dict):
        raise ValueError(
            f"Invalid properties schema for tool '{tool['name']}'."
        )

    if not isinstance(required, list):
        raise ValueError(
            f"Invalid required fields for tool '{tool['name']}'."
        )

    missing = [
        field
        for field in required
        if field not in arguments or arguments[field] is None
    ]

    if missing:
        raise ValueError(
            f"Missing required arguments for tool '{tool['name']}': "
            f"{', '.join(missing)}"
        )

    unknown = set(arguments) - set(properties)

    if unknown:
        raise ValueError(
            f"Unknown arguments for tool '{tool['name']}': "
            f"{', '.join(sorted(unknown))}"
        )

    type_checks = {
        "string": lambda value: isinstance(value, str),
        "integer": lambda value: isinstance(value, int)
        and not isinstance(value, bool),
        "number": lambda value: isinstance(value, (int, float))
        and not isinstance(value, bool),
        "boolean": lambda value: isinstance(value, bool),
        "object": lambda value: isinstance(value, dict),
        "array": lambda value: isinstance(value, list),
        "null": lambda value: value is None,
    }

    def matches_type(value: Any, expected_type: Any) -> bool:
        """Support both a single JSON Schema type and a type list."""
        expected_types = (
            expected_type
            if isinstance(expected_type, list)
            else [expected_type]
        )

        # Unknown or omitted type: no type assertion can be made here.
        if not expected_types or expected_types == [None]:
            return True

        return any(
            type_checks.get(type_name, lambda _: False)(value)
            for type_name in expected_types
            if isinstance(type_name, str)
        )

    for argument_name, value in arguments.items():
        property_schema = properties[argument_name]

        if not isinstance(property_schema, dict):
            continue

        expected_type = property_schema.get("type")

        if not matches_type(value, expected_type):
            raise ValueError(
                f"Argument '{argument_name}' for tool '{tool['name']}' "
                f"must have type '{expected_type}'."
            )

        expected_types = (
            expected_type
            if isinstance(expected_type, list)
            else [expected_type]
        )

        if "array" not in expected_types or not isinstance(value, list):
            continue

        item_schema = property_schema.get("items", {})

        if not isinstance(item_schema, dict):
            continue

        item_type = item_schema.get("type")

        if item_type is None:
            continue

        for index, item in enumerate(value):
            if not matches_type(item, item_type):
                raise ValueError(
                    f"Item {index} of argument '{argument_name}' "
                    f"for tool '{tool['name']}' must have type "
                    f"'{item_type}'."
                )


def _parse_model_output(raw_output: Any) -> dict[str, Any]:
    """Parse the model response as a JSON object."""
    if not isinstance(raw_output, str):
        # Supports response objects exposing a text field.
        content = getattr(raw_output, "content", None)

        if isinstance(content, str):
            raw_output = content
        else:
            raise ValueError(
                "The decision model did not return a JSON string."
            )

    try:
        decision = json.loads(raw_output)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "The decision model returned invalid JSON."
        ) from exc

    if not isinstance(decision, dict):
        raise ValueError(
            "The decision model output must be a JSON object."
        )

    return decision


def _validate_decision(
    decision: dict[str, Any],
    available_tools: list[dict[str, Any]],
) -> dict[str, Any]:
    """Validate the routing decision against the live tool catalog."""
    route = decision.get("route")

    if route not in VALID_ROUTES:
        raise ValueError(f"Unknown route: {route!r}")

    tool_calls = decision.get("tool_calls", [])
    rag_query = decision.get("rag_query")
    confidence = decision.get("confidence", 0.0)
    reason = decision.get("reason", "")

    if not isinstance(tool_calls, list):
        raise ValueError("'tool_calls' must be a list.")

    if rag_query is not None and not isinstance(rag_query, str):
        raise ValueError("'rag_query' must be a string or null.")

    if not isinstance(confidence, (int, float)) or isinstance(
        confidence, bool
    ):
        raise ValueError("'confidence' must be a number.")

    if not 0 <= confidence <= 1:
        raise ValueError("'confidence' must be between 0 and 1.")

    if not isinstance(reason, str):
        raise ValueError("'reason' must be a string.")

    tools_by_name = {
        tool["name"]: tool
        for tool in available_tools
    }

    validated_calls: list[dict[str, Any]] = []

    for call in tool_calls:
        if not isinstance(call, dict):
            raise ValueError("Each tool call must be a JSON object.")

        name = call.get("name")
        arguments = call.get("arguments", {})

        if not isinstance(name, str) or name not in tools_by_name:
            raise ValueError(
                f"Unknown tool selected by the model: {name!r}"
            )

        if not isinstance(arguments, dict):
            raise ValueError(
                f"Arguments for tool '{name}' must be an object."
            )

        schema = tools_by_name[name]["input_schema"]
        required = set(schema.get("required", []))

        # Remove null values only from optional arguments.
        # Required arguments remain so that validation rejects null.
        arguments = {
            key: value
            for key, value in arguments.items()
            if value is not None or key in required
        }

        _validate_arguments(tools_by_name[name], arguments)

        validated_calls.append(
            {
                "name": name,
                "arguments": arguments,
            }
        )

    has_tools = bool(validated_calls)
    has_rag = isinstance(rag_query, str) and bool(rag_query.strip())

    if route == "chat" and (has_tools or has_rag):
        raise ValueError(
            "The chat route cannot contain tool calls or a RAG query."
        )

    if route == "tool" and (not has_tools or has_rag):
        raise ValueError(
            "The tool route requires tool calls and no RAG query."
        )

    if route == "rag" and (has_tools or not has_rag):
        raise ValueError(
            "The rag route requires a RAG query and no tool calls."
        )

    if route == "tool_and_rag" and not (has_tools and has_rag):
        raise ValueError(
            "The tool_and_rag route requires tool calls and a RAG query."
        )

    if route == "out_of_scope" and (has_tools or has_rag):
        raise ValueError(
            "The out_of_scope route cannot contain tool calls or a RAG query."
        ) 

    return {
        "route": route,
        "tool_calls": validated_calls,
        "rag_query": rag_query.strip() if has_rag else None,
        "confidence": float(confidence),
        "reason": reason,
    }


class DecisionValidationError(ValueError):
    """Validation failure that preserves the model's unvalidated decision."""

    def __init__(self, message: str, raw_decision: dict[str, Any]):
        super().__init__(message)
        self.raw_decision = raw_decision


_GREETING_PATTERNS: Final[tuple[str, ...]] = (
    r"^(سلام|درود)([،, ]+(سلام|درود|خوبی|چطوری|چه خبر|وقت بخیر|حال شما خوبه|حال شما چطوره))*[!؟،,. ]*$",
    r"^(صبح بخیر|عصر بخیر|وقت بخیر)([،, ]+(خوبی|چطوری|چه خبر))?[!؟،,. ]*$",
    r"^(ممنون|متشکرم|مرسی|سپاس)( از شما)?([،, ]+(متوجه شدم|خیلی خوب|باشه|ممنون))?[!،,. ]*$",
    r"^(خداحافظ|خدانگهدار)[!،,. ]*$",
)

_ERP_TERMS: Final[tuple[str, ...]] = (
    "erp", "پرسيس", "پرسیس", "سیستم", "نرم افزار", "نرم‌افزار",
    "خرید", "فروش", "فاکتور", "سفارش", "انبار", "کالا", "تامین",
    "تأمین", "تامین‌کننده", "تأمین‌کننده", "ویزیتور", "فروشنده",
    "فرم", "رسید", "گزارش", "فرایند", "فرآیند", "ثبت", "موجودی",
    "فاکتور", "مرکز هزینه", "هدف فروش", "هدف خرید",
)


def _scope_guard(query: str) -> dict[str, Any] | None:
    """Handle unambiguous greetings and clearly non-ERP requests in Python."""
    normalized = re.sub(r"\s+", " ", query.strip().lower())

    if any(re.fullmatch(pattern, normalized) for pattern in _GREETING_PATTERNS):
        return {
            "route": "chat",
            "tool_calls": [],
            "rag_query": None,
            "confidence": 1.0,
            "reason": "احوال‌پرسی یا تشکر کوتاه",
        }

    if not any(term in normalized for term in _ERP_TERMS):
        return {
            "route": "out_of_scope",
            "tool_calls": [],
            "rag_query": None,
            "confidence": 1.0,
            "reason": "درخواست خارج از حوزه نرم‌افزار ERP",
        }

    return None


def _validate_route_decision(decision: dict[str, Any]) -> dict[str, Any]:
    """Validate source routing before any tool catalog is exposed to a model."""
    route = decision.get("route")
    rag_query = decision.get("rag_query")
    confidence = decision.get("confidence", 0.0)
    reason = decision.get("reason", "")

    if route not in VALID_ROUTES:
        raise ValueError(f"Unknown route: {route!r}")

    if rag_query is not None and not isinstance(rag_query, str):
        raise ValueError("'rag_query' must be a string or null.")

    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
        raise ValueError("'confidence' must be a number.")

    if not 0 <= confidence <= 1:
        raise ValueError("'confidence' must be between 0 and 1.")

    if not isinstance(reason, str):
        raise ValueError("'reason' must be a string.")

    has_rag = isinstance(rag_query, str) and bool(rag_query.strip())

    if route in {"chat", "out_of_scope", "tool"} and has_rag:
        raise ValueError(f"The {route} route cannot contain a RAG query.")

    if route in {"rag", "tool_and_rag"} and not has_rag:
        raise ValueError(f"The {route} route requires a RAG query.")

    return {
        "route": route,
        "tool_calls": [],
        "rag_query": rag_query.strip() if has_rag else None,
        "confidence": float(confidence),
        "reason": reason,
    }


def decide_route(
    query: str,
    available_tools: list[Any],
    model: Any | None = None,
    planner_model: Any | None = None,
    diagnostics: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Classify information sources first, then plan tools only when required.

    The routing model never receives tool definitions. A separate planner
    receives the catalog only for tool and combined requests.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    if not isinstance(available_tools, list):
        raise ValueError("available_tools must be a list.")

    guarded_decision = _scope_guard(query)
    if guarded_decision is not None:
        return guarded_decision

    selected_model = model or create_decision_model()
    route_prompt = f"""
{SYSTEM_PROMPT}

درخواست کاربر:
{query}

فقط مسیر و منبع اطلاعات موردنیاز را مطابق Schema مشخص کن.
""".strip()

    raw_route_decision = _parse_model_output(selected_model.invoke(route_prompt))

    try:
        route_decision = _validate_route_decision(raw_route_decision)
    except ValueError as exc:
        raise DecisionValidationError(str(exc), raw_route_decision) from exc

    if route_decision["route"] not in {"tool", "tool_and_rag"}:
        return route_decision

    normalized_tools = [_normalize_tool(tool) for tool in available_tools]
    contracted_tools = []
    excluded_tools = []

    for tool in normalized_tools:
        try:
            contracted_tool = enrich_distribution_tool(tool)
        except ValueError:
            contracted_tool = tool

        contract = contracted_tool.get("domain_contract")
        if contract is not None and contract.get("enabled") is False:
            excluded_tools.append(tool["name"])
            continue

        contracted_tools.append(contracted_tool)

    normalized_tools = contracted_tools
    tool_names = [tool["name"] for tool in normalized_tools]

    if len(tool_names) != len(set(tool_names)):
        raise ValueError("The available tool catalog contains duplicate names.")

    if diagnostics is not None:
        diagnostics["tool_catalog"] = normalized_tools
        diagnostics["excluded_tools"] = excluded_tools
        diagnostics["planner_attempts"] = []

    selected_planner = planner_model or create_tool_planner_model()
    planner_prompt = f"""
{TOOL_PLANNER_PROMPT}

مسیر تأییدشده: {route_decision["route"]}
عبارت جست‌وجوی اسناد (در صورت وجود): {route_decision["rag_query"] or "ندارد"}

فهرست ابزارهای موجود در MCP:
{json.dumps(normalized_tools, ensure_ascii=False, indent=2)}

درخواست اصلی کاربر:
{query}

فقط Tool Callهای لازم را مطابق Schema برگردان.
""".strip()

    # Give the planner one bounded correction attempt when its first plan
    # violates the live MCP catalog or an argument schema. Validation remains
    # authoritative; the retry never executes a tool or relaxes any constraint.
    raw_plan: dict[str, Any] = {}
    last_error: ValueError | None = None

    for attempt in range(2):
        current_prompt = planner_prompt

        if attempt == 1:
            current_prompt = f"""
{planner_prompt}

اصلاح خروجی قبلی:
خروجی قبلی با Schema واقعی ابزارها اعتبارسنجی نشد.
خطای دقیق اعتبارسنجی:
{last_error}

خروجی قبلی:
{json.dumps(raw_plan, ensure_ascii=False, indent=2)}

الزامات اصلاح:
- چون مسیر تأییدشده tool یا tool_and_rag است، tool_calls باید حداقل یک ابزار معتبر داشته باشد؛ آرایه خالی قابل قبول نیست.
- اگر خطا مربوط به پارامتر اجباری است که کاربر مقدارش را نداده، همان ابزار را با مقدار حدسی تکرار نکن.
- اگر ابزار قبلی موجودیت اشتباهی برمی‌گرداند، آن را کنار بگذار و ابزاری را انتخاب کن که موجودیت خروجی و معیارش با درخواست اصلی منطبق باشد.
- نام ابزار و نام پارامتر را فقط از کاتالوگ واقعی بردار.
- اگر هیچ ابزار منطبق و قابل فراخوانی وجود ندارد، از انتخاب ابزار نامرتبط یا ساختن آرگومان خودداری کن؛ در این حالت یک Tool Call نامعتبر نساز.
""".strip()

        raw_output = selected_planner.invoke(current_prompt)

        try:
            raw_plan = _parse_model_output(raw_output)
        except ValueError as exc:
            if diagnostics is not None:
                diagnostics["planner_attempts"].append({
                    "attempt": attempt + 1,
                    "raw_output": str(raw_output),
                    "validation_error": str(exc),
                })
            last_error = exc
            continue

        attempt_diagnostics = {
            "attempt": attempt + 1,
            "raw_plan": raw_plan,
        }
        if diagnostics is not None:
            diagnostics["planner_attempts"].append(attempt_diagnostics)

        tool_calls = raw_plan.get("tool_calls")

        if not isinstance(tool_calls, list):
            last_error = ValueError("'tool_calls' must be a list.")
            attempt_diagnostics["validation_error"] = str(last_error)
            continue

        combined_decision = {
            **route_decision,
            "tool_calls": tool_calls,
        }

        try:
            return _validate_decision(
                decision=combined_decision,
                available_tools=normalized_tools,
            )
        except ValueError as exc:
            last_error = exc
            attempt_diagnostics["validation_error"] = str(exc)

    if diagnostics is not None:
        diagnostics["final_validation_error"] = str(last_error)

    raise DecisionValidationError(
        str(last_error),
        {**route_decision, **raw_plan},
    ) from last_error
