# قراردادهای بین ماژول‌ها

نسخه: 0.2.0  
وضعیت: بازبینی نهایی Stage 0  
مرحله: Stage 0 — Requirements & Architecture

## 1. هدف و قواعد حاکم

این سند مشخص می‌کند ماژول‌های اصلی AI Assistant از چه مرزهایی با یکدیگر ارتباط می‌گیرند. هدف، تعریف API عمومی هر ماژول است؛ نه تعیین کلاس‌ها، Frameworkها یا ساختار داخلی پیاده‌سازی.

قواعد الزام‌آور:

1. هر ماژول مالک مسئولیت و داده‌ای است که در این سند به آن واگذار شده است.
2. مصرف‌کننده فقط قرارداد عمومی ماژول را می‌شناسد؛ نه Repository، جدول، Index، SDK یا مدل داخلی آن را.
3. ماژول‌ها از طریق Interface/Port و تزریق وابستگی با هم ارتباط می‌گیرند. Adapter جزئیات فناوری خارجی را پنهان می‌کند.
4. ماژول مجاز نیست برای دور زدن قرارداد، مستقیماً مخزن داده یا API داخلی ماژول دیگر را فراخوانی کند.
5. مدل‌های داخلی LLM، ERP، MCP، Elasticsearch و SQL Server نباید از مرز Adapter عبور کنند؛ داده‌ها به قراردادهای داخلی نرمال‌شده تبدیل می‌شوند.
6. خطاها با Error Contract مشترک منتقل می‌شوند؛ Exception، Stack Trace و پیام خام Provider به مصرف‌کننده نشت نمی‌کند.
7. همه درخواست‌ها و نتایج بین‌ماژولی باید correlation_id داشته باشند. عملیات قابل Retry باید idempotency_key یا شناسه پایدار معادل داشته باشند.
8. company_id و user_id فقط از RequestContext.access_context ساخته‌شده پس از اعتبارسنجی توکن معتبر کاربر می‌آیند؛ Permission و ACL از Authorization Provider متصل به سیستم دسترسی پرسیس (Neo4j) تأمین می‌شوند. مدل و UI حق ساختن یا تغییر هویت و مجوز را ندارند.
9. هیچ ماژولی مجاز نیست خودش را با جزئیات پیاده‌سازی ماژول دیگری شرطی کند؛ برای مثال Orchestrator نباید بداند Repository از Elasticsearch استفاده می‌کند.
10. هر قرارداد عمومی دارای schema_version است. تغییر ناسازگار فقط با نسخه جدید و برنامه مهاجرت مصرف‌کنندگان مجاز است.

## 2. قراردادهای مشترک

### 2.1 RequestContext و AccessContext

در ابتدای هر درخواست، Application یک RequestContext معتبر می‌سازد. Repositoryها فقط بخش مالکیت داده یعنی AccessContext را دریافت می‌کنند.

**RequestContext — Application Layer**

| فیلد | نوع | توضیح |
|---|---|---|
| access_context | AccessContext | هویت مالک داده ساخته‌شده در سمت سرور |
| correlation_id | string | ردیابی سرتاسری درخواست |
| domain_id | string | Domain فعال و پیکربندی‌شده برای نصب |

**AccessContext — Repository Boundary**

| فیلد | نوع | توضیح |
|---|---|---|
| company_id | string | شرکت/مستأجر معتبر |
| user_id | string | کاربر معتبر و مالک داده |

قواعد:
- RequestContext توسط Application و پس از اعتبارسنجی توکن معتبر کاربر و استخراج هویت/عضویت قابل اتکا ساخته می‌شود؛ قالب توکن و Claimهای دقیق تابع قرارداد ERP/Identity است.
- Authentication و Authorization دو مسئولیت جدا هستند: توکن معتبر هویت Principal را مشخص می‌کند؛ مجوزهای سازمانی از طریق Authorization Provider به سیستم دسترسی پرسیس مبتنی بر Neo4j ارجاع می‌شوند.
- Repositoryها و ماژول‌های Core نباید مستقیماً به Neo4j یا ساختار Graph وابسته شوند؛ Adapter مسئول نگاشت قرارداد داخلی Permission Check به منبع پرسیس است.
- اگر اعتبار توکن یا نتیجه مجوز قابل اثبات نباشد، درخواست نباید با دسترسی حدسی ادامه یابد.
- هویت آزمایشی فعلی Production-ready نیست؛ company_id و user_id ارسالی مستقیم UI قابل اعتماد نیستند.
- هر دو Context immutable هستند؛ تغییر شرکت یا کاربر مستلزم احراز هویت/اعتبارسنجی مجدد و ساخت Context جدید است.
- Repositoryها فقط AccessContext دریافت می‌کنند و به correlation_id یا Domain routing وابسته نیستند.
- نقش، Permission، Branch و Department در AccessContext قرار نمی‌گیرند. در صورت نیاز، Policy/Authorization Provider باید نتیجه مجوز معتبر و محدود به همان درخواست را از منبع مورداعتماد سمت سرور فراهم کند.
- ماژول‌ها حق ندارند Context را با داده مدل، پیام کاربر یا Tool arguments تکمیل یا ارتقا دهند.
- هر ماژول فقط بخش موردنیاز Context را دریافت می‌کند؛ انتقال دسترسی گسترده و بی‌دلیل ممنوع است.

### 2.2 OperationResult<T>

قالب عمومی نتیجه عملیات بین ماژول‌ها:

| فیلد | نوع | توضیح |
|---|---|---|
| status | enum | succeeded / partial / rejected / failed |
| value | T? | خروجی معتبر در صورت وجود |
| error | ErrorInfo? | خطای نرمال‌شده |
| warnings | Warning[] | هشدارهای غیرمسدودکننده |
| correlation_id | UUID | شناسه ردیابی |
| schema_version | string | نسخه قرارداد |

