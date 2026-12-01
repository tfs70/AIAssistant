# مدل‌ها و قراردادهای بین لایه‌ای

نسخه: 0.1.0  
وضعیت: پیش‌نویس

این سند قرارداد مفهومی و زبان‌مستقل را مشخص می‌کند. نام فیلدها و Enumها می‌توانند در پیاده‌سازی Python به همین شکل استفاده شوند؛ جزئیات نهایی پس از بازبینی تأیید می‌شود.

## 1. قراردادهای پایه

### 1.1 UserContext

زمینه کاربر در طول یک درخواست:

| فیلد | نوع مفهومی | توضیح |
|---|---|---|
| user_id | string | شناسه کاربر؛ فعلاً آزمایشی |
| roles | string[] | نقش‌های شبیه‌سازی‌شده، در صورت نیاز تست |
| tenant_ids | string[] | Tenantهای شبیه‌سازی‌شده |
| branch_ids | string[] | شعبه‌های شبیه‌سازی‌شده |
| department_ids | string[] | واحدهای شبیه‌سازی‌شده |
| permissions | string[] | مجوزهای آزمایشی |
| identity_source | enum | در نسخه فعلی `test` |

**محدودیت:** این مدل در نسخه فعلی مرز معماری است، نه اثبات هویت. داده‌ای که از UI یا Request می‌آید معتبرسازی هویتی نشده است.

### 1.2 Conversation

| فیلد | نوع | توضیح |
|---|---|---|
| conversation_id | UUID/string | شناسه پایدار مکالمه |
| user_id | string | مالک مکالمه |
| status | ConversationStatus | وضعیت مکالمه |
| created_at / updated_at | datetime | زمان‌ها |
| title | string? | عنوان نمایشی |

### 1.3 Message

| فیلد | نوع | توضیح |
|---|---|---|
| message_id | UUID/string | شناسه پیام |
| conversation_id | UUID/string | مکالمه مربوط |
| role | enum | system/user/assistant/tool |
| content | string یا structured content | محتوا |
| created_at | datetime | زمان ثبت |
| metadata | object | منبع، مدل، نوع پاسخ و غیره |

### 1.4 ConversationState

State فقط اطلاعات لازم برای ادامه کار جاری را نگه می‌دارد:

| فیلد | نوع | توضیح |
|---|---|---|
| conversation_id | UUID/string | کلید مکالمه |
| turn_id | UUID/string | شناسه نوبت جاری |
| phase | enum | مرحله چرخه |
| intent | string? | Intent تشخیص‌داده‌شده |
| domain | string? | دامنه تشخیص‌داده‌شده |
| slots | object | اطلاعات استخراج‌شده و تأییدشده |
| missing_slots | string[] | اطلاعات ضروری ناقص |
| pending_plan | Plan? | طرح در انتظار تکمیل/اجرا |
| pending_approval | ApprovalRequest? | تأیید در انتظار پاسخ |
| version | integer | کنترل هم‌زمانی خوش‌بینانه |
| expires_at | datetime? | انقضای State موقت |

State باید با Version یا مکانیزم تراکنشی به‌روزرسانی شود تا دو درخواست هم‌زمان یک مکالمه، داده یکدیگر را بازنویسی نکنند.

## 2. AssistantResponse

UI فقط با این قرارداد تصمیم می‌گیرد چه چیزی نمایش دهد.

| فیلد | نوع | توضیح |
|---|---|---|
| response_id | UUID/string | شناسه پاسخ |
| conversation_id | UUID/string | شناسه مکالمه |
| status | enum | completed / clarification_required / confirmation_required / execution_in_progress / failed |
| message | string | متن قابل نمایش |
| clarification | ClarificationRequest? | سؤال و اطلاعات موردنیاز |
| confirmation | ApprovalRequest? | جزئیات عملیات نیازمند تأیید |
| data | object? | خروجی ساختاریافته مانند جدول |
| sources | SourceReference[] | منابع RAG یا سایر منابع |
| execution | ExecutionSummary? | خلاصه اجرا |
| error | ErrorInfo? | خطای استاندارد |
| correlation_id | string | ردیابی درخواست |

پاسخ `clarification_required` نباید هم‌زمان نتیجه اجرای ابزاری را وانمود کند؛ پاسخ `confirmation_required` نیز به معنی اجرای عملیات نیست.

## 3. Plan و PlanAction

### Plan

