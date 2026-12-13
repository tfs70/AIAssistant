# مدل‌ها و قراردادهای بین لایه‌ای

نسخه: 0.4.0  
وضعیت: بازبینی نهایی Stage 0

این سند قرارداد مفهومی و زبان‌مستقل را مشخص می‌کند. نام فیلدها و Enumها می‌توانند در پیاده‌سازی Python به همین شکل استفاده شوند؛ جزئیات نهایی پس از بازبینی تأیید می‌شود.

## 1. قراردادهای پایه

### 1.1 RequestContext و AccessContext

دو Context با مسئولیت‌های مستقل تعریف می‌شوند تا قرارداد Application با قرارداد Data Access مخلوط نشود.

**RequestContext — Application Layer**

| فیلد | نوع | توضیح |
|---|---|---|
| access_context | AccessContext | هویت مالک داده که پس از احراز هویت/مجوز سمت سرور ساخته شده است |
| correlation_id | string | شناسه ردیابی سرتاسری درخواست |
| domain_id | string | Domain فعال و پیکربندی‌شده برای نصب |

**AccessContext — Repository Boundary**

| فیلد | نوع | توضیح |
|---|---|---|
| company_id | string | شرکت/مستأجر معتبر و مرز مالکیت داده |
| user_id | string | کاربر معتبر و مالک داده |

قواعد:
- RequestContext در مرز Application ساخته می‌شود و در طول پردازش درخواست به Application Services و Orchestrator منتقل می‌شود.
- Repositoryها فقط AccessContext دریافت می‌کنند؛ به HTTP، Session، correlation_id، Domain routing یا جزئیات Application وابسته نیستند.
- domain_id از تنظیمات معتبر نصب می‌آید؛ UI و LLM حق انتخاب یا تغییر آن را ندارند.
- نقش‌ها، مجوزها، شعب و واحدهای سازمانی در صورت نیاز باید از طریق قرارداد Authorization مستقل و مورداعتماد ارائه شوند؛ افزودن آن‌ها به AccessContext ممنوع است.
- هویت آزمایشی فعلی Production-ready نیست. company_id و user_id در Production باید از Identity/ERP membership معتبر سمت سرور ساخته شوند؛ مقدار ارسالی UI قابل اعتماد نیست.

### 1.2 Conversation

| فیلد | نوع | توضیح |
|---|---|---|
| conversation_id | UUID/string | شناسه پایدار مکالمه |
| company_id | string | شرکت مالک مکالمه |
| user_id | string | مالک مکالمه |
| schema_version | string | نسخه قرارداد |
| status | ConversationStatus | وضعیت مکالمه |
| created_at / updated_at | datetime | زمان‌ها |
| title | string? | عنوان نمایشی |

### 1.3 Message

| فیلد | نوع | توضیح |
|---|---|---|
| message_id | UUID/string | شناسه پیام |
| conversation_id | UUID/string | مکالمه مربوط |
| turn_id | UUID/string | نوبت مربوط |
| company_id / user_id | string | مالکیت داده |
| sequence_no | integer | ترتیب پیام در مکالمه |
| role | enum | user/assistant/tool؛ پیام‌های داخلی system به‌صورت پیش‌فرض در History ذخیره نمی‌شوند |
| content | string یا structured content | محتوا |
| content_type | enum | text / structured / mixed |
| created_at | datetime UTC | زمان ثبت |
| status | enum | complete / interrupted |
| metadata | object | منبع، مدل، نوع پاسخ و غیره |
| correlation_id | UUID/string | ردیابی درخواست |
| schema_version | string | نسخه قرارداد |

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
| task_id | UUID/string? | شناسه Task برای پیگیری پردازش غیرنهایی |
| status | enum | completed / clarification_required / confirmation_required / execution_in_progress / failed |
| message | string | متن قابل نمایش |
| clarification | ClarificationRequest? | سؤال و اطلاعات موردنیاز |
| confirmation | ApprovalRequest? | جزئیات عملیات نیازمند تأیید |
| data | object? | خروجی ساختاریافته مانند جدول |
| sources | SourceReference[] | منابع RAG یا سایر منابع |
| execution | ExecutionSummary? | خلاصه اجرا |
| error | ErrorInfo? | خطای استاندارد |
| correlation_id | string | ردیابی درخواست |
| schema_version | string | نسخه قرارداد پاسخ |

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
| status | enum | succeeded/partial/failed/skipped/timed_out/unknown_outcome/needs_reconciliation |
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

### ConversationHistoryRepository (Elasticsearch)
- create_conversation(conversation, access_context)
- get_conversation(conversation_id, access_context)
- list_conversations(access_context, limit, before_created_at?)
- update_conversation(conversation, access_context, expected_version)
- delete_conversation(conversation_id, access_context, expected_version) — soft delete
- append_message(message, access_context, idempotency_key) -> persisted MessageRecord
- get_messages(conversation_id, access_context, limit, before_sequence_no?)
- search_messages(query, access_context, limit, mode=hybrid, conversation_id?) -> ranked MessageSearchResult[]