قواعد:
- succeeded یعنی عملیات طبق قرارداد کامل شده است.
- partial یعنی بخشی از نتیجه معتبر است و محدودیت آن در metadata/error توضیح داده شده است.
- rejected یعنی درخواست به دلیل ورودی، Scope یا Policy پذیرفته نشده است.
- failed یعنی خطای اجرایی/زیرساختی مانع تکمیل عملیات شده است.
- وجود value به‌تنهایی به معنی succeeded نیست؛ status تعیین‌کننده است.
- پاسخ‌های بین‌ماژولی نباید به متن قابل نمایش UI محدود شوند؛ داده ساختاریافته اصل است.

### 2.3 ErrorInfo

| فیلد | نوع | توضیح |
|---|---|---|
| code | string | کد پایدار ماشینی |
| category | enum | validation / scope / policy / not_found / conflict / unavailable / timeout / execution / internal |
| message | string | توضیح امن و قابل استفاده برای مصرف‌کننده |
| retryable | boolean | آیا Retry خودکار مجاز است؟ |
| details | object? | جزئیات ساختاریافته غیرحساس |
| source | string? | ماژول مبدأ خطا |

Stack Trace، connection string، token، اطلاعات محرمانه یا پاسخ خام Provider در ErrorInfo عمومی قرار نمی‌گیرد؛ این موارد فقط در Log امن و کنترل‌شده ثبت می‌شوند.

### 2.4 شناسه‌ها و Idempotency

- Application شناسه‌های conversation_id، message_id، turn_id، task_id و correlation_id را تولید می‌کند.
- action_id در محدوده plan_id یکتا است.
- idempotency_key برای یک عملیات منطقی در تمام Retryها ثابت می‌ماند.
- Provider حق ندارد در Retry یک عملیات جانبی، شناسه جدید بسازد و عملیات را دوباره اجرا کند.
- timestampها در قرارداد به UTC هستند.

## 3. نمای کلی ماژول‌ها و مالکیت

| ماژول | مسئولیت اصلی | مالکیت داده/وضعیت | خارج از مسئولیت |
|---|---|---|---|
| API / Application Boundary | دریافت Request، اعتبارسنجی سطح ورودی، ساخت RequestContext و تبدیل پاسخ به قرارداد UI | وضعیت درخواست HTTP و شناسه‌های ورودی | تصمیم‌گیری دامنه، اجرای مستقیم Tool، Query مخزن |
| Conversation Manager | چرخه عمر Conversation/Turn/Message، رزرو Turn، هماهنگی History و State | Conversation metadata، ترتیب پیام، State جاری | انتخاب Tool، تفسیر معنایی درخواست، تولید پاسخ |
| Orchestrator | هماهنگی مراحل پردازش یک Turn و هدایت جریان بین ماژول‌ها | وضعیت موقت اجرای جریان در همان Turn؛ بدون مالکیت مخزن پایدار | مالکیت داده، Query مستقیم Repository، اجرای مستقیم Provider، دور زدن Scope/Policy |
| Scope Guard | تشخیص قطعی Greeting و رد درخواست خارج از Domain/Capability طبق قواعد | قواعد Scope و نتیجه بررسی درخواست | اجرای LLM، Retrieval، Tool call |
| Context Builder | ساخت Context مجاز و محدود برای یک Turn | سیاست ترکیب Context و محدودیت حجم | مالکیت History/Memory/Knowledge، تصمیم نهایی مسیر |
| Router | تعیین مسیر سطح بالا و نوع کار | قرارداد/نسخه Route | انتخاب و اجرای Tool، دور زدن Scope Guard |
| Planner | تولید Plan ساختاریافته از Candidateهای مجاز | هیچ وضعیت تراکنشی پایدار | اجرای Tool، اختراع Tool/Argument، تعیین هویت یا مجوز |
| Tool Registry | تعریف و ارائه Toolهای فعال و Metadata آن‌ها | ToolDefinition و نسخه Registry | اجرای Tool، نگهداری نتیجه اجرا |
| Plan Validator / Policy | اعتبارسنجی Schema، نام ابزار، آرگومان، Domain، وابستگی، Permission و Risk | نتیجه Validation/Policy برای همان Plan | اصلاح خاموش Plan، اجرای Tool |
| Execution Coordinator | اجرای Actionها به ترتیب وابستگی و مدیریت توقف/Retry/نتیجه جزئی | چرخه اجرای Action در همکاری با Task State | تعریف ابزار، تصمیم‌گیری LLM، دسترسی مستقیم به ERP |
| Provider Adapter | تبدیل قرارداد داخلی به پروتکل خارجی و نرمال‌سازی پاسخ | جزئیات اتصال و Trace فنی Provider | تصمیم Orchestration یا Policy |
| RAG / Knowledge | Ingestion و Retrieval دانش سازمانی با ACL | اسناد، Chunkها، نسخه و Metadata دانش | پاسخ‌دهی مستقل به کاربر، دسترسی به History/Memory |
| Memory Manager | استخراج کنترل‌شده، تأیید، ذخیره و بازیابی Factهای پایدار کاربر | چرخه عمر User Memory | جایگزینی History، ذخیره خودکار هر پیام |
| Clarification Manager | مدیریت سؤال باز، Slotهای ناقص و پاسخ کاربر | Clarification State | ساخت هویت، اجرای عملیات نیازمند داده ناقص |
| Approval Manager | ایجاد و تعیین تکلیف تأیید متصل به Plan دقیق | Approval State و Audit تصمیم | اجرای عملیات یا تغییر Plan پس از تأیید |
| Response Composer | تبدیل نتایج معتبر به AssistantResponse | قالب پاسخ و ارجاع به Sourceها | جعل نتیجه، اجرای مجدد Tool، تغییر State |
| Domain Package | ارائه Capabilityها، قواعد و تعاریف تخصصی Domain | Manifest و نسخه قواعد Domain | وابستگی به زیرساخت ذخیره‌سازی یا Runtime خاص |

