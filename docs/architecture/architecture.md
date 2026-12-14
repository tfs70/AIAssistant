# معماری و مسئولیت لایه‌ها

نسخه: 0.1.0  
وضعیت: بازبینی نهایی Stage 0

## 1. اصول طراحی

1. **Plan before Execute:** مدل زبانی حق فراخوانی مستقیم ابزار یا MCP را ندارد.
2. **Deterministic execution:** Python طرح را اعتبارسنجی می‌کند و Executor فقط Actionهای مجاز و معتبر را اجرا می‌کند.
3. **Provider independence:** منطق کاربردی نباید به MCP، Ollama، Elasticsearch، SQL Server یا Streamlit وابسته باشد.
4. **State is not memory:** وضعیت کار نیمه‌تمام مکالمه از حافظه بلندمدت کاربر جداست.
5. **Operational data vs knowledge:** داده زنده ERP از طریق Provider عملیاتی دریافت می‌شود؛ RAG برای مستندات سازمانی و تیکت‌های تأییدشده است؛ بازیابی History مکالمات Repository مستقل دارد.
6. **Explicit side effects:** عملیات تغییردهنده داده باید دارای سطح ریسک، سیاست تأیید و کنترل تکرار باشد.
7. **Traceability:** تصمیم، Plan، Action، نتیجه ابزار و منبع پاسخ باید قابل ردیابی باشند.

## 2. نمای لایه‌ای

```text
UI (Streamlit now; API clients later)
        |
        v
Application
  Conversation Manager
  Orchestrator
  Planner / Clarification
  Execution Coordinator
  Response Composer
        |
        +----------------------+
        |                      |
        v                      v
Domain                    Application Ports
  Conversation             LLM Provider
  Plan / Action             Tool Provider
  Tool Contracts            Conversation History Repository
  Request Context           User Memory Repository
  Context / Citation        Knowledge / RAG Provider
                            SQL State Repositories
        |                      |
        +-----------+----------+
                    |
                    v
Infrastructure
  LLM Provider (Ollama in development)
  Elasticsearch (History / Memory / Knowledge)
  SQL Server (Conversation / Task / Clarification / Approval State)
  ERP Provider (current MCP adapter)
  Ticketing Provider (future extension; outside MVP)
  RAG ingestion / retrieval pipeline
  File storage
  Logging / tracing
```

## 3. مسئولیت لایه‌ها

### UI
- نمایش پیام‌ها و وضعیت استاندارد AssistantResponse
- ارسال شناسه مکالمه و پیام کاربر
- نمایش سؤال تکمیلی، گزینه‌ها، تأیید و خطا
- نمایش جدول‌ها، منابع و Citation
- فاقد منطق انتخاب ابزار یا اجرای مستقیم MCP

### API
- مرز ورودی مستقل برای UIها و کلاینت‌های آینده
- اعتبارسنجی Request و تبدیل آن به Application Command
- برگرداندن AssistantResponse
- در این فاز فایل‌های API خالی‌اند؛ تکمیل آن‌ها بخشی از فاز UI/API است، نه پیش‌نیاز طراحی قراردادها

### Conversation Manager
- ایجاد/بازیابی مکالمه
- هماهنگی History و بارگذاری ConversationState؛ بازیابی History برای ساخت Context مکالمه از طریق Context Builder انجام می‌شود.
- مدیریت چرخه عمر درخواست
- ذخیره پیام‌ها و تغییرات State
- جلوگیری از اجرای مجدد ناخواسته یک درخواست
- تحویل Turn پذیرفته‌شده و ConversationSnapshot به Orchestrator؛ ذخیره Assistant Message پس از دریافت نتیجه