### UserMemoryRepository (Elasticsearch)
- search_user_memory(query, access_context, limit)
- list_user_memory(access_context, limit)
- upsert_user_memory(memory, access_context, idempotency_key) -> persisted MemoryRecord
- delete_user_memory(memory_id, access_context)

### ConversationStateRepository (SQL Server)
- load_conversation_state(conversation_id, access_context)
- create_or_update_state(state, expected_version)
- reserve_turn(turn_reservation)
- mark_message_persisted(conversation_id, turn_id, message_id, expected_version)

### ClarificationRepository (SQL Server)
- create_clarification(clarification)
- load_pending_clarification(conversation_id, access_context)
- resolve_clarification(clarification_id, resolution, expected_version)

### TaskStateRepository (SQL Server)
- create_task(task)
- load_task(task_id, access_context)
- update_task(task_id, update, expected_version)

### ApprovalRepository (SQL Server)
- create_approval(approval)
- resolve_approval(approval_id, decision, expected_version)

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
- RequestContext در لایه Application شامل AccessContext معتبر، correlation_id و domain_id فعال است؛ افزودن Tenant/Workspace یا مجوزهای تفصیلی فقط با قرارداد مستقل و تصمیم معماری انجام می‌شود.

### 11.4 قرارداد Provider و Domain
Domain Package نباید به MCP وابسته شود. بسته ToolDefinition و قرارداد داخلی را معرفی می‌کند؛ Integration Adapter آن را به MCP یا API واقعی نگاشت می‌کند. یک Domain می‌تواند Providerهای متفاوت داشته باشد، بدون تغییر Core.


## 12. تصمیم ذخیره‌سازی و مالکیت داده (MVP)

این بخش تصمیم معماری Persistence را ثبت می‌کند. انتخاب مخزن داده نباید باعث ادغام قراردادهای مفهومی مستقل شود.

### 12.1 نگاشت داده به مخزن

| نوع داده | مخزن اصلی | قاعده |
|---|---|---|
| Conversation History و متن کامل Messageها | Elasticsearch | تنها محل نگهداری متن کامل سؤال و جواب‌ها؛ جست‌وجوی متنی، برداری یا ترکیبی |
| User Memory | Elasticsearch | Index/ساختار مستقل از History؛ هر رکورد به User معتبر منتسب است |
| Company Knowledge و RAG | Elasticsearch | اسناد/Chunkها/Embeddingها؛ ACL و Company filter پیش از Retrieval |
| Conversation State | SQL Server | فقط وضعیت جاری و داده لازم برای ادامه مکالمه؛ نه کپی متن کامل پیام‌ها |
| Task State | SQL Server | وضعیت عملیات چندمرحله‌ای، وابستگی‌ها و نتایج لازم برای ادامه/بازیابی |
| Clarification State | SQL Server | Slotهای ناقص، سؤال باز و اتصال به نوبت/Plan |
| Approval State | SQL Server | وضعیت تأیید، انقضا و اتصال به نسخه دقیق Plan |
| داده عملیاتی خرید و فروش | ERP | منبع حقیقت از طریق ERP Provider؛ در این تصمیم به مخازن دستیار منتقل نمی‌شود |

### 12.2 قواعد مالکیت و همگام‌سازی

- Elasticsearch مرجع یگانه متن کامل Conversation History است؛ SQL Server نباید نسخه دوم قابل‌ویرایش از متن پیام‌ها نگه دارد.
- SQL Server مرجع یگانه وضعیت‌های تراکنشی و اجرایی است.
- History، User Memory و Company Knowledge از نظر Index، قرارداد، Retention و فیلتر دسترسی مستقل باقی می‌مانند؛ انتخاب یک موتور ذخیره‌سازی به معنی ادغام آن‌ها نیست.
- شناسه‌های پایدار مانند conversation_id، message_id، user_id و company_id باید بین اسناد Elasticsearch و رکوردهای SQL یکسان و قابل ارجاع باشند.
- ذخیره پیام و تغییر State ممکن است در دو مخزن مستقل رخ دهد؛ بنابراین قرارداد ثبت پیام باید correlation/idempotency و راهبرد بازیابی خطای جزئی داشته باشد. نباید فرض شود تراکنش اتمیک مشترک بین Elasticsearch و SQL Server وجود دارد.
- برای جلوگیری از گم‌شدن پیام در صورت شکست یکی از دو نوشتن، ترتیب نوشتن، retry، idempotency و سازوکار reconciliation باید در پیاده‌سازی Data Foundation مشخص و تست شود.
- عملیات حذف/Retention باید هر دو مخزن را با توجه به مالکیت داده هماهنگ کند؛ حذف History نباید به‌طور ناخواسته Memory یا Knowledge مستقل را حذف کند.
- هیچ سند، پیام یا Memory پیش از اعمال فیلتر Company/User/ACL وارد Context مدل نمی‌شود.