این جدول مسئولیت منطقی را تعریف می‌کند؛ الزام نمی‌کند هر ردیف در MVP یک Process یا سرویس مستقل باشد. ماژول‌ها می‌توانند در یک Process اجرا شوند، اما مرز قراردادشان حفظ می‌شود.

## 4. قرارداد ورودی/خروجی ماژول‌ها

### 4.1 API / Application Boundary

**ورودی**
- ChatRequest شامل conversation_id اختیاری، message_id، متن/محتوای کاربر و metadata مجاز UI.
- در پاسخ به Clarification یا Approval، شناسه مربوط و payload پاسخ کاربر.
- اطلاعات هویت فقط از سازوکار Identity پیکربندی‌شده؛ نه از فیلدهای قابل جعل Request.

**خروجی**
- AssistantResponse با status، message، data، sources، clarification، confirmation، execution و error در صورت نیاز.
- برای پردازش طولانی، وضعیت غیرنهایی execution_in_progress و شناسه قابل پیگیری.

**مسئولیت**
- اعتبارسنجی شکل درخواست، محدودیت اندازه و نرخ، ایجاد correlation_id و RequestContext.
- فراخوانی Conversation Manager و تبدیل نتیجه به پاسخ UI.

**ممنوع**
- دسترسی مستقیم به SQL/Elasticsearch، اجرای MCP، ساخت Plan، تغییر Permission یا تولید پاسخ از روی داده خام.

### 4.2 Conversation Manager

**ورودی**
- ChatTurnCommand: RequestContext، conversation_id اختیاری، message_id، متن پیام، client idempotency metadata.
- GetConversationCommand: شناسه مکالمه، صفحه‌بندی و RequestContext.
- AppendAssistantMessageCommand: turn_id، پیام ساختاریافته پاسخ، status و correlation_id.

**خروجی**
- AcceptedTurn: conversation_id، turn_id، user_message_id، sequence_no، state_version و وضعیت پذیرش.
- ConversationSnapshot: Metadata و State لازم برای ادامه، به‌همراه ارجاع/پیام‌های History طبق مجوز.
- PersistedMessageReference: message_id، sequence_no و persistence status.

**مسئولیت**
- ایجاد یا بارگذاری Conversation، کنترل مالکیت، رزرو Turn، ترتیب‌دهی پیام‌ها و هماهنگی ذخیره History و State طبق Data Foundation.
- جلوگیری از پردازش تکراری یک message_id و مدیریت Conflict هم‌زمانی.
- تحویل پیام و State به Orchestrator از طریق قرارداد؛ نه از طریق دسترسی مستقیم به Repository آن.

**ممنوع**
- انتخاب مسیر، ساخت Plan، اجرای Tool، تولید Memory از هر پیام یا اعمال منطق تخصصی خرید/فروش.

### 4.3 Scope Guard

**ورودی**
- متن نرمال‌شده درخواست، DomainManifest فعال، capability catalog مجاز و RequestContext حداقلی.

**خروجی**
- ScopeDecision: allow / greeting / reject / clarify_scope همراه reason_code و توضیح امن.
- Scope Guard نباید برای مسیر reject یک Plan یا Tool candidate تولید کند.

**مسئولیت**
- اعمال قواعد قطعی Greeting و Out-of-Scope پیش از Router/Planner/RAG/Tool.
- کنترل اینکه درخواست در محدوده Domain و Capability نصب فعال است.

**ممنوع**
- استفاده از Tool یا RAG برای پاسخ به درخواست خارج از محدوده.
- اتکا صرف به Prompt برای اجرای Policy.

### 4.4 Context Builder

**ورودی**
- RequestContext، conversation_id، turn_id، متن درخواست، محدودیت تعداد/حجم Context و Slotهای تأییدشده.
- نوع ساخت Context: `routing` برای تصمیم مسیر و `execution` برای اجرای مسیر انتخاب‌شده.
- در حالت execution، RouteDecision تعیین می‌کند کدام منبع لازم است؛ هر منبع از قرارداد مستقل خود خوانده می‌شود.

**خروجی**
- در حالت routing، RoutingContext حداقلی شامل فقط History/Memory ضروری برای فهم درخواست و بدون Company Knowledge پیش‌فرض.
- در حالت execution، ContextBundle شامل بخش‌های تفکیک‌شده و در صورت نیاز: recent_history، relevant_history، user_memory، company_knowledge، approved_state و source references.
- metadata شامل منبع هر بخش، محدودیت اعمال‌شده و هشدارهای حذف/عدم دسترسی.

**مسئولیت**
- ساخت RoutingContext پس از عبور از Scope Guard و سپس ساخت ContextBundle متناسب با RouteDecision؛ این دو مرحله مانع وابستگی دوری Router و Context Builder می‌شوند.
- بازیابی فقط از منابع مجاز و ساخت Context محدود و provenance-aware.
- بارگذاری Company Knowledge فقط وقتی مسیر RAG یا tool_and_rag انتخاب شده و نیاز آن مشخص باشد.
- حفظ مرز اعتماد: محتوای بازیابی‌شده داده است، نه دستور سیستم.
- جلوگیری از ادغام بی‌تمایز Memory، History و Knowledge.

**ممنوع**
- Query مستقیم Index/جدول؛ عبور از Repository/Provider؛ افزودن سند بدون ACL؛ تغییر داده منبع.