### Context Builder و Memory Manager
- Context Builder، RoutingContext حداقلی و سپس ContextBundle متناسب با مسیر را می‌سازد.
- History، User Memory و Company Knowledge را فقط از قراردادهای Repository/Provider مستقل می‌خواند.
- Memory Manager مالک استخراج، تأیید، چرخه عمر و بازیابی Factهای پایدار User است.
- Conversation State در SQL Server باقی می‌ماند و با Memory یا History ادغام نمی‌شود.
- هر قطعه Context، منبع و Provenance خود را حفظ می‌کند؛ محتوای بازیابی‌شده داده غیرقابل‌اعتماد است، نه دستور سیستمی.

### Orchestrator
- دریافت Turn پذیرفته‌شده از Conversation Manager و اجرای Scope Guard پیش از Retrieval/LLM.
- انتخاب مسیر سطح بالا از طریق Router؛ Domain فعال از پیکربندی نصب می‌آید و در هر پیام تعیین نمی‌شود.
- ساخت Context موردنیاز و بازیابی Candidate Toolها فقط برای مسیرهای Tool.
- هماهنگی Planner، Plan Validator/Policy، Clarification/Approval Manager و Execution Coordinator.
- هدایت نتایج معتبر به Response Composer؛ بدون Query مستقیم مخزن یا اجرای مستقیم Provider.
- در نسخه اول یک Runtime مرکزی است؛ Capabilityها Agent مستقل نیستند.

### Planner
- تولید خروجی ساختاریافته مطابق Plan Contract
- انتخاب فقط از ابزارهای ارائه‌شده در Candidate Set
- اعلام اطلاعات ناقص از طریق Clarification
- عدم فراخوانی ابزار و عدم جعل نتیجه اجرا

### Plan Validator
- بررسی نسخه Schema، ساختار Plan و تعداد Actionها
- بررسی وجود Tool در Registry و مجاز بودن آن برای Domain
- اعتبارسنجی JSON Schema ورودی
- اعتبارسنجی وابستگی‌ها، نوع داده و قواعد معنایی
- رد Action ناشناخته، پارامتر اضافی غیرمجاز یا وابستگی دوری
- بررسی سیاست تأیید و ریسک پیش از اجرا

### Execution Coordinator / Executor
- اجرای Actionهای معتبر
- رعایت ترتیب وابستگی‌ها
- اجرای موازی فقط برای Actionهای مستقل و امن
- اعمال Timeout، Retry محدود و Idempotency
- ثبت ExecutionResult برای هر Action
- هیچ Actionای را صرفاً به دلیل متن تولیدشده توسط مدل اجرا نمی‌کند

### Response Composer
- تولید پاسخ از نتایج واقعی و معتبر
- اعلام شکست جزئی یا کامل
- ارائه Citation برای RAG
- عدم نسبت‌دادن نتیجه فرضی به ابزار

### Tool Registry
- فهرست واحد و قابل جست‌وجوی ابزارها
- نگهداری ToolDefinition و نسخه Schema
- نگاشت ابزار به Provider و Domain
- نگهداری سطح ریسک، اثر جانبی و سیاست تأیید
- ارائه Candidate Set کوچک و مرتبط به Planner به‌جای تمام ابزارها

## 4. Provider boundaries

### ERP Provider
- دسترسی به داده و عملیات ERP از MCP فعلی یا Adapterهای آینده
- نگاشت قرارداد داخلی Tool به نام و Schema واقعی MCP
- تبدیل خطاهای MCP به خطاهای استاندارد داخلی
- منبع معتبر داده‌های زنده ERP

### Ticketing Provider
- اتصال مستقل به MCP سیستم Ticketing موجود
- عملیات Search/Read/Create/Comment/Update فقط در صورت وجود ابزار واقعی
- عدم ادغام منطق Ticketing با ERP Provider
- عملیات تغییردهنده داده تابع Confirmation و Idempotency است

### RAG Provider
- Ingestion و Retrieval دو Pipeline مستقل
- Ingestion دوره‌ای/دستی، خارج از مسیر هر پیام کاربر
- Retrieval با Metadata، فیلتر دسترسی، امتیاز و Provenance
- خروجی ساختاریافته شامل Document/Chunk/Page/Score/Version
- RAG برای اسناد و دانش سازمانی/تیکت‌های تأییدشده؛ نه وضعیت لحظه‌ای Ticket یا ERP و نه جایگزین Conversation History

