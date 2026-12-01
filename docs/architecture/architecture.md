# معماری و مسئولیت لایه‌ها

نسخه: 0.1.0  
وضعیت: پیش‌نویس

## 1. اصول طراحی

1. **Plan before Execute:** مدل زبانی حق فراخوانی مستقیم ابزار یا MCP را ندارد.
2. **Deterministic execution:** Python طرح را اعتبارسنجی می‌کند و Executor فقط Actionهای مجاز و معتبر را اجرا می‌کند.
3. **Provider independence:** منطق کاربردی نباید به MCP، Ollama، Chroma یا Streamlit وابسته باشد.
4. **State is not memory:** وضعیت کار نیمه‌تمام مکالمه از حافظه بلندمدت کاربر جداست.
5. **Operational data vs knowledge:** داده زنده ERP/Ticketing از طریق Provider عملیاتی دریافت می‌شود؛ RAG برای دانش و محتوای تاریخی است.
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
  Tool Contracts            Memory Repository
  User Context              RAG Provider
  Context / Citation        Ticketing Provider
        |                      |
        +-----------+----------+
                    |
                    v
Infrastructure
  Ollama
  PostgreSQL (proposed)
  MCP - ERP
  MCP - Ticketing
  Chroma / RAG pipeline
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
- بارگذاری History و ConversationState
- مدیریت چرخه عمر درخواست
- ذخیره پیام‌ها و تغییرات State
- جلوگیری از اجرای مجدد ناخواسته یک درخواست
- فراخوانی Orchestrator و Response Composer

### Context & Memory Service
- گردآوری Context موردنیاز از منابع مجاز
- نگهداری منشأ و نوع هر قطعه Context
- جداسازی History، State، User Memory و RAG Documents
- اعمال محدودیت اندازه Context و اولویت‌بندی منابع
- محتوای بازیابی‌شده را داده غیرقابل‌اعتماد می‌داند، نه دستور سیستمی

### Orchestrator
- تعیین Domain و نوع درخواست
- بازیابی Candidate Toolها از Registry
- فراخوانی Planner با ابزارهای کاندید
- تشخیص نیاز به Clarification
- هماهنگی اجرای Actionها و ساخت پاسخ
- در نسخه اول یک Runtime مرکزی است؛ Domain Agentها پیکربندی/ماژول تخصصی‌اند، نه سرویس‌های مستقل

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
- RAG برای دانش و تاریخچه؛ نه وضعیت لحظه‌ای Ticket یا ERP

### Memory Provider
- ذخیره History، State و User Memory در مخازن منطقی جدا
- Repository interface در Domain/Application
- انتخاب تکنولوژی ذخیره‌سازی قابل تعویض
- Mem0 فقط پس از Benchmark و بررسی Isolation انتخاب می‌شود

### LLM Provider
- انتزاع مدل و Structured Output
- امکان جایگزینی مدل بدون تغییر منطق Orchestrator
- ثبت نام/نسخه مدل و Prompt در Trace و Evaluation

## 5. دامنه‌های منطقی

- Sales
- Purchase
- Inventory
- Knowledge
- Support
- Ticketing

در نسخه اول Domainها Tool Group و Prompt/Policy تخصصی هستند. ساخت Agent مستقل فقط وقتی انجام می‌شود که Benchmark نشان دهد تفکیک کیفیت یا نگهداشت را بهتر می‌کند.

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

- ERP Login، SSO، JWT و اتصال هویت واقعی
- فعال‌سازی Authentication/Authorization
- استقرار On-Prem و Deployment Automation
- بازنویسی ERP MCP Server
- ساخت سیستم Ticketing جدید
- مهاجرت Vector Store بدون Benchmark
- Multi-agent distributed orchestration