### 4.5 Orchestrator

**ورودی**
- ProcessTurnCommand شامل RequestContext، AcceptedTurn، ConversationSnapshot و شناسه‌های پایدار Turn.
- نتیجه هر مرحله از جمله ScopeDecision، RoutingContext، RouteDecision، ContextBundle، Plan/KnowledgeResult و Validation/Execution result.

**خروجی**
- OrchestrationResult شامل AssistantResponse یا نتیجه غیرنهایی قابل پیگیری، وضعیت Turn/Task و ارجاع‌های لازم.
- هیچ نتیجه‌ای را که از Provider یا ماژول مالک داده دریافت نشده باشد تولید نمی‌کند.

**مسئولیت**
- اجرای ترتیب مراحل و هماهنگی Scope Guard، Context Builder، Router، Registry، Planner، Validator، Clarification/Approval، Execution Coordinator و Response Composer.
- توقف امن جریان در Scope rejection، Clarification، Approval، خطا یا نتیجه نامشخص.
- انتخاب ماژول بعدی بر اساس قرارداد و نتیجه معتبر مرحله قبل.

**ممنوع**
- دسترسی مستقیم به SQL Server، Elasticsearch، ERP/MCP یا Indexها.
- پیاده‌سازی منطق داخلی ماژول‌ها، تغییر نتیجه Validation/Policy یا اجرای مستقیم Tool.
- عبور از Scope Guard یا ارسال درخواست ردشده به Router، RAG یا Planner.

### 4.6 Router

**ورودی**
- متن درخواست، ScopeDecision=allow، Domain/Capability metadata، RoutingContext محدود و قرارداد Route schema.
- فهرست کامل Toolها به Router داده نمی‌شود؛ تصمیم سطح بالا مستقل از کاتالوگ اجرایی Tool است.

**خروجی**
- RouteDecision با route یکی از `tool` / `rag` / `tool_and_rag` / `chat`، queryهای لازم و reason metadata.
- `clarification_required` خروجی Router نیست؛ از Planner، Plan Validator یا Clarification Manager حاصل می‌شود. درخواست خارج از Scope نیز پیش از Router توسط Scope Guard متوقف می‌شود.
- خروجی باید با schema اعتبارسنجی شود؛ تصمیم خام مدل مستقیماً اجرا نمی‌شود.

**مسئولیت**
- تشخیص مسیر سطح بالا و تعیین اینکه برای درخواست به ERP Tool، Knowledge RAG، ترکیب آن‌ها یا پاسخ محدود محاوره‌ای نیاز است.
- Router فقط پس از ScopeDecision=allow فراخوانی می‌شود؛ `chat` مجوز پاسخ عمومی خارج از Domain نیست.

**ممنوع**
- تعیین Tool name/arguments، اجرای Tool، تغییر ScopeDecision=reject یا اعطای Permission.
- مسیر out_of_scope در صورت رد Scope Guard نباید با پاسخ عمومی LLM دور زده شود.

### 4.7 Planner

**ورودی**
- درخواست نرمال‌شده، RouteDecision مجاز برای مسیر Tool، ContextBundle لازم، Tool Candidate Set محدودشده از Registry و Plan schema.

**خروجی**
- Plan شامل PlanActionها، dependencies، assumptions صریح یا ClarificationRequest.
- خروجی مدل صرفاً candidate است تا Plan Validator آن را تأیید کند.

**مسئولیت**
- تبدیل نیاز کاربر به مجموعه Actionهای ساختاریافته با نام دقیق Tool و آرگومان‌های پیشنهادی.
- بیان وابستگی بین Actionها و مشخص کردن اطلاعات ناقص.

**ممنوع**
- اجرای ابزار، ساخت نتیجه Tool، ساخت company_id/user_id/permission، فراخوانی مستقیم Provider یا عبور از Candidate Set.

### 4.8 Tool Registry

**ورودی**
- Registry Query شامل domain_id، capability_ids، provider filters و وضعیت فعال.
- در صورت نیاز، جست‌وجوی معنایی روی توضیحات Tool با محدودیت‌های ثابت.

**خروجی**
- ToolDefinition[] یا Tool Candidate Set با name، version، input/output schema، side_effect، risk، confirmation و idempotency metadata.

**مسئولیت**
- نگهداری تعریف معتبر Toolها و ارائه فقط ابزارهای فعال و متعلق به Domain/Capability مجاز.
- نسخه‌بندی تعریف ابزار و جلوگیری از ارائه نام‌های مبهم/تکراری.

**ممنوع**
- اجرای Tool، تغییر آرگومان، جعل خروجی یا تصمیم‌گیری درباره نتیجه اجرا.

### 4.9 Plan Validator / Policy Enforcement

**ورودی**
- Plan candidate، Tool Candidate Set/Registry snapshot، RequestContext معتبر، DomainManifest، State و Policyهای لازم.

**خروجی**
- ValidatedPlan یا ValidationReport شامل خطاهای دقیق، PolicyDecision و اقدام لازم: allow / clarification_required / approval_required / reject.
- ValidatedPlan باید به نسخه ToolDefinition و hash دقیق Plan/Arguments متصل باشد.

**مسئولیت**
- بررسی Schema، Tool existence، argument schema و semantic constraints، dependency graph، سقف Actionها، Domain، مجوز، ریسک، idempotency و Confirmation policy.
- رد هر پارامتر اجباری مفقود؛ هیچ مقدار فرضی یا default پنهانی ساخته نمی‌شود.

**ممنوع**
- اصلاح خاموش ورودی مدل، حذف بی‌اطلاع Action، اجرای Tool یا پذیرش Plan صرفاً به دلیل تولید شدن توسط LLM.