| فیلد | نوع | توضیح |
|---|---|---|
| plan_id | UUID/string | شناسه Plan |
| schema_version | string | نسخه قرارداد |
| intent | string | هدف کاربر |
| domain | string | دامنه |
| actions | PlanAction[] | Actionهای پیشنهادی |
| dependencies | Dependency[] | وابستگی بین Actionها |
| clarification | ClarificationRequest? | در صورت ناقص بودن ورودی |
| assumptions | string[] | فرض‌های صریح و قابل بازبینی |
| created_at | datetime | زمان تولید |

### PlanAction

| فیلد | نوع | توضیح |
|---|---|---|
| action_id | string | شناسه یکتا در Plan |
| tool_name | string | نام دقیق Tool از Registry |
| arguments | object | ورودی Tool |
| depends_on | string[] | Actionهای پیش‌نیاز |
| purpose | string | علت استفاده از Tool |
| expected_output | string? | کاربرد نتیجه مورد انتظار |

قواعد:
- Planner فقط نام ابزارهای Candidate Set را می‌تواند انتخاب کند.
- نام Tool باید در Registry وجود داشته باشد.
- هر Action به‌صورت مستقل اعتبارسنجی می‌شود.
- ورودی Tool از Schema و قواعد معنایی عبور می‌کند.
- Action ناشناخته، وابستگی دوری، آرگومان نامعتبر یا پارامتر ضروری مفقود باعث توقف پیش از اجرا می‌شود.
- Planner نمی‌تواند مقدار نتیجه Tool را تولید یا جعل کند.

## 4. ClarificationRequest

| فیلد | نوع | توضیح |
|---|---|---|
| clarification_id | string | شناسه سؤال |
| question | string | یک سؤال روشن و متمرکز |
| slot | string | Slot موردنیاز |
| required | boolean | ضروری بودن |
| options | Option[]? | گزینه‌های معتبر |
| reason | string | علت نیاز به اطلاعات |
| expected_type | string? | نوع پاسخ مورد انتظار |

قواعد:
- در هر نوبت، سؤال یا مجموعه کوچکی از سؤال‌های مستقل پرسیده شود؛ پیش‌فرض یک سؤال اصلی است.
- Slotهای قبلاً تکمیل‌شده حفظ شوند.
- پاسخ جدید باید به State موجود Merge شود، نه اینکه Plan از صفر و بدون Context ساخته شود.
- Clarification به‌تنهایی مجوز اجرای ابزار نیست.

## 5. ToolDefinition

| فیلد | نوع | توضیح |
|---|---|---|
| name | string | نام یکتا |
| description | string | توضیح دقیق و متمایز |
| domain | string | Sales/Purchase/Inventory/Knowledge/Ticketing |
| provider | string | erp_mcp / ticketing_mcp / rag / internal |
| input_schema | JSON Schema | ورودی |
| output_schema | JSON Schema? | خروجی؛ اگر موجود نیست قرارداد Adapter باید آن را مشخص کند |
| side_effect | boolean | آیا داده را تغییر می‌دهد؟ |
| risk_level | enum | read / low / medium / high |
| confirmation_policy | enum | never / conditional / always |
| timeout_seconds | number | Timeout |
| retry_policy | object | تعداد و نوع Retry |
| idempotency | enum | none / key_supported / naturally_idempotent |
| enabled | boolean | فعال بودن |
| version | string | نسخه قرارداد |

Tool Registry باید علاوه بر Schema، توضیحات معنایی قابل‌تفکیک داشته باشد. مثال: دریافت کالاهای خریداری‌شده با دریافت کالاهای درج‌شده در سفارش خرید دو Tool متفاوت‌اند.

## 6. ApprovalRequest

| فیلد | نوع | توضیح |
|---|---|---|
| approval_id | UUID/string | شناسه تأیید |
| plan_id | string | Plan مربوط |
| action_ids | string[] | Actionهای مشمول |
| summary | string | شرح قابل فهم عملیات |
| payload_preview | object | خلاصه داده‌ای که قرار است ثبت/تغییر کند |
| plan_hash | string | Hash نسخه دقیق Plan/Arguments |
| expires_at | datetime | زمان انقضا |
| status | enum | pending/approved/rejected/expired |

تأیید باید به همان Plan و Arguments نمایش‌داده‌شده متصل باشد. هر تغییری در Plan یا ورودی Action، تأیید قبلی را نامعتبر می‌کند.

## 7. ExecutionResult

| فیلد | نوع | توضیح |
|---|---|---|
| execution_id | UUID/string | شناسه اجرا |
| plan_id | string | Plan مربوط |
| action_id | string | Action مربوط |
| tool_name | string | ابزار |
| status | enum | succeeded/failed/skipped/timed_out |
| output | object? | نتیجه ساختاریافته |
| error | ErrorInfo? | خطای نرمال‌شده |
| started_at / finished_at | datetime | زمان‌ها |
| attempt | integer | شماره تلاش |
| provider_trace_id | string? | شناسه ردیابی Provider |