### Persistence Providers
- Conversation History، User Memory و Company Knowledge هرکدام Repository/Provider مستقل روی Elasticsearch دارند.
- Conversation State، Task State، Clarification و Approval State از Repositoryهای مستقل SQL Server استفاده می‌کنند.
- هیچ Provider یا Repository مالک داده زیرسیستم دیگر نیست؛ هرکدام از طریق قرارداد عمومی قابل جایگزینی‌اند.
- Mem0 یا فناوری جدید فقط پس از Benchmark و بررسی Isolation قابل ارزیابی است.

### LLM Provider
- انتزاع مدل و Structured Output
- امکان جایگزینی مدل بدون تغییر منطق Orchestrator
- ثبت نام/نسخه مدل و Prompt در Trace و Evaluation

## 5. Domain و Business Capability

در هر نصب فقط یک Domain اصلی فعال است؛ برای مثال Distribution یا Insurance. فهرست زیر نمونه Capabilityهای ممکن در Domain پخش است، نه فهرست Domainهای مستقل:

- Sales
- Purchase
- Knowledge
- Marketing و Inventory در توسعه‌های بعدی
- تیکت‌های تأییدشده به‌عنوان منبع Knowledge در RAG MVP؛ گردش‌کار کامل Ticketing به‌عنوان Integration مستقل خارج از MVP

این Capabilityها Tool Group، قواعد، Workflow و Context تخصصی خود را دارند؛ اما در نسخه اول Agent یا Orchestrator مستقل نیستند. Orchestrator مرکزی آن‌ها را در چارچوب Domain فعال هماهنگ می‌کند.

## 6. ساختار پیشنهادی مخزن

این ساختار مقصد تدریجی است؛ نباید همه پوشه‌ها یک‌باره ساخته یا همه فایل‌ها یک‌باره جابه‌جا شوند.

```text
AIAssistant/
  api/
  application/
    conversation/
    orchestration/
    planning/
    clarification/
    execution/
    response/
  domain/
    conversations/
    planning/
    tools/
    agents/
    context/
    memory/
  infrastructure/
    llm/
    persistence/
    mcp/
      erp/
      ticketing/
    rag/
      ingestion/
      parsing/
      chunking/
      embedding/
      indexing/
      retrieval/
      evaluation/
  ui/
  tests/
    unit/
    integration/
    evaluation/
    safety/
  docs/
    architecture/
  scripts/
  config/
```

## 7. موارد خارج از محدوده فعلی

- پیاده‌سازی SSO یا سامانه احراز هویت جدید؛ محصول باید به هویت/مجوز موجود پرسیس متصل شود.
- سخت‌سازی Production، HA و ظرفیت‌سنجی نهایی؛ اصل استقرار کامل Local/On-Prem و کنترل دسترسی پرسیس جزو معیار تحویل MVP است.
- بازنویسی ERP MCP Server؛ Adapter و قرارداد سمت AI کافی است.
- ساخت سیستم Ticketing جدید یا گردش‌کار کامل Ticketing؛ تیکت‌های تأییدشده به‌عنوان منبع RAG در MVP باقی می‌مانند.
- مهاجرت Vector Store بدون Benchmark
- Multi-agent distributed orchestration


## 8. معماری محصول چندحوزه‌ای (تصمیم تأییدشده)

### 8.1 مدل محصول
این پروژه یک Shared AI Assistant Platform برای صنایع مختلف است؛ اما هر نصب یا نسخه عملیاتی دقیقاً به یک حوزه کسب‌وکار (Domain) اختصاص دارد. برای مثال، یک نصب Distribution و نصب دیگری Insurance است. یک نصب واحد چند Domain مستقل را هم‌زمان فعال نمی‌کند.

### 8.2 Domain در برابر Business Capability
Domain حوزه اصلی کسب‌وکار است؛ Capability بخش تخصصی داخل همان حوزه است.

