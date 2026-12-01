# نقشه مهاجرت از کد فعلی

نسخه: 0.1.0  
وضعیت: پیش‌نویس مبتنی بر بررسی Read-only کد فعلی

## 1. قواعد مهاجرت

- بازنویسی یک‌باره انجام نمی‌شود.
- ساختار مقصد به‌تدریج ایجاد می‌شود.
- تا وقتی Adapter و تست جایگزین آماده نشده، مسیر فعلی حذف نمی‌شود.
- هر تغییر باید تست واحد یا Integration مستقل داشته باشد.
- تست‌های Live از تست‌های پیش‌فرض جدا می‌شوند.
- تست مخرب نباید داده واقعی را حذف کند.
- Authentication/Authorization در این مرحله فعال نمی‌شود.
- هیچ تستی بدون اجرای واقعی نباید به‌عنوان پاس‌شده گزارش شود.

## 2. نگاشت فایل‌ها

| فایل فعلی | مسئولیت فعلی/مشاهده‌شده | مقصد پیشنهادی | اقدام |
|---|---|---|---|
| `conversation_module.py` | چرخه فعلی مکالمه و فراخوانی تصمیم/اجرا | `application/conversation/` | تبدیل تدریجی به Conversation Manager؛ ابتدا جداسازی orchestration از persistence |
| `conversation_model.py` | مدل مکالمه | `domain/conversations/` | توسعه Conversation و ConversationState |
| `message_model.py` | مدل پیام | `domain/conversations/` | حفظ و استانداردسازی Message |
| `decision_module.py` | انتخاب مسیر/ابزار و استخراج پارامتر | `application/orchestration/` و `planning/` | تفکیک Understanding، Candidate Retrieval و Planner |
| `context_module.py` | ترکیب تاریخچه، Memory و RAG | `application/context/` | تبدیل خروجی متنی به Context ساختاریافته با Provenance |
| `generator_module.py` | تولید پاسخ | `application/response/` | حفظ؛ ورودی آن باید ExecutionResult و SourceReference باشد |
| `mcp_tool_executor_module.py` | کاتالوگ، تصمیم، Validation و اجرای MCP در یک ماژول | `application/execution/` و `domain/tools/` | تفکیک Registry، Validator، Policy و Executor |
| `tool_module.py` | Wrapper وابسته به MCP | `domain/tools/` + Provider adapter | تبدیل به قرارداد Provider-neutral |
| `mcp_module.py` | مدیریت اتصال و Session MCP | `infrastructure/mcp/erp/` | حفظ lifecycle؛ اصلاح cleanup و مدیریت خطا در فاز مربوط |
| `mcp_client.py` | مسیر جداگانه tool-calling مستقیم | تست/نمونه آزمایشی | خارج‌کردن از مسیر اصلی؛ هیچ فراخوانی مستقیم مدل به MCP مجاز نیست |
| `chat_memory_module.py` | ذخیره JSON تاریخچه | `infrastructure/persistence/` | انتقال تدریجی به Repository تراکنشی |
| `long_memory_module.py` | ذخیره JSON حافظه بلندمدت | `infrastructure/persistence/` | تفکیک User Memory از State و History |
| `mem0_memory_module.py` | آزمایش Mem0 | `infrastructure/memory/` | ارزیابی؛ هنوز جایگزین مسیر فعال فرض نمی‌شود |
| `user_fact_model.py` | مدل Fact کاربر | `domain/memory/` | حفظ و افزودن Provenance/Confidence/Expiry در صورت نیاز |
| `fact_extractor_module.py` | استخراج Fact | `application/memory/` | حفظ با تست کیفیت و قواعد تأیید |
| `embedding_module.py` | Embedding | `infrastructure/rag/embedding/` | حفظ Provider فعلی پشت Interface |
| `rag_module.py` | Parsing/Index/Retrieval | `infrastructure/rag/` | تفکیک Ingestion و Retrieval |
| `ui/streamlit_app.py` | UI مستقیم متصل به ماژول‌ها | `ui/` | حفظ فعلی؛ بعداً مصرف‌کننده API و AssistantResponse شود |
| `api/main.py`, `api/models.py`, `api/routes/chat.py` | فایل‌های فعلاً خالی | `api/` | طراحی بر اساس قراردادها؛ پیاده‌سازی در فاز API/UI |
| `test/*` | تست واحد، Live و دستی در یک مجموعه | `tests/` | دسته‌بندی و ایزوله‌سازی تدریجی |

## 3. ریسک‌ها و اصلاحات پیش از توسعه