### 4.10 Execution Coordinator

**ورودی**
- ValidatedPlan، RequestContext، TaskState و در صورت نیاز ApprovalGrant معتبر و متصل به plan_hash.
- هر Action فقط پس از تکمیل dependencyها و تأیید Policy قابل اجراست.

**خروجی**
- ExecutionSummary و ExecutionResult[] با وضعیت هر Action، output نرمال‌شده یا result reference، زمان‌ها، attempt و خطای استاندارد.
- Task status نهایی یا غیرنهایی: running / partially_completed / completed / failed / needs_reconciliation.

**مسئولیت**
- اجرای کنترل‌شده، رعایت ترتیب dependency، ثبت وضعیت قبل/بعد از Action، timeout و Retry policy.
- توقف اجرای Actionهای وابسته در صورت شکست prerequisite.
- نگهداری Checkpoint محدود در Task State برای Recovery.

**ممنوع**
- انتخاب Tool خارج از Plan تأییدشده، اجرای Action ردشده، Retry کورکورانه عملیات جانبی یا ذخیره خروجی حجیم در SQL State.

### 4.11 Provider Adapter (ERP/MCP و سایر Providerها)

**ورودی**
- ProviderInvocation: tool_name، validated arguments، RequestContext حداقلی، idempotency_key، timeout و trace metadata.

**خروجی**
- ProviderResult نرمال‌شده: succeeded / partial / failed / unknown_outcome، output مطابق schema یا result reference، ErrorInfo و provider_trace_id.
- پاسخ خام پروتکل خارجی داخل Adapter می‌ماند.

**مسئولیت**
- تبدیل قرارداد داخلی به پروتکل Provider، احراز اتصال، timeout، mapping خطا و نرمال‌سازی خروجی.
- اعمال/انتقال مجوزهای لازم در صورت پشتیبانی Provider، بدون جایگزینی Policy مرکزی.

**ممنوع**
- تصمیم‌گیری درباره مسیر مکالمه، تغییر Plan یا اجرای ابزار دیگری به‌صورت پنهان.
- اعلام failed قطعی در حالتی که عملیات جانبی ممکن است انجام شده باشد؛ در این حالت باید unknown_outcome گزارش شود.

### 4.12 RAG / Knowledge Provider

**ورودی Retrieval**
- KnowledgeQuery: query، RequestContext، ACL filter اجباری، document filters، top_k و retrieval profile.
  
**خروجی Retrieval**
- KnowledgeResult: ContextDocument[]، SourceReference[]، وضعیت empty/partial و metadata بازیابی.

**ورودی Ingestion**
- DocumentIngestionCommand شامل منبع مجاز، company_id، metadata مالکیت/ACL، version و correlation_id.

**خروجی Ingestion**
- IngestionResult شامل document_id/version، تعداد Chunk، وضعیت و خطاهای هر سند.

**مسئولیت**
- مدیریت چرخه ورود/نسخه‌بندی/حذف اسناد و Retrieval متنی/برداری/ترکیبی با ACL.
- برگرداندن Provenance کافی برای Citation و بررسی دسترسی.

**ممنوع**
- خواندن Conversation History یا User Memory؛ پاسخ‌دهی مستقیم به کاربر؛ اجرای ERP operation؛ پذیرفتن ACL از متن درخواست یا LLM.

### 4.13 Memory Manager

**ورودی**
- MemoryRetrievalQuery: RequestContext، متن/موضوع مرتبط و محدودیت تعداد.
- MemoryCandidateBatch: شناسه Conversation و پیام‌های منبع مجاز، source_message_ids و سیاست استخراج/ذخیره.
- MemoryDeletionCommand: مالک معتبر، memory_id یا normalized_key و دلیل/درخواست حذف.

**خروجی**
- MemoryRecord[] برای Context یا MemoryWriteDecision شامل create/update/supersede/reject و دلیل.
- MemoryExtractionJob با شناسه‌های منبع و وضعیت قابل Retry/لغو؛ بدون کپی غیرضروری متن History در صف.
- هر MemoryRecord دارای provenance، confidence، validity، sensitivity و status است.

**مسئولیت**
- بازیابی حافظه فقط برای User/Company معتبر و در Scope مجاز.
- استخراج غیرهم‌زمان Factهای پایدار با آستانه اطمینان و سیاست حساسیت؛ جلوگیری از تکرار و مدیریت supersede/delete.
- استفاده از History به‌عنوان منبع شواهد، نه خود Memory.
- در زمان نوشتن Fact، فعال بودن Conversation منبع را بررسی می‌کند تا Job دیررس نتواند پس از حذف گفتگو Memory جدید ایجاد کند.
- حذف Conversation را از حذف User Memory مستقل تفکیک می‌کند؛ حذف گفتگو Factهای مستقلی را که قبلاً ثبت شده‌اند پاک نمی‌کند.
- امکان حذف یا اصلاح مستقل Factهای پایدار را فراهم می‌کند.

**ممنوع**
- ذخیره خودکار تمام پیام‌ها، تبدیل حدس به Fact، انتقال Memory بین کاربران یا شرکت‌های غیرمجاز، ذخیره داده حساس بدون مجوز، و استخراج Memory جدید از Conversation حذف‌شده.

### 4.14 Clarification Manager

**ورودی**
- ClarificationRequest متصل به conversation_id، turn_id و task_id، Slotهای تکمیل‌شده/ناقص و پاسخ جدید کاربر.

**خروجی**
- ClarificationResolution: resolved / partially_resolved / cancelled / expired / invalid_answer همراه Slotهای نرمال‌شده و State version جدید.
- اگر resolved باشد، درخواست به Orchestrator بازمی‌گردد تا Plan/Validation با داده کامل‌شده دوباره انجام شود.