| Domain: Distribution | Business Capability |
|---|---|
| پخش | خرید |
| پخش | فروش |
| پخش | بازاریابی |
| پخش | انبار |
| پخش | تأمین‌کنندگان |
| پخش | گزارش‌ها |

Capabilityها در نسخه اول ماژول‌ها، گروه‌های ابزار، قواعد و Workflowهای تخصصی هستند؛ نه Agentهای مستقل. Orchestrator مرکزی درخواست را در چارچوب Domain نصب‌شده تحلیل و Capability مرتبط را انتخاب می‌کند.

### 8.3 Shared Core و Domain Package
Shared Core شامل Conversation Lifecycle، Orchestration، Planning، Clarification، Tool Registry، Validation، Execution، Memory Abstractions، RAG Engine، Observability و Evaluation است.

هر Domain Package شامل موارد زیر است:
- Manifest و شناسه/نسخه Domain
- واژگان و Entityهای کسب‌وکار
- Business Rules و Policyهای حوزه
- Capabilityها و توضیحات مرز هرکدام
- Tool Definitions و نگاشت به Providerها
- Workflowها و الگوهای Intent/Clarification
- پیکربندی دانش و منابع RAG
- Dataset و معیارهای Evaluation تخصصی

### 8.4 اصل توسعه‌پذیری
اضافه‌کردن Domain جدید باید با پیاده‌سازی قراردادهای Domain Package و اتصال Providerهای آن ممکن باشد. کد Core نباید شامل شرط‌های وابسته به نام صنایع باشد. Domain فعال از پیکربندی نصب می‌آید؛ مدل زبانی حق تغییر Domain فعال را ندارد. اگر قابلیتی در Domain نصب‌شده وجود نداشته باشد، سیستم باید شفاف اعلام کند.

### 8.5 نسخه محصول و شرکت
- یک نسخه Domain می‌تواند به شرکت‌های متعدد در همان صنعت ارائه شود.
- هر نصب/Workspace دارای یک Domain Package فعال است.
- تنظیمات، Provider credentials، داده‌ها و Knowledge هر شرکت باید در مرز نصب/Workspace خودش نگهداری شود.
- Tenant/Workspace و جداسازی داده‌ها در این مرحله فقط مرز طراحی آینده‌اند؛ پیاده‌سازی اجرایی Auth و multi-tenancy خارج از محدوده فعلی است.
- بخش‌های خرید، فروش و انبار در یک نصب پخش، قابلیت‌های همان Domain هستند.

### 8.6 Agent Strategy
در نسخه اول فقط یک Runtime/Orchestrator مرکزی وجود دارد. Domain و Capabilityها با Metadata، قواعد، Tool Groups، Prompt Fragments و Workflow Definitions تخصصی می‌شوند. Specialist Agent مستقل فقط در آینده و بر اساس Evaluation و شواهد پیچیدگی توجیه می‌شود. هیچ Agentی مجاز نیست Validation و Execution مشترک را دور بزند.

### 8.7 انتخاب زیرساخت داده
- Elasticsearch مخزن اصلی و هدف برای Conversation History، User Memory و Company Knowledge/RAG است؛ هرکدام قرارداد، Index، Repository و چرخه عمر مستقل دارند.
- SQL Server مخزن Conversation State، Task State، Clarification و Approval State است.
- Chroma فقط بخشی از نمونه/پیاده‌سازی فعلی است؛ مقصد معماری MVP برای داده‌های برداری Elasticsearch است. مهاجرت عملی باید با Benchmark، Backfill و تست سازگاری انجام شود.
- PostgreSQL در معماری MVP استفاده نمی‌شود.
- فایل/Blob Storage برای فایل اصلی اسناد در صورت نیاز، مستقل از مخازن متنی/برداری انتخاب می‌شود.
- هیچ‌یک از قراردادهای ماژول‌ها نباید به نام Index، Table، Query DSL یا SDK این فناوری‌ها وابسته باشد.