1. تست چندکاربره حافظه که فایل‌های JSON واقعی را حذف می‌کند باید به tmp_path یا دیتابیس تستی منتقل شود؛ اجرای فعلی آن روی داده واقعی ایمن نیست.
2. تست‌های Live و وابسته به Ollama/MCP باید از تست‌های سریع واحد جدا شوند.
3. مسیر مستقیم tool-calling در `mcp_client.py` نباید در Runtime اصلی استفاده شود.
4. JSON read-modify-write برای History/Memory با درخواست‌های هم‌زمان ایمن نیست؛ پیش از افزایش concurrency باید Repository تراکنشی جایگزین شود.
5. Context باید منبع و نوع داده را حفظ کند؛ متن خام RAG/تیکت نباید با دستورهای قابل اعتماد ادغام شود.
6. در بررسی قبلی، مقدار پیش‌فرض شبیه JWT در سورس `mcp_module.py` و `mcp_client.py` مشاهده شد. اگر Credential واقعی یا هنوز معتبر است باید خارج از کد مدیریت و در صورت لزوم باطل شود؛ این سند هیچ مقدار محرمانه‌ای را بازنشر نمی‌کند. فعال‌سازی Auth در این فاز انجام نمی‌شود.
7. قراردادهای فعلی MCP برای همه ابزارها output schema مشخصی ارائه نمی‌کردند؛ Adapter داخلی باید خروجی را نرمال‌سازی و اعتبارسنجی کند.

## 4. ترتیب تغییرات پس از تأیید فاز صفر

### گام A — تست و قرارداد پایه
- تثبیت مدل‌های Pydantic برای AssistantResponse، Plan، PlanAction، ToolDefinition و ExecutionResult
- تست Schema و serialization
- دسته‌بندی تست‌های موجود
- ایمن‌سازی تست‌های مخرب

### گام B — State و Persistence
- Repository interface
- پیاده‌سازی ذخیره‌سازی تراکنشی
- مهاجرت History/State/Memory
- تست concurrency و isolation

### گام C — Tool Registry و Execution
- Provider-neutral ToolDefinition
- Adapter برای MCP ERP
- Plan Validator
- Executor
- تست جلوگیری از اجرای Tool خارج از Plan

### گام D — Orchestration
- Planner مجزا
- Clarification state
- Confirmation flow
- تست چندنوبتی و multi-action

### گام E — RAG و Ticketing
- RAG ingestion/retrieval مستقل
- Provider مستقل Ticketing MCP
- تست provenance و sync
- تست دسترسی شبیه‌سازی‌شده

## 5. معیار تکمیل هر PR

هر PR باید شامل:
- هدف و دلیل تغییر
- فایل‌های تغییرکرده
- قرارداد یا رفتار تغییرکرده
- تست‌های اضافه‌شده
- فرمان اجرای تست
- نتیجه واقعی تست
- ریسک و روش بازگشت

هیچ تغییر ساختاری بزرگ در یک PR واحد ادغام نشود.


## 6. ملاحظات مهاجرت به پلتفرم چندحوزه‌ای

مهاجرت ابتدا برای Domain فعلی پخش انجام می‌شود؛ اما قراردادها از ابتدا Domain-neutral طراحی می‌شوند.

### گام F — استخراج Domain Package پخش
- تعریف DomainManifest برای distribution
- تعریف Capabilityهای اولیه: Sales، Purchase، Marketing، Inventory و سایر موارد پس از فهرست‌برداری
- انتقال واژگان، قواعد، Prompt Fragments، Tool Definitions و Workflowهای تخصصی از Core به Domain Package
- نگاشت ابزارهای ERP MCP فعلی به Capabilityهای پخش
- اتصال Ticketing MCP به‌عنوان Integration مستقل؛ مالکیت و تنظیمات آن در Domain Package مشخص می‌شود.
- تعریف Knowledge Profile و Evaluation Dataset پخش

### گام G — اثبات قابلیت تعویض حوزه
- ساخت Domain Package نمونه دوم (مثلاً Insurance) در حد قرارداد و Fixtureهای تست، بدون نیاز به اتصال واقعی بیمه در این فاز
- تست بارگذاری هر Domain در نصب مجزا
- تست اینکه Core برای Domain جدید نیازمند شرط hard-coded یا تغییر منطق نیست
- تست ردکردن Tool/Plan متعلق به Domain ناسازگار
- تست اینکه درخواست خارج از Capabilityهای Domain فعال به ابزار مشابه حوزه دیگر منحرف نمی‌شود

### اصول مهم
- در یک نصب، Domainهای متعدد با هم فعال نمی‌شوند.
- Capabilityهای متعدد درون Domain فعال مجازند.
- Domain Package نباید منطق تراکنشی Conversation/Planning/Execution را کپی کند.
- Provider Adapter نباید قواعد تخصصی کسب‌وکار را در خود پنهان کند.
- هر Domain باید Evaluation Dataset مستقل داشته باشد؛ موفقیت در ارزیابی پخش تضمین‌کننده کیفیت در بیمه نیست.