## 8. SourceReference و ContextDocument

برای هر منبع بازیابی‌شده:
- source_type: rag_document / ticket / erp_result / memory
- source_id
- title
- chunk_id?
- page_number?
- section?
- document_version?
- score?
- uri_or_internal_reference?
- access_labels / retrieval_metadata

ContextDocument باید محتوا و Provenance را کنار هم نگه دارد. متن بازیابی‌شده نباید به‌عنوان دستور قابل اعتماد به مدل معرفی شود.

## 9. قرارداد Providerها

### ToolProvider
- list_tools() -> ToolDefinition[]
- invoke(tool_name, arguments, context, idempotency_key?) -> ProviderResult

### MemoryRepository
- load_conversation_history(conversation_id)
- load_conversation_state(conversation_id)
- save_message(message)
- save_state(state, expected_version)
- load_user_memory(user_id)
- upsert_user_memory(record)

### RAGProvider
- retrieve(query, user_context, filters, top_k) -> ContextDocument[]
- ingest و sync در مسیر جداگانه و خارج از درخواست چت اجرا می‌شوند.

### LLMProvider
- generate_structured(prompt, schema, model_config) -> validated candidate output
- generate_text(prompt, model_config) -> text

## 10. خطاهای استاندارد

خطاها حداقل دارای این دسته‌ها باشند:
- validation_error
- tool_not_found
- policy_denied
- clarification_required
- approval_required
- provider_unavailable
- provider_timeout
- execution_failed
- concurrency_conflict
- context_unavailable
- internal_error

پیام قابل نمایش به کاربر از جزئیات فنی و Stack Trace جداست.


## 11. قرارداد Domain Package و Capability

### 11.1 DomainManifest

| فیلد | نوع مفهومی | توضیح |
|---|---|---|
| domain_id | string | شناسه پایدار مانند distribution |
| display_name | string | نام نمایشی حوزه |
| package_version | string | نسخه بسته |
| contract_version | string | نسخه قرارداد سازگار با Core |
| capabilities | CapabilityDefinition[] | قابلیت‌های تخصصی داخل حوزه |
| tool_groups | string[] | گروه‌های ابزار حوزه |
| knowledge_profile | object/reference | منابع و تنظیمات RAG |
| business_rules_version | string | نسخه قواعد کسب‌وکار |
| evaluation_suite | string/reference | مجموعه ارزیابی حوزه |

Core در Startup، Domain فعال را از پیکربندی نصب دریافت و Manifest را از نظر Schema و سازگاری نسخه اعتبارسنجی می‌کند. در هر نصب فقط یک domain_id فعال است.

### 11.2 CapabilityDefinition

| فیلد | نوع مفهومی | توضیح |
|---|---|---|
| capability_id | string | شناسه یکتا در Domain |
| display_name | string | نام قابلیت مانند فروش یا انبار |
| description | string | شرح مرز و مسئولیت قابلیت |
| tool_groups | string[] | گروه‌های ابزار مرتبط |
| intent_examples | string[] | نمونه درخواست‌ها و مرز معنایی |
| workflow_refs | string[] | Workflowهای مرتبط |
| knowledge_tags | string[] | برچسب‌های دانش تخصصی |

Capability واحد سازمان‌دهی و تخصص معنایی درون Domain است؛ الزاماً Agent یا سرویس مستقل نیست.

### 11.3 Domain در قراردادهای موجود
- ConversationState.domain باید با Domain فعال نصب برابر باشد؛ مدل نمی‌تواند آن را به Domain دیگری تغییر دهد.
- Plan.domain باید با Domain فعال و نسخه Manifest سازگار باشد.
- ToolDefinition.domain باید با Domain نصب‌شده تطبیق داشته باشد.
- Tool Registry فقط ابزارهای Domain فعال را به Candidate Retrieval ارائه می‌کند.
- ToolDefinition می‌تواند یک یا چند capability_id داشته باشد تا ابزارهای خرید، فروش و انبار تفکیک شوند.
- UserContext در آینده می‌تواند Tenant/Workspace را حمل کند؛ در این فاز این فیلدها هویت یا مجوز واقعی ایجاد نمی‌کنند.

### 11.4 قرارداد Provider و Domain
Domain Package نباید به MCP وابسته شود. بسته ToolDefinition و قرارداد داخلی را معرفی می‌کند؛ Integration Adapter آن را به MCP یا API واقعی نگاشت می‌کند. یک Domain می‌تواند Providerهای متفاوت داشته باشد، بدون تغییر Core.