## 9. Scope Guard و مرزهای بازیابی اطلاعات

### 9.1 محدوده فعالیت دستیار

این محصول یک دستیار تخصصی ERP است، نه یک چت‌بات عمومی. هر درخواست باید پیش از انتخاب Tool یا بازیابی دانش از نظر ارتباط با Domain فعال بررسی شود.

- در نسخه اول، Domain فعال `Distribution` است.
- Capabilityهای عملیاتی فعال در شروع: `Sales` و `Purchase`.
- راهنمای استفاده از ERP، فرم‌ها، فیلدها و فرایندهای ثبت‌شده از مسیر `ERP Guidance` و Knowledge Retrieval پاسخ داده می‌شود.
- درخواست‌های خارج از ERP، فرایندهای سازمانی و Capabilityهای ثبت‌شده باید با پاسخ Out-of-Scope رد شوند؛ نباید به Chat عمومی، Tool یا RAG عمومی هدایت شوند.
- احوال‌پرسی و پیام‌های کوتاه اجتماعی مرتبط با جریان مکالمه مجازند، اما مجوز پاسخ‌گویی عمومی خارج از Domain نیستند.

Scope Guard باید در لایه Application و Python enforce شود. Prompt مدل به‌تنهایی مرز امنیتی یا اجرایی محسوب نمی‌شود. هیچ Plan یا Tool خارج از Domain/Capability فعال نباید اعتبارسنجی یا اجرا شود.

### 9.2 مسیرهای مستقل اطلاعاتی

Context Builder باید منابع زیر را از هم تفکیک کند و فقط منابع مرتبط با درخواست را بازیابی کند:

| منبع | مسئولیت | محدوده |
|---|---|---|
| Recent Conversation | چند پیام اخیر برای پیوستگی Turn جاری | همان Conversation |
| Conversation Retrieval | جست‌وجوی معنایی/متنی در مکالمات قبلی | همان User و محدوده دسترسی مجاز |
| Long-term Memory | Factها و ترجیحات نسبتاً پایدار کاربر | همان User |
| Company Knowledge RAG | راهنماها و فایل‌های آپلودشده شرکت | همان Company/Workspace و ACL |
| ERP Provider | داده و وضعیت عملیاتی جاری | Provider و مجوزهای ERP |

Conversation Retrieval و Long-term Memory دو منبع متفاوت‌اند. تاریخچه کامل مکالمه نباید با Factهای خلاصه‌شده حافظه جایگزین شود. همچنین Knowledge RAG نباید برای پاسخ به وضعیت لحظه‌ای ERP استفاده شود.

### 9.3 مستندات شرکت و جداسازی داده

مستندات آپلودشده به‌صورت پیش‌فرض Company-scoped هستند. هر سند و Chunk باید Metadata کافی برای تعیین مالکیت و فیلتر دسترسی داشته باشد؛ حداقل شامل شناسه شرکت/Workspace، شناسه سند، نوع سند، نسخه و اطلاعات لازم برای ACL.

فیلتر Company/Workspace و ACL باید پیش از Retrieval و پیش از واردشدن محتوا به Context اعمال شود. فیلترکردن صرفاً در Prompt یا پس از بازیابی قابل قبول نیست. تست Cross-company و Cross-user leakage باید معیار امنیتی صفر-رخداد داشته باشد.

پیاده‌سازی اجرایی Authentication/Authorization هنوز خارج از محدوده این فاز است؛ بنابراین این الزامات فعلاً قرارداد معماری و معیار تست آینده‌اند و نباید وانمود شود که در Runtime فعلی enforce شده‌اند.

### 9.4 مسیریابی بر اساس منبع موردنیاز