### 12.3 قراردادهای Repository

مرزهای مفهومی Repository از هم جدا هستند، حتی اگر در یک ماژول پیاده‌سازی شوند:

- ConversationHistoryRepository: ثبت و بازیابی مکالمه/پیام‌ها از Elasticsearch.
- UserMemoryRepository: بارگذاری، ایجاد، به‌روزرسانی و حذف Factهای حافظه از Elasticsearch.
- KnowledgeRepository / RAGProvider: Ingestion و Retrieval اسناد شرکت در Elasticsearch.
- ConversationStateRepository: خواندن و به‌روزرسانی State در SQL Server با کنترل Version/Concurrency.
- TaskStateRepository: ثبت و بازیابی وضعیت اجرای Task در SQL Server.
- ApprovalRepository: مدیریت چرخه عمر تأیید در SQL Server.

نام‌ها قرارداد مفهومی‌اند و الزاماً به معنی کلاس یا سرویس جداگانه نیستند. جزئیات Mapping، Index Template، Analyzer، Vector Mapping، Schema و Migration در مراحل Data Foundation و RAG طراحی می‌شوند.


## 13. قراردادهای تفصیلی Data Foundation

قراردادهای اجرایی Conversation، Message، Memory، State، شناسه‌ها و بازیابی خطای ذخیره‌سازی در سند مستقل [Data Foundation](./data-foundation.md) تعریف شده‌اند. در صورت تعارض، قواعد مالکیت داده در بخش 12 این سند و قراردادهای دقیق‌تر Data Foundation ملاک هستند.


## 14. قراردادهای عملیاتی بین ماژول‌ها

مدل‌های این سند شکل داده‌های مشترک را تعریف می‌کنند؛ اما مسئولیت، ورودی/خروجی و ممنوعیت‌های هر ماژول در سند مستقل [قراردادهای بین ماژول‌ها](./module-contracts.md) مشخص شده است.

قاعده حل تعارض:
- این سند مرجع تعریف مدل‌ها و ساختار قراردادهای داده‌ای مشترک است.
- سند module-contracts.md مرجع مالکیت مسئولیت‌ها، مرز فراخوانی، ورودی/خروجی و رفتار بین ماژول‌هاست.
- سند data-foundation.md مرجع چرخه عمر، مالکیت و Persistence داده‌های مکالمه، پیام، حافظه و State است.
- در صورت نیاز به تغییر قرارداد عمومی، هر سه سند مرتبط باید با نسخه‌بندی و ثبت اثر تغییر به‌روزرسانی شوند؛ هیچ پیاده‌سازی نباید قراردادها را به‌صورت ضمنی تغییر دهد.


---

## 10. قراردادهای معنایی و Analytics

جزئیات قرارداد Analytics در سند مستقل [Analytics Contracts](./analytics-contracts.md) تعریف می‌شود. این بخش اصول سطح Domain را تثبیت می‌کند.

### 10.1 Semantic Query

Semantic Query باید مستقل از نام جدول‌ها، ستون‌ها، SQL و فناوری DW باشد و حداقل این اطلاعات را حمل کند:
- شناسه و نسخه Metric؛
- Dimensionهای معتبر؛
- فیلترهای نوع‌دار و عملگرهای مجاز؛
- بازه زمانی همراه نوع تقویم/منطقه زمانی؛
- Aggregation مجاز، Sort، Ranking و Limit؛
- Drill-down مجاز و Correlation ID؛
- شناسه/Scope هویتی معتبر که از سمت سرور ساخته شده است.

### 10.2 Analytics Result

نتیجه باید Schema صریح و نوع‌دار داشته باشد: ستون‌ها، مقادیر، واحدها، Nullability، Pagination و Metadata. Provenance شامل Provider، شناسه Query، زمان اجرا، تازگی داده، نسخه Semantic Model و فیلترهای اعمال‌شده است. اگر Provider داده‌ای را ارائه نمی‌کند، فیلد مربوط باید صریحاً unavailable باشد؛ مقدار نباید حدس زده شود.

### 10.3 اعتبارسنجی و خطا

- Metric/Dimension ناشناخته یا غیرمجاز رد می‌شود.
- ترکیب معنایی ناسازگار به Clarification یا خطای قابل فهم منجر می‌شود.
- فیلتر نامعتبر نباید بی‌صدا حذف شود.
- محدودیت‌های Limit، Timeout، Rate و هزینه قبل از اجرا اعمال می‌شوند.
- خطاهای Provider به Error Contract داخلی نگاشت می‌شوند؛ خطای Provider نباید به پاسخ عددی ساختگی تبدیل شود.