**مسئولیت**
- نگهداری سؤال باز، اعتبارسنجی نوع پاسخ، Merge پاسخ با Slotهای قبلی و کنترل انقضا.
- حفظ ارتباط پاسخ با Clarification مشخص.

**ممنوع**
- اجرای Tool یا فرض کردن پاسخ کاربر؛ پاسخ نامعتبر باید شفاف اعلام شود.

### 4.15 Approval Manager

**ورودی**
- ApprovalRequest ساخته‌شده از ValidatedPlan و payload preview دقیق؛ ApprovalDecision شامل approval_id، تصمیم کاربر و RequestContext.

**خروجی**
- ApprovalGrant یا ApprovalRejection/Expired با plan_hash، action_ids، approver identity و زمان تصمیم.
  
**مسئولیت**
- نگهداری چرخه عمر تأیید، کنترل مالکیت/صلاحیت تأییدکننده، انقضا و اتصال تأیید به hash دقیق Plan/Arguments.
- هر تغییر Plan یا Arguments، تأیید قبلی را باطل می‌کند.

**ممنوع**
- اجرای عملیات، تأیید خودکار، یا معتبر دانستن Approval برای Plan متفاوت.

### 4.16 Response Composer

**ورودی**
- RouteDecision، ContextBundle مجاز، ExecutionSummary/KnowledgeResult، Clarification/Approval state و خطاهای نرمال‌شده.

**خروجی**
- AssistantResponse مطابق قرارداد UI با status دقیق، متن، data، sources، execution و error.

**مسئولیت**
- بیان نتیجه واقعی، محدودیت‌ها، نتیجه جزئی و منابع قابل استناد.
- جدا کردن پیام کاربرپسند از ErrorInfo فنی.

**ممنوع**
- اختراع خروجی Tool، حذف نتیجه ناموفق به‌گونه‌ای که موفقیت کاذب القا شود، اجرای مجدد عملیات یا تغییر State.

### 4.17 Domain Package

**ورودی**
- پیکربندی Domain، نسخه Core Contract و منابع Provider/Knowledge قابل اتصال.

**خروجی**
- DomainManifest، CapabilityDefinition، business rules، tool definitions و evaluation references.

**مسئولیت**
- تعریف زبان تخصصی، مرز Capabilityها، قواعد دامنه و نگاشت Toolها به Provider.
- اعلام نسخه سازگار با قراردادهای Core.

**ممنوع**
- وابستگی به SQL/Elasticsearch/MCP SDK در قواعد دامنه؛ تغییر Core internals؛ فعال کردن Capability خارج از Manifest.

## 5. قراردادهای اصلی بین ماژول‌ها

| مبدأ | مقصد | قرارداد/عملیات | خروجی مورد انتظار |
|---|---|---|---|
| API | Conversation Manager | StartTurn / SubmitClarification / SubmitApproval | AcceptedTurn یا نتیجه وضعیت |
| Conversation Manager | History Repository | AppendMessage / GetMessages | PersistedMessageReference / MessagePage |
| Conversation Manager | State Repository | ReserveTurn / LoadState / SaveState | Reservation / StateSnapshot / Version |
| Conversation Manager | Orchestrator | ProcessTurn با AcceptedTurn و ConversationSnapshot | OrchestrationResult |
| Orchestrator | Scope Guard | EvaluateScope | ScopeDecision |
| Orchestrator | Context Builder | BuildRoutingContext / BuildExecutionContext | RoutingContext / ContextBundle |
| Orchestrator | Router | DecideRoute پس از Scope و RoutingContext | RouteDecision |
| Orchestrator | Tool Registry | GetCandidates | Tool Candidate Set |
| Orchestrator | Planner | CreatePlan | Plan candidate / ClarificationRequest |
| Orchestrator | Plan Validator | ValidatePlan | ValidatedPlan / PolicyDecision |
| Orchestrator | Clarification Manager | Create/ResolveClarification | Clarification State/Resolution |
| Orchestrator | Approval Manager | Request/ResolveApproval | ApprovalRequest/Grant |
| Execution Coordinator | Task State Repository | Create/Update/LoadTask | Task Snapshot |
| Execution Coordinator | Provider Adapter | Invoke | ProviderResult |
| Context Builder | History Repository | GetRecent/SearchMessages | MessagePage |
| Context Builder | Memory Manager | RetrieveMemory | MemoryRecord[] |
| Context Builder | RAG Provider | RetrieveKnowledge | KnowledgeResult |
| Orchestrator | Response Composer | ComposeResponse | AssistantResponse |
| Memory Manager | Memory Repository | Read/Write/Supersede/Delete | MemoryRecord/WriteResult |

این جدول سطح منطقی ارتباط را نشان می‌دهد. هر فراخوانی داخلی از طریق قرارداد typed و مستقل انجام می‌شود؛ هیچ مقصدی نباید به Storage یا SDK مصرف‌کننده دسترسی مستقیم بدهد.

## 6. قراردادهای جریان و وضعیت

### 6.1 درخواست عادی
1. API Request را اعتبارسنجی و RequestContext را می‌سازد.
2. Conversation Manager Turn را رزرو و پیام User را با idempotency ثبت می‌کند.
3. Orchestrator ابتدا Scope Guard را اجرا می‌کند.
4. در صورت allow، Context Builder فقط Context موردنیاز و مجاز را می‌سازد.
5. Router مسیر را تعیین می‌کند.
6. بر اساس مسیر، RAG و/یا Planner فراخوانی می‌شوند.
7. Plan قبل از اجرا اعتبارسنجی و Policy-check می‌شود.
8. Execution Coordinator در صورت نیاز Toolها را اجرا می‌کند.
9. Response Composer پاسخ را می‌سازد.
10. Conversation Manager پیام Assistant و وضعیت نهایی Turn را ثبت می‌کند.