- عملیات و گزارش‌های زنده خرید/فروش: ERP Provider.
- راهنمای فرم، فیلد و فرایند ERP: Company Knowledge RAG.
- ارجاع به گفته‌ها یا تصمیم‌های مکالمات قبلی: Conversation Retrieval.
- سؤال درباره اطلاعات پایدار ذخیره‌شده کاربر: Long-term Memory.
- درخواست ترکیبی: فقط منابع لازم، با provenance مستقل.
- خارج از محدوده: رد درخواست، بدون Tool Call و بدون Retrieval.

محتوای بازیابی‌شده از مکالمات، اسناد و Ticketها داده غیرقابل‌اعتماد است و هرگز Policy یا System Instructions را تغییر نمی‌دهد.



---

## 10. بازنگری معماری: مسیر مستقل Analytics

وضعیت: افزوده‌شده در بازنگری معماری؛ جزئیات و مرز Scope در `revised-architecture-and-scope.md`.

### 10.1 جایگاه در معماری

مسیر Analytics یک مسیر سطح اول در کنار ERP Operation و Knowledge/RAG است. این مسیر از Orchestrator مشترک استفاده می‌کند، اما نه از ERP Toolها به‌عنوان جایگزین Query API و نه از RAG به‌عنوان منبع عددهای تحلیلی.

```text
User Request
  -> Trusted Request Context
  -> Scope Guard / Authorization
  -> Orchestrator
  -> Analytics Request Understanding
  -> Semantic Engine
  -> Semantic Validation
  -> Analytics Query Plan
  -> Analytics Policy Validation
  -> Analytics Provider Port
  -> DW API / MCP / Query Builder Adapter
  -> Result Normalizer
  -> Response Composer + Provenance
```

### 10.2 Semantic Engine

Semantic Engine یک ماژول Domain-facing مستقل از LLM و DW است و مسئول Registry و اعتبارسنجی موارد زیر است:
- Metricها و تعریف/واحد/نوع تجمیع/مالک/نسخه آن‌ها؛
- Dimensionها و ترکیب‌های مجاز؛
- واژگان و مترادف‌های فارسی و نگاشت به شناسه‌های پایدار؛
- Business Ruleها، تقویم و تبدیل واحدهای مورد توافق؛
- روابط معنایی مجاز و مسیرهای Drill-down؛
- اعتبارسنجی Query Plan و تشخیص ابهام.

فرمول KPI و معنای کسب‌وکاری آن باید با Product Owner و مالک DW تأیید شود. مدل زبانی مجاز نیست Metric یا فرمول ناشناخته را اختراع کند.

### 10.3 Analytics Provider

Analytics Provider یک Application Port است. Adapterهای Infrastructure می‌توانند به REST API، MCP یا Query Builder توافق‌شده متصل شوند. Core نباید نوع پروتکل یا Schema اختصاصی DW را بشناسد.

Analytics Provider فقط Query Plan ساختاریافته و معتبر دریافت می‌کند. اجرای SQL آزاد تولیدشده توسط LLM ممنوع است. کنترل مجوز و محدودیت Query باید هم در سمت AI و هم در Provider/DW تا حد امکان اعمال شود.

### 10.4 تفکیک مسئولیت

تیم AI مسئول Semantic Engine، فهم درخواست، اعتبارسنجی، ساخت Plan، Provider Adapter سمت خود، نرمال‌سازی نتیجه و پاسخ است. مطابق RACI سند محصول، مسئولیت اصلی طراحی و پیاده‌سازی DW و ETL/ELT با مشاور است و تیم توسعه AI مجری آن نیست؛ اگر تیم DW جداگانه‌ای کار را اجرا کند، مسئولیت تحویل با مشاور باقی می‌ماند. قرارداد اتصال و معنای KPI مسئولیت مشترک و نیازمند توافق است.

### 10.5 امنیت و ردیابی

هر درخواست تحلیلی باید با Trusted Request Context اجرا شود و دسترسی Metric، Dimension، Company/Scope و محدودیت ردیف/زمان/هزینه بررسی شود. Trace باید شناسه Provider Query، نسخه Semantic Model، فیلترهای نهایی، زمان اجرا و Data Freshness در دسترس را ثبت کند.