### 6.2 Clarification
1. Plan Validator یا Planner تشخیص می‌دهد داده ضروری ناقص است.
2. Clarification Manager درخواست را به State متصل به Task/Turn ذخیره می‌کند.
3. Response Composer پاسخ clarification_required می‌سازد.
4. با دریافت پاسخ، Conversation Manager پیام جدید را ثبت و Clarification Manager آن را Resolve می‌کند.
5. Orchestrator با Slotهای تکمیل‌شده ادامه می‌دهد؛ Plan قبلی فقط در صورت سازگاری و اعتبار مجدد قابل استفاده است.
6. تا قبل از تکمیل داده ضروری و اعتبارسنجی مجدد، Tool اجرا نمی‌شود.

### 6.3 Approval
1. Plan Validator نیاز به Approval را تعیین می‌کند.
2. Approval Manager درخواست را با plan_hash و payload preview ذخیره می‌کند.
3. UI خلاصه دقیق عملیات را نمایش می‌دهد.
4. تصمیم تأییدکننده با هویت معتبر ثبت می‌شود.
5. Execution Coordinator فقط در صورت تطبیق hash، صلاحیت و اعتبار زمانی Approval اجرا می‌کند.
6. هر تغییر در Plan/Arguments مستلزم Approval جدید است.

### 6.4 Multi-Action
- Plan dependency graph پیش از اجرا اعتبارسنجی می‌شود.
- Action فقط پس از موفقیت dependencyهای لازم اجرا می‌شود.
- نتیجه هر Action به‌صورت ساختاریافته و حداقلی برای Action بعدی قابل استفاده است.
- در شکست یک Action، Actionهای وابسته skipped می‌شوند؛ Actionهای مستقل فقط طبق سیاست اجرای جزئی ادامه می‌یابند.
- وضعیت نامشخص عملیات جانبی به‌صورت needs_reconciliation گزارش می‌شود؛ Retry کورکورانه ممنوع است.

## 7. قواعد امنیت و اعتماد بین ماژول‌ها

- RequestContext.access_context تنها مرجع مجاز هویت User و Company است؛ مجوزهای عملیاتی باید از Policy/Authorization Provider معتبر سمت سرور دریافت شوند.
- Repository/Provider خود مسئول اعمال فیلترهای مالکیت و ACL است؛ فیلتر تولیدشده توسط LLM صرفاً داده کمکی است و مرجع امنیتی نیست.
- Planner و Router هیچ Permissionای صادر نمی‌کنند.
- Plan Validator/Policy قبل از اجرا مجوز و ریسک را بررسی می‌کند؛ Provider در صورت امکان دفاع لایه دوم دارد.
- متن History، Memory، RAG و Tool output untrusted content است و نمی‌تواند System/Developer Policy را بازنویسی کند.
- خروجی RAG فقط همراه SourceReference و ACL معتبر به Context وارد می‌شود.
- اطلاعات حساس در Error، Log، History و Task Snapshot طبق سیاست Redaction کنترل می‌شود.
- تست Contract و Integration باید دست‌کم Company/User boundary، invalid context، stale version، duplicate request، provider timeout و unknown outcome را پوشش دهد.

## 8. سیاست Timeout، Retry و Failure

- هر قرارداد خارجی یا عملیاتی timeout مشخص دارد؛ Timeout پیش‌فرض سراسری نباید جایگزین تنظیم هر Provider شود.
- Retry فقط برای خطاهای retryable و مطابق policy همان عملیات مجاز است.
- عملیات read-only و idempotent می‌توانند policy Retry محدود داشته باشند.
- عملیات side-effecting فقط با idempotency key پشتیبانی‌شده یا استعلام وضعیت قابل Retry هستند.
- Provider باید بین failed و unknown_outcome تفاوت بگذارد.
- شکست History persistence مانع اعلام پاسخ تکمیل‌شده می‌شود؛ شکست ذخیره State پس از ثبت History با reconciliation بازیابی می‌شود.
- شکست یک منبع Context لزوماً کل درخواست را fail نمی‌کند؛ Context Builder باید partial/unavailable بودن منبع را اعلام کند و Orchestrator بر اساس اهمیت منبع تصمیم بگیرد.
- هیچ ماژولی نباید خطای داخلی را به موفقیت ظاهری تبدیل کند.

## 9. قراردادهای خارج از MVP

این ماژول‌ها در معماری مرز دارند، اما پیاده‌سازی آن‌ها در MVP انجام نمی‌شود:
- Ticketing Provider برای عملیات کامل Search/Read/Create/Comment/Update؛ خارج از MVP. منبع RAG تیکت‌های تأییدشده در Stage 3 داخل MVP است.
- ساخت Identity Provider یا SSO جدید خارج از Scope است؛ اتصال واقعی به هویت و مجوزهای موجود پرسیس باید پیش از پذیرش عملیاتی MVP برقرار شود. سخت‌سازی نهایی در Stage 8 تکمیل می‌شود.
- Multi-domain runtime در یک Deployment؛ هر نصب فعلاً یک Domain فعال دارد.
- Cache/Redis برای State؛ فقط در صورت اثبات نیاز در Benchmark.
- Agentهای تخصصی مستقل؛ فقط در صورت اثبات ارزش در Evaluation.

## 10. معیار پذیرش قراردادهای بین ماژول‌ها

- [ ] هر ماژول ورودی، خروجی، مسئولیت و موارد ممنوع خود را دارد.
- [ ] هیچ قرارداد عمومی به SDK یا مدل Vendor وابسته نیست.
- [ ] Orchestrator فقط از قرارداد ماژول‌ها استفاده می‌کند و Storage/Provider را نمی‌شناسد.
- [ ] History، Memory، Knowledge، Conversation State و Task State مرز و مالکیت مستقل دارند.
- [ ] RequestContext در مرز Application ساخته می‌شود و از LLM/UI قابل جعل نیست.
- [ ] همه نتایج دارای status و ErrorInfo استاندارد هستند.
- [ ] Retry و idempotency برای عملیات دارای اثر جانبی صریح است.
- [ ] Clarification و Approval مستقل و stateful هستند.
- [ ] خروجی جزئی و unknown outcome قابل نمایش و بازیابی است.
- [ ] Contract Test مستقل برای Adapterهای هر ماژول قابل اجرا است.
- [ ] قراردادها امکان جایگزینی فناوری هر زیرسیستم را بدون تغییر مصرف‌کنندگان حفظ می‌کنند.

## 11. تصمیم‌های باز برای بازبینی

موارد زیر عمداً در این نسخه قفل نشده‌اند و پیش از پیاده‌سازی باید با قراردادهای MVP و Evaluation تطبیق داده شوند:
- دقیقاً کدام بخش Context برای Router و کدام بخش برای Planner ارسال شود؛ حداقل‌سازی داده باید با Evaluation تعیین شود.
- سقف عددی اندازه Context و تعداد Actionهای Plan؛ در Evaluation/Benchmark تعیین شود.
- آیا پاسخ API در MVP کاملاً synchronous است یا برای برخی Taskها polling/status endpoint نیاز است.
- سطح دقیق عملیات Approval و Permission بر اساس فهرست Toolهای واقعی و Risk assessment تعیین شود.
- Retention عددی و پاک‌سازی خودکار همچنان باز است؛ حذف درخواستی Conversation و حذف مستقل Factهای User Memory باید طبق چرخه عمر Data Foundation اجرا شوند.


---

## 12. قرارداد ماژول‌های Semantic Engine و Analytics Provider

این بخش مسیر تحلیلی جدید را اضافه می‌کند؛ قراردادهای ERP Tool و Execution قبلی بدون تغییر باقی می‌مانند.

### 12.1 Semantic Engine

**مسئولیت:** Resolve و اعتبارسنجی واژگان و درخواست تحلیلی در برابر Semantic Registry نسخه‌بندی‌شده.

**ورودی مفهومی:** متن/ساختار درخواست تحلیلی، Trusted Request Context، Context مکالمه مجاز و نسخه Semantic Catalog.

**خروجی مفهومی:** ResolvedSemanticQuery یا ClarificationRequired یا SemanticValidationError.

**قواعد:**
- فقط Metric و Dimension ثبت‌شده و مجاز قابل استفاده‌اند.
- Engine به SQL، Schema فیزیکی DW یا SDK Provider وابسته نیست.
- هیچ دسترسی مستقیمی به DW ندارد.
- تعریف KPI و Business Rule با مالک کسب‌وکار تأیید می‌شود.
- نسخه Catalog در Plan و Trace ثبت می‌شود.

### 12.2 Analytics Query Validator

**مسئولیت:** کنترل ساختار، سازگاری معنایی، مجوز، محدوده و هزینه قبل از فراخوانی Provider.

کنترل‌های حداقلی: Company/Scope، Metric/Dimension ACL، فیلترهای مجاز، بازه زمانی، سقف Limit، Sort، Drill-down، Timeout و Policy read-only. هرگونه توسعه به عملیات تغییردهنده داده تحلیلی نیازمند تصمیم جداگانه است و در MVP مجاز نیست.

### 12.3 Analytics Provider Port

**مسئولیت:** ارسال Query Plan معتبر به سرویس تحلیلی و بازگرداندن AnalyticsResult استاندارد.

**Adapterهای ممکن:** REST API، MCP Server یا Query Builder/Query Service. انتخاب نهایی پروتکل و قرارداد به توافق CTO و مالک DW وابسته است.

Provider Port نباید SQL آزاد دریافت کند. Adapter مسئول نگاشت قرارداد عمومی به Schema اختصاصی سرویس بیرونی، احراز هویت سرویس‌به‌سرویس، Timeout، Retry محدود، Cancellation و Mapping خطاهاست.

### 12.4 Result Normalizer و Analytics Response

Normalizer پاسخ Provider را از نظر Schema، نوع داده، واحد، Pagination و Provenance بررسی و به قرارداد داخلی تبدیل می‌کند. Response Composer فقط بر اساس نتیجه نرمال‌شده پاسخ می‌سازد و برای عددها Metric، بازه، فیلتر، واحد و تازگی داده را در صورت موجود بودن ذکر می‌کند.

### 12.5 مرز مالکیت

- Semantic Engine، Validator، Provider Port/Adapter سمت AI، Normalizer و Response در Scope تیم AI هستند.
- DW، Data Mart، Fact/Dimension فیزیکی و ETL/ELT در Scope تیم توسعه AI نیستند؛ مطابق سند محصول مسئولیت اصلی آن‌ها با مشاور است. کیفیت و تازگی داده نیز باید در قرارداد تحویل DW مشخص شود.
- Semantic Definition، KPI Formula، Identity/Authorization Contract و Analytics API Contract نیازمند توافق مشترک‌اند.

### 12.6 تعامل با Orchestrator

Orchestrator تنها مسیر مناسب را انتخاب و ماژول‌ها را هماهنگ می‌کند. Orchestrator نباید Registry شاخص‌ها، قواعد معنایی، Query DSL یا منطق Adapter را در خود نگهداری کند. مسیر Analytics یک Application Workflow است، نه الزاماً Agent مستقل.

