# سند بازنگری معماری و محدوده پروژه AI Assistant

- نسخه: 1.0.0
- وضعیت: پیش‌نویس پیشنهادی برای توافق CTO، مشاور و مدیر پروژه
- شاخه: `architecture/phase-0`
- تاریخ: 2026-12-13
- دامنه: پلتفرم دستیار هوشمند سازمانی پرسیس؛ MVP حوزه توزیع با قابلیت‌های خرید و فروش

> این سند، معماری پایه و تصمیم‌های قبلی پروژه را با انتظارات جدید محصول هم‌راستا می‌کند. تا زمان تأیید ذی‌نفعان، تغییرات آن «پیشنهاد معماری» محسوب می‌شوند. این سند مجوز تغییر کد یا بازکردن مجدد تصمیم‌های تثبیت‌شده Router/Planner نیست.

## 1. خلاصه مدیریتی

هدف، ساخت یک پلتفرم AI سازمانی On-Prem و قابل توسعه است که در نسخه نخست برای ERP توزیع پرسیس و قابلیت‌های خرید و فروش عرضه می‌شود. پلتفرم باید علاوه بر پاسخ‌گویی مبتنی بر اسناد و اجرای کنترل‌شده عملیات ERP، بتواند درخواست‌های تحلیلی کسب‌وکار را به شاخص‌ها و ابعاد معنایی معتبر تبدیل کند و آن‌ها را از طریق یک سرویس تحلیلی بیرونی اجرا کند.

**طراحی و پیاده‌سازی Data Warehouse و ETL/ELT خارج از Scope تیم توسعه AI است.** مطابق سند Product Feature List، مسئولیت اصلی طراحی و پیاده‌سازی DW و ETL با مشاور است و CTO در طراحی مشارکت و بر خروجی کنترل دارد؛ تیم توسعه AI مجری این بخش نیست. اگر اجرای فیزیکی به تیم/پیمانکار DW جداگانه واگذار شود، این واگذاری باید زیر مسئولیت و تحویل‌پذیری مشاور در RACI ثبت شود. تیم AI مسئول Semantic Engine، قرارداد Analytics، Provider Adapter سمت خود، کنترل درخواست و ارائه پاسخ است.

سه تغییر معماری اصلی:

1. افزودن **Semantic Engine** مستقل از LLM و Data Warehouse برای تعریف و اعتبارسنجی Metric، Dimension، اصطلاحات و قواعد کسب‌وکار.
2. افزودن **Analytics Provider** به‌عنوان مرز اتصال مستقل به API، MCP یا Query Builder مورد توافق با تیم DW.
3. جداسازی مسیر **تحلیل داده** از مسیر **عملیات ERP**؛ این دو می‌توانند از Orchestrator مشترک استفاده کنند، اما قرارداد، سیاست اجرا، Provider و قالب نتیجه متفاوت دارند.

این سند همچنین Roadmap و RACI را اصلاح می‌کند تا مالکیت معماری، تصمیم‌گیری، پیاده‌سازی، تعریف شاخص‌ها و انتقال دانش روشن باشد.

## 2. مبنا و اصولی که حفظ می‌شوند

موارد زیر تصمیم‌های قبلی پروژه‌اند و با این بازنگری لغو نمی‌شوند:

- Shared AI Core مستقل از صنعت؛ هر نصب در MVP یک Domain فعال دارد.
- Domain پخش دارای Capabilityهایی مانند خرید، فروش، بازاریابی و انبار است. Capabilityها در MVP Agent مستقل نیستند.
- یک Orchestrator مرکزی درخواست‌ها را هماهنگ می‌کند؛ ایجاد Specialist Agent مستقل فقط در صورت اثبات نیاز با Evaluation مجاز است.
- Scope Guard باید پیش از LLM، Retrieval و Tool Execution درخواست خارج از Domain/Capability مجاز را رد کند.
- LLM فقط Plan یا خروجی ساختاریافته تولید می‌کند؛ اجرای ابزار و کنترل سیاست‌ها در کد قطعی انجام می‌شود.
- Plan قبل از اجرا اعتبارسنجی می‌شود؛ اجرای Action فقط از Tool Registry و Execution Layer عبور می‌کند.
- Clarification برای اطلاعات ناقص و Approval/Confirmation برای عملیات حساس استفاده می‌شود.
- RAG برای دانش و اسناد است، نه منبع حقیقت داده عملیاتی و لحظه‌ای ERP یا Analytics.
- ERP منبع حقیقت هویت و داده عملیاتی ERP است؛ هویت ارسالی UI به‌تنهایی قابل اعتماد نیست.
- Conversation State، Task State، Clarification و Approval در SQL Server نگهداری می‌شوند.
- Conversation History، User Memory و Company Knowledge/RAG در Elasticsearch نگهداری می‌شوند؛ هرکدام Repository، Index، ACL و چرخه عمر مستقل دارند.
- PostgreSQL در MVP استفاده نمی‌شود. Redis نیز بدون نیاز اثبات‌شده در Benchmark به معماری اضافه نمی‌شود.
- Providerها و فناوری‌های زیرساختی از طریق Port/Adapter قابل جایگزینی‌اند.
- گردش‌کار کامل Ticketing (ایجاد، تغییر وضعیت و مدیریت تیکت) در MVP نیست؛ اما تیکت‌های تأییدشده باید در صورت ارائه منبع و مجوز، به‌عنوان منبع دانشی RAG در MVP قابل استفاده باشند.
- انتخاب ابزار و بهینه‌سازی Router/Planner فعلاً Freeze است؛ بازنگری آن فقط با شواهد Evaluation سرتاسری و تصمیم صریح معماری انجام می‌شود.

## 3. Architecture Gap Analysis

وضعیت در این جدول به معنی وجود یا عدم وجود قابلیت در طراحی/کد فعلی است؛ «موجود در طراحی» الزاماً به معنی پیاده‌سازی Production-ready نیست.

| حوزه | وضعیت فعلی | انتظار محصول / شکاف | اقدام معماری |
|---|---|---|---|
| Shared Core و Domain Package | در معماری تعریف شده | حفظ قابلیت توسعه برای حوزه‌های دیگر بدون شرط‌های صنعت‌محور در Core | حفظ تصمیم؛ تکمیل قرارداد Domain Package و نسخه‌بندی |
| Orchestration | Orchestrator مرکزی و Plan-based در طراحی تعریف شده | هماهنگی ERP، RAG، Memory و Analytics در یک جریان کنترل‌شده | توسعه تدریجی Orchestrator؛ بدون Multi-Agent پیچیده در MVP |
| ERP Integration | ERP MCP موجود و Provider boundary تعریف شده | پشتیبانی از Adapterهای متنوع و کنترل دسترسی | تکمیل Generic Connector/Provider contract و Permission enforcement |
| Data Warehouse | مسئولیت اصلی مشاور طبق سند محصول؛ خارج از Scope تیم توسعه AI | اتصال استاندارد و امن به سرویس تحلیلی DW | تعریف Integration Contract مشترک؛ تیم توسعه AI DW را طراحی/پیاده‌سازی نمی‌کند |
| Analytics Request Path | مسیر مستقل و کامل هنوز تثبیت نشده | تبدیل پرسش طبیعی به درخواست تحلیلی معتبر و قابل اجرا | ایجاد Analytical Request Pipeline مستقل از ERP Tool Path |
| Semantic Engine | به‌صورت ماژول مستقل تعریف نشده | تعریف KPI، Dimension، اصطلاحات فارسی، واحدها، تقویم و قواعد کسب‌وکار | ایجاد Semantic Engine مستقل و نسخه‌بندی‌شده |
| Analytics Provider | Provider مستقل وجود ندارد | اتصال از طریق API، MCP یا Query Builder | تعریف Port و Adapter؛ وابسته نکردن Core به پروتکل DW |
| Query validation & execution | اعتبارسنجی Plan/Tool در مسیر ERP وجود دارد | کنترل مجوز، هزینه، محدوده، زمان اجرا و نوع Query تحلیلی | Analytics Policy Validator و Controlled Executor |
| Reporting & Visualization | پاسخ متنی و خروجی ابزار موجود است | جدول، رتبه‌بندی، مقایسه، روند و توضیح منبع داده | Result Normalizer و Response/Presentation Contract |
| RAG / Knowledge | در Roadmap و قراردادها تعریف شده؛ اجرای کامل در Stage 3 | جست‌وجوی دانش سازمانی با ACL و Provenance | حفظ Stage 3؛ تفکیک از داده‌های تحلیلی و عملیاتی |
| History / Memory / State | قراردادها و بخشی از Data Foundation پیاده‌سازی شده | استقلال، جداسازی کاربر/شرکت و چرخه عمر | ادامه Stage 2؛ ES برای History/Memory/Knowledge و SQL Server برای State |
| Model Provider | انتزاع اولیه در معماری تعریف شده | قابلیت تعویض مدل و ثبت نسخه/کیفیت | تکمیل Model Provider و Model Configuration؛ بدون پیچیدگی Multi-model در MVP |
| Identity & Authorization | اصول طراحی مشخص؛ Auth واقعی هنوز کامل نیست | مجوز در سطح شرکت، کاربر، رکورد، فیلد و سلسله‌مراتب | Authorization Provider متصل به ERP؛ کنترل قبل از Retrieval و Execution |
| API / Chatbot | Streamlit نمونه فعلی است؛ API مستقل در Roadmap | API پایدار و UI محصولی مستقل از Core | Stage 7؛ Streamlit صرفاً کلاینت توسعه باقی بماند |
| Admin & Configuration | پنل مدیریتی محصولی تعریف/پیاده‌سازی نشده | مدیریت اتصال‌ها، مدل، منابع دانش، تنظیمات و وضعیت سرویس | پنل پایه در Stage 7؛ تنظیمات حساس و مجوزدار |
| Evaluation | Dataset و ارزیابی Routing وجود دارد | کیفیت End-to-End برای عملیات، Analytics، RAG، امنیت و پاسخ | گسترش Evaluation سرتاسری؛ عدم بهینه‌سازی بر مبنای یک تست منفرد |
| Observability | Logging/Tracing پایه در معماری دیده شده | Trace کامل از درخواست تا مدل، Retrieval، Provider و پاسخ | OpenTelemetry، متریک‌های AI و Analytics، Audit و داشبورد |
| Production readiness | اجرای توسعه‌ای موجود است | استقرار On-Prem، پشتیبان‌گیری، بازیابی، ارتقا و عملیات | Stage 8 با Benchmark و آزمون بازیابی |

### 3.1 شکاف‌های با اولویت بالا

1. نبود Semantic Engine و قرارداد معنایی شاخص‌ها.
2. نبود مسیر مستقل Analytics و Analytics Provider.
3. نبود قرارداد رسمی و توافق‌شده بین تیم AI و مالک DW.
4. ناکامل بودن Authorization واقعی و تست‌های عدم نشت داده.
5. نیاز به Evaluation سرتاسری که کیفیت همه مسیرها را پوشش دهد.
6. روشن نبودن مالکیت تصمیم‌های معماری، پذیرش خروجی و انتقال دانش در RACI.

## 4. Revised Architecture

### 4.1 نمای سطح بالا

```text
                         User / Client UI
                                |
                         API / Identity
                                |
                   Trusted Request Context
                                |
                 Scope Guard / Authorization
                                |
                         Orchestrator
                                |
             Intent & Capability Coordination
             /              |                 \
            /               |                  \
   ERP Operation       Knowledge/RAG       Analytics Request
        |                    |                    |
  Tool Registry        Knowledge Provider    Semantic Engine
  Plan Validation      ACL + Retrieval       Metric/Dimension
  Execution Policy     Provenance            Business Rules
        |                    |                    |
  ERP Provider          Elasticsearch        Semantic Validation
  (MCP / API)                                  |
                                               v
                                      Analytics Query Plan
                                               |
                                      Analytics Policy Check
                                               |
                                      Analytics Provider
                                               |
                                  DW API / MCP / Query Builder
                                               |
                                      Result Normalizer
                                               |
                              Response Composer / Provenance
                                               |
                                       UI Response
```

Conversation History، User Memory و Conversation/Task State در این نما سرویس‌های پشتیبان مستقل‌اند و بر اساس نیاز مسیر، Context مجاز را تأمین می‌کنند. Orchestrator مالک جزئیات داخلی آن‌ها نیست.

### 4.2 لایه‌ها و مسئولیت‌ها

**API & Identity Boundary**
- دریافت درخواست از UI و ساخت Trusted Request Context.
- هویت کاربر و عضویت شرکت از منبع معتبر ERP/Identity Provider استخراج می‌شود.
- company_id، user_id، نقش‌ها و Scope مجاز از ورودی قابل اعتماد سمت سرور می‌آیند، نه از متن کاربر یا LLM.
- درخواست بدون هویت معتبر یا خارج از Scope رد می‌شود.

**Scope Guard & Authorization**
- کنترل Domain و Capability فعال قبل از هرگونه LLM، Retrieval یا Execution.
- کنترل مجوز سطح قابلیت، ابزار، Metric، Dimension، داده و عملیات.
- اعمال محدودیت‌های رکوردی، فیلدی و سلسله‌مراتبی در صورت پشتیبانی منبع داده.
- کنترل دسترسی باید در نقطه اجرای Provider نیز تا حد ممکن تکرار/اعمال شود؛ فیلتر UI جایگزین مجوز نیست.

**Orchestrator**
- هماهنگی مسیرهای ERP Operation، Knowledge/RAG، Conversation Retrieval، User Memory و Analytics.
- مدیریت Clarification، Approval، Timeout، خطا و نتیجه جزئی.
- تصمیم‌گیری درباره ترتیب فراخوانی ماژول‌ها؛ بدون پیاده‌سازی منطق داخلی آن‌ها.
- یک Runtime مرکزی در MVP؛ مسیر Analytics به معنی ساخت Agent مستقل نیست.

**ERP Operation Path**
- Tool Registry، Candidate Toolها، Plan Validation، Execution Policy و Executor.
- ERP Provider از MCP فعلی یا Adapter آینده استفاده می‌کند.
- عملیات تغییردهنده داده تابع Permission، Risk Policy، Approval و Idempotency است.
- منبع حقیقت داده‌های عملیاتی ERP خود ERP باقی می‌ماند.

**Knowledge/RAG Path**
- Ingestion و Retrieval مستقل.
- ACL و فیلترهای Company/Workspace پیش از ورود محتوا به Context.
- نگهداری Document/Chunk، نسخه، منبع، صفحه، امتیاز و Provenance.
- اسناد و محتوای بازیابی‌شده داده غیرقابل‌اعتمادند و نباید Policy یا دستور سیستمی تلقی شوند.

**Conversation & Memory Services**
- Conversation State، Task State، Clarification و Approval در SQL Server.
- History، User Memory و Company Knowledge در Elasticsearch با قرارداد و Index مستقل.
- تاریخچه append-only؛ Memory دارای چرخه عمر، منبع، اطمینان و امکان اصلاح/حذف.
- هر جست‌وجو با هویت و Scope معتبر محدود می‌شود.

### 4.3 Semantic Engine

Semantic Engine یک ماژول مستقل از LLM، Orchestrator و Data Warehouse است. این ماژول زبان کسب‌وکار را به تعاریف استاندارد قابل اعتبارسنجی تبدیل می‌کند؛ خودش مسئول ذخیره‌سازی DW، ETL یا اجرای Query نیست.

اجزای مفهومی:

| جزء | مسئولیت |
|---|---|
| Metric Registry | تعریف شاخص، شناسه پایدار، توضیح، فرمول/ارجاع محاسباتی، نوع تجمیع و محدودیت‌ها |
| Dimension Registry | ابعاد مجاز مانند محصول، فروشنده، بازاریاب، مشتری، منطقه و زمان |
| Business Terminology | مترادف‌ها، اصطلاحات فارسی، نام‌های رایج و نگاشت به شناسه‌های معنایی |
| Business Rules | قواعد محاسبه، شمول/عدم شمول، وضعیت اسناد و تعاریف مورد توافق کسب‌وکار |
| Calendar & Units | تقویم شمسی/میلادی، منطقه زمانی، واحد پول، وزن، حجم و تبدیل‌های مجاز |
| Relationship Model | روابط مجاز Metric و Dimension و محدودیت‌های Join/Drill-down در سطح معنایی |
| Semantic Validator | رد Metric/Dimension ناشناخته، ترکیب ناسازگار، فیلتر نامعتبر یا درخواست خارج از مجوز |
| Versioning | نسخه‌بندی تعاریف و ثبت نسخه Semantic Model استفاده‌شده در هر پاسخ |

اصول:
- تعریف شاخص و معنای آن نباید صرفاً در Prompt یا کد اختصاصی یک مدل قرار گیرد.
- Metricها باید شناسه پایدار، مالک کسب‌وکاری، توضیح، واحد، قواعد و نسخه داشته باشند.
- فرمول نهایی هر KPI باید با مالک محصول/کسب‌وکار و تیم DW توافق شود؛ تیم AI نباید فرمول را حدس بزند.
- Semantic Engine می‌تواند در نسخه نخست Registry پیکربندی‌شده داشته باشد؛ نیاز به ساخت یک زبان Query عمومی یا رابط گرافیکی پیچیده نیست.
- Semantic Engine به قرارداد خروجی DW وابسته نیست؛ Adapter مسئول نگاشت Semantic Query به قرارداد Provider است.

### 4.4 Analytical Request Pipeline

1. دریافت سؤال و Trusted Request Context.
2. Scope Guard و کنترل مجوز.
3. تشخیص نیاز تحلیلی و استخراج بازه زمانی، فیلتر، رتبه‌بندی و سطح جزئیات؛ در صورت ابهام Clarification.
4. Resolve اصطلاحات به Metric و Dimensionهای Registry.
5. Semantic Validation و تولید Analytics Query Plan ساختاریافته.
6. کنترل مجوز Metric/Dimension/Scope، محدودیت ردیف، هزینه، Timeout و نوع عملیات.
7. ارسال درخواست از طریق Analytics Provider.
8. دریافت پاسخ استاندارد و اعتبارسنجی Schema/Status/Provenance.
9. نرمال‌سازی نتیجه، محاسبه‌های نمایشی مجاز و ساخت پاسخ/جدول/نمودار.
10. ثبت Trace، نسخه Semantic Model، منبع داده، زمان اجرا و فیلترهای اعمال‌شده.

اگر نام شاخص، فروشنده، بازه یا فیلتر موردنیاز resolve نشود، سیستم نباید با حذف بی‌صدای فیلتر یا جایگزینی دامنه گسترده‌تر ادامه دهد؛ باید Clarification بدهد یا درخواست را رد کند.

### 4.5 Analytics Provider و مرز Data Warehouse

Analytics Provider یک Port در Core و یک یا چند Adapter در Infrastructure است. Adapter می‌تواند به یکی از روش‌های زیر متصل شود:
- REST/HTTP API ارائه‌شده توسط تیم DW؛
- MCP Server که ابزارهای تحلیلی را عرضه می‌کند؛
- Query Builder یا سرویس اجرای Query با قرارداد کنترل‌شده.

انتخاب پروتکل و فناوری با توافق تیم AI و مالک DW انجام می‌شود. هیچ‌کدام نباید به Orchestrator یا Semantic Engine نشت کند.

**مسئولیت اصلی مشاور طبق سند محصول (خارج از Scope تیم توسعه AI):**
- طراحی معماری و مدل داده DW، Fact/Dimension و Data Mart.
- طراحی و پیاده‌سازی ETL/ELT، استخراج، پاک‌سازی، تبدیل، بارگذاری و زمان‌بندی.
- راهبری کیفیت، سازگاری، تازگی و نگهداری داده‌های تحلیلی.
- طراحی/هماهنگی زیرساخت و کارایی داخلی DW و تحویل مستندات آن.
- هماهنگی ارائه API/سرویس/Query Builder؛ در صورت استفاده از تیم DW جداگانه، مسئولیت تحویل و پذیرش آن با مشاور باقی می‌ماند.

**مسئولیت تیم AI:**
- تعریف نیازهای معنایی و تحلیلی همراه Product Owner و DW.
- طراحی Analytics Provider Contract و Adapter سمت AI.
- تبدیل درخواست زبان طبیعی به Query Plan معنایی.
- کنترل مجوز، محدوده، هزینه و سیاست اجرای درخواست.
- فراخوانی Provider، مدیریت خطا و Timeout و نرمال‌سازی خروجی.
- ساخت پاسخ، جدول/نمودار و توضیح منبع و زمان داده.
- ارزیابی کیفیت فهم سؤال، انتخاب شاخص، صحت فیلتر و پاسخ نهایی.

**مسئولیت مشترک:**
- توافق بر Metricها، Dimensionها، فیلترها، تقویم، واحدها و قواعد کسب‌وکار.
- قرارداد هویت و انتقال مجوزهای کاربر.
- قرارداد API/Query، نسخه‌بندی، خطاها، Pagination، Drill-down و Data Freshness.
- آزمون پذیرش End-to-End و حل مغایرت اعداد با ERP/گزارش مرجع.

### 4.6 Analytics Integration Contract

قرارداد دقیق با مالک DW باید حداقل موارد زیر را پوشش دهد:

| بخش | فیلدها/رفتار موردنیاز |
|---|---|
| Identity & Scope | شناسه کاربر/شرکت یا Token معتبر، Scope مجاز، Correlation ID |
| Metric | شناسه Metric و نسخه معنایی |
| Dimensions | فهرست ابعاد و ترتیب/سطح گروه‌بندی |
| Filters | فیلترهای نوع‌دار و عملگرهای مجاز؛ بدون SQL آزاد از LLM |
| Time | بازه، نوع تقویم، منطقه زمانی و تعریف مرز ابتدا/انتها |
| Aggregation | نوع تجمیع فقط در محدوده مجاز Metric |
| Sorting & Ranking | مرتب‌سازی، Top/Bottom و Tie handling |
| Pagination | Limit/Offset یا Cursor با سقف اجباری |
| Drill-down | ابعاد و مسیرهای مجاز برای جزئیات بیشتر |
| Result Schema | ستون‌ها، نوع داده، واحد، Nullability، مجموع/تعداد و metadata |
| Provenance | منبع/نسخه داده، زمان تازگی، زمان اجرا، فیلترهای نهایی و شناسه Query |
| Operational Controls | Timeout، سقف ردیف، سقف هزینه/پیچیدگی، Rate Limit و Cancellation |
| Errors | کد خطای پایدار، پیام قابل نمایش و قابلیت Retry |
| Versioning | نسخه API و سازگاری رو به عقب |

نمونه مفهومی Query Plan (نام‌ها صرفاً نمونه‌اند و تا زمان توافق، قرارداد اجرایی محسوب نمی‌شوند):

```json
{
  "metric": "net_sales",
  "dimensions": ["salesperson"],
  "filters": [
    {
      "field": "document_date",
      "operator": "between",
      "value": {
        "from": "1405-06-01",
        "to": "1405-06-31",
        "calendar": "jalali"
      }
    }
  ],
  "sort": [{ "field": "net_sales", "direction": "desc" }],
  "limit": 5
}
```

**ممنوعیت مهم:** مدل زبانی نباید SQL آزاد تولیدشده را مستقیماً اجرا کند. اگر Query Builder مورد استفاده قرار گرفت، فقط باید ورودی ساختاریافته و محدودشده را بپذیرد و اعتبارسنجی نهایی در Provider/DW نیز انجام شود.

### 4.7 Reporting & Provenance

پاسخ تحلیلی می‌تواند متن، جدول، رتبه‌بندی، مقایسه، روند یا نمودار پایه باشد. هر پاسخ عددی باید در حد امکان اطلاعات زیر را حفظ کند:
- Metric و نسخه تعریف آن؛
- بازه زمانی، تقویم، فیلترها و Dimensionها؛
- منبع/Provider و شناسه درخواست؛
- زمان اجرا و زمان تازگی داده؛
- واحد و قواعد گرد کردن/نمایش.

اگر Provider نتواند Provenance یا Data Freshness را ارائه کند، این محدودیت باید صریحاً در قرارداد و پاسخ منعکس شود؛ سیستم نباید تازگی یا قطعیت داده را جعل کند.

### 4.8 Model Provider و مدیریت مدل

- Core از طریق Model Provider به مدل‌ها دسترسی دارد.
- مدل، نسخه، تنظیمات، Prompt و خروجی ساختاریافته در Trace ثبت می‌شوند.
- MVP با یک مدل اصلی و امکان تعویض کنترل‌شده آغاز می‌شود؛ Multi-model routing پیچیده و Fine-tuning جزو پیش‌نیاز MVP نیست.
- تغییر مدل باید از Evaluation عبور کند و نباید مجوزها یا Business Rules را به مدل واگذار کند.

### 4.9 Security, Audit & Governance

حداقل الزامات:
- هویت و مجوز معتبر سمت سرور؛ تفکیک User، Company/Workspace و Domain.
- مجوزهای رکوردی، فیلدی، سلسله‌مراتبی و Metric/Dimension در صورت نیاز کسب‌وکار.
- فیلتر ACL قبل از Retrieval و کنترل دوباره در Provider.
- Prompt Injection defense؛ محتوای اسناد، History و خروجی ابزار دستور قابل اعتماد نیست.
- Audit برای دسترسی ردشده، اجرای عملیات، Queryهای تحلیلی و تغییر تنظیمات.
- محدودیت Query، Timeout، Rate Limit و جلوگیری از استخراج انبوه داده.
- مدیریت Secretها خارج از کد و ثبت امن رخدادها بدون افشای داده حساس.
- سیاست Retention، حذف، Backup و Restore برای هر نوع داده.
- Data Provenance و نسخه‌بندی Semantic Model، Prompt، Tool Schema و API.

## 5. محدوده MVP و موارد خارج از آن

### 5.1 داخل MVP

- یک Domain فعال: Distribution.
- Capabilityهای منتخب Sales و Purchase؛ قابلیت‌های دیگر فقط پس از اولویت‌بندی.
- Orchestrator مرکزی و جریان‌های ERP Operation، RAG/Knowledge، History/Memory و Analytics.
- SQL Server State و Elasticsearch برای History/Memory/Knowledge طبق تصمیم قبلی.
- RAG اسناد آموزشی/راهنما و دانش سازمانی با ACL و Provenance، به‌همراه تیکت‌های تأییدشده در صورت دسترسی به منبع آن‌ها.
- User Memory با جداسازی قطعی کاربران و چرخه عمر مستقل.
- ابزارهای منتخب ERP با Validation، Permission و Approval متناسب.
- Semantic Engine پایه با مجموعه محدود و توافق‌شده Metric/Dimension.
- Analytics Provider متصل به API/MCP/Query Builder مورد توافق DW.
- تحلیل‌های پایه: رتبه‌بندی، مقایسه، تجمیع و روند ساده.
- پاسخ متنی و جدول؛ نمودارهای پایه در صورت پشتیبانی UI.
- API و UI قابل استفاده، تنظیمات پایه و Observability.
- امنیت چندشرکتی از ابتدا در سطح قرارداد و تست؛ فعال‌سازی Production فقط پس از پیاده‌سازی Auth/ACL واقعی.

### 5.2 خارج از MVP یا مؤخر

- طراحی و پیاده‌سازی Data Warehouse و ETL/ELT توسط تیم توسعه AI انجام نمی‌شود؛ مسئولیت اصلی این بخش طبق سند محصول با مشاور است.
- ساخت Query Builder عمومی توسط تیم AI؛ مگر قرارداد جداگانه‌ای تصویب شود.
- SQL آزاد تولیدشده توسط LLM.
- Ticketing کامل و گردش‌کارهای آن.
- Multi-Agent توزیع‌شده و Agentهای مستقل برای هر Capability.
- Multi-ERP عمومی و چند Domain هم‌زمان در یک نصب.
- Fine-tuning و Multi-model routing پیچیده.
- Anomaly Detection پیشرفته، پیش‌بینی و تحلیل علّی پیشرفته.
- Workflow Designer عمومی و پنل مدیریتی پیچیده.
- پردازش پیچیده انواع فایل/تصویر، مگر نیاز MVP و معیار پذیرش مشخص شود.

## 6. Revised Roadmap

Roadmap زیر نسخه پیشنهادی اصلاح‌شده است. ترتیب Stageها وابستگی منطقی را نشان می‌دهد؛ می‌توان بعضی کارها را موازی انجام داد، اما وابستگی‌ها و معیار خروج هر مرحله باید رعایت شوند.

| Stage | عنوان | خروجی اصلی | معیار خروج |
|---|---|---|---|
| 0 | Architecture & Requirements Alignment | این سند، تصمیم‌های معماری، محدوده MVP، قراردادهای سطح بالا، RACI و توافق با DW | تأیید CTO، مشاور، Product Owner و مالک DW در بخش‌های مربوط |
| 1 | End-to-End Evaluation Foundation | Dataset و معیار ارزیابی مسیرهای ERP، Analytics، RAG، Memory، Clarification، Security و پاسخ | Baseline قابل تکرار، گزارش کیفیت و مجموعه تست‌های پذیرش |
| 2 | Data & Memory Foundation | تکمیل SQL State Adapters، ES History/Memory contracts و persistence، ownership، concurrency و lifecycle | Contract/Integration tests و تست جداسازی داده؛ SQL Server واقعی در محیط توسعه |
| 3 | RAG & Company Knowledge | Ingestion، parsing، chunking، embedding، indexing، ACL، retrieval و provenance | تست کیفیت Retrieval، تست دسترسی و حذف/به‌روزرسانی سند |
| 4 | Tool & Integration Framework | Tool Registry، Execution Layer، Generic Connector contracts، ERP Adapter و Analytics Provider Adapter پایه | Contract tests، permission enforcement، timeout/retry/idempotency و تست Provider |
| 5 | Semantic Engine & Analytics | Metric/Dimension Registry، اصطلاحات، قواعد، تقویم/واحد، Semantic Validation، Query Plan و اتصال تحلیلی End-to-End | توافق Metricها با Product/DW و صحت نتایج در سناریوهای مرجع |
| 6 | Orchestration & Workflow Completion | هماهنگی مسیرهای ERP، RAG، Memory و Analytics؛ Clarification، Approval و خطاهای ترکیبی | سناریوهای چندمرحله‌ای و ترکیبی با Trace کامل؛ بدون الزام Multi-Agent |
| 7 | API, Chatbot & Administration | API پایدار، UI محصولی، نمایش جدول/نمودار، پنل پایه و پیکربندی | تست پذیرش کاربران و قرارداد API نسخه‌بندی‌شده |
| 8 | Production Readiness | استقرار On-Prem، سخت‌سازی امنیت، Backup/Restore، مانیتورینگ، ظرفیت و عملیات | آزمون بار، بازیابی، امنیت، مستندات Runbook و تأیید Go-live |

### 6.1 مواردی که عمداً در Roadmap تغییر نکرده‌اند

- Stage 2 همچنان زیرساخت داده و State/Memory است؛ انتخاب SQL Server و Elasticsearch تغییر نمی‌کند.
- Stage 3 همچنان RAG است.
- Stage 4 ابزارها و Integrationها را پوشش می‌دهد، اما Analytics Provider به‌عنوان Adapter اضافه می‌شود.
- Stage 5 جدید و مستقل برای Semantic Engine و Analytics اضافه می‌شود.
- Stage 6 Orchestration را کامل می‌کند؛ گردش‌کار کامل Ticketing خارج از MVP است، اما تیکت‌های تأییدشده در Stage 3 منبع RAG هستند.
- Stage 1 از ارزیابی صرفاً Routing به End-to-End Evaluation ارتقا می‌یابد.
- Router/Planner در حال حاضر موضوع پروژه بهینه‌سازی مستقل نیست؛ اصلاح آن فقط از نتایج Stage 1 و ارزیابی کل سیستم ناشی می‌شود.

## 7. تفکیک مسئولیت‌ها بر مبنای سند مدیر محصول

سند محصول در صفحات ۱۵ و ۱۶ چهار نقش اصلی دارد: **مشاور، CTO، تیم توسعه و مدیر محصول**. جدول زیر مسئولیت‌های درج‌شده در همان سند را به شکل قابل‌خواندن بازنویسی می‌کند؛ این جدول عمداً RACI قراردادی جدید اختراع نمی‌کند.

| فعالیت / خروجی | مدیر محصول | CTO | مشاور | تیم توسعه |
|---|---|---|---|---|
| تعیین اهداف محصول | مسئول اصلی | — | — | — |
| نیازمندی‌های کسب‌وکار | مسئول اصلی | مشارکت | مشارکت | — |
| طراحی معماری کلان محصول | مشارکت | مشارکت | مسئول اصلی طراحی | — |
| انتخاب تکنولوژی | مشارکت | مشارکت | پیشنهاد/مسئول بررسی | مشارکت |
| تعیین سخت‌افزار و Benchmark | — | — | مسئول اصلی طراحی و Benchmark | — |
| طراحی Data Warehouse | مشارکت | مشارکت | مسئول اصلی | — |
| پیاده‌سازی Data Warehouse | مشارکت | مشارکت و کنترل خروجی | مسئول اصلی | — |
| طراحی و توسعه ETL/ELT | مشارکت | مشارکت | مسئول اصلی | — |
| طراحی Semantic Engine | — | مشارکت و کنترل قواعد | مسئول اصلی طراحی | مشارکت |
| تعریف KPIها | مسئول اصلی | مشارکت | مشارکت در صورت نیاز | پیاده‌سازی فنی طبق تعریف مصوب |
| انتخاب و استقرار LLM | ارزیابی | مشارکت | مسئول اصلی | مشارکت |
| طراحی و توسعه RAG | ارزیابی | مشارکت | مسئول اصلی | مشارکت/پیاده‌سازی |
| طراحی Orchestration | ارزیابی | مشارکت | مسئول اصلی | — |
| توسعه Query Executor | تأیید سناریو | مشارکت | مسئول اصلی | همکاری در API/اتصال |
| توسعه AI Tools | تأیید سناریو | مشارکت | مسئول اصلی | همکاری در API/اتصال |
| توسعه APIهای پرسیس | تعیین نیازمندی | مسئول اصلی | نظارت | مشارکت |
| طراحی فنی Chatbot | تأیید تجربه کاربری | مشارکت | مسئول اصلی | مشارکت در اجرا طبق طراحی |
| توسعه رابط کاربری | تأیید تجربه کاربری | راهبری فنی | مشارکت | مسئول اصلی |
| طراحی و توسعه پنل مدیریت | ارزیابی | راهبری فنی | طراحی/راهبری فنی | مشارکت و توسعه |
| امنیت | تعیین سیاست | طراحی و پیاده‌سازی فنی | مشارکت | پیاده‌سازی موارد مرتبط |
| تست تخصصی AI | تأیید سناریو و نتایج | نظارت | مسئول اصلی | همکاری QA |
| استقرار اولیه | ارزیابی/پذیرش | مشارکت | مسئول اصلی | همکاری در اجرا |
| انتقال دانش | دریافت‌کننده | راهبری/نظارت | مسئول اصلی | دریافت و توانمندسازی |

**مرز مهم DW:** طبق سند محصول، مسئول اصلی طراحی و پیاده‌سازی DW و ETL/ELT مشاور است و تیم توسعه در این ردیف‌ها مجری نیست. اگر مشاور اجرای فیزیکی را به یک تیم DW جداگانه واگذار کند، آن تیم مجری تفویض‌شده خواهد بود و نباید مالکیت/پاسخ‌گویی تحویل از مشاور حذف شود.

**مرز مهم تیم AI:** تیم توسعه مسئول ساخت Core، قراردادها و Adapterهای سمت AI، Semantic/Analytics pipeline سمت AI، Orchestration، RAG/History/Memory، ابزارها، API/UI و تست‌های فنی در محدوده معماری مصوب است. قرارداد اتصال DW و KPIها باید مشترک و قابل پذیرش باشد.

### 7.1 قواعد همکاری، مالکیت و انتقال دانش

1. مدیر محصول مالک اهداف، اولویت‌ها، نیازمندی کسب‌وکار، تعریف KPI و پذیرش محصول است.
2. CTO مالک راهبری فنی، کنترل معماری، امنیت فنی و تصمیم‌های فنی محصول است.
3. مشاور در حوزه‌هایی که سند محصول «مسئول اصلی» معرفی کرده، باید خروجی قابل تحویل، مستند و قابل نگهداری ارائه کند.
4. هیچ ماژول حیاتی نباید به دانش انحصاری مشاور وابسته بماند؛ تیم توسعه باید در طراحی/بازبینی و انتقال دانش مشارکت کند تا نگهداری مستقل ممکن باشد.
5. تحویل مشاور باید شامل مستندات طراحی، فرضیات، Trade-offها، محدودیت‌ها، تست/Benchmark و جلسه انتقال دانش باشد.
6. تعریف Metric و Business Rule با مدیر محصول/مالک کسب‌وکار انجام می‌شود؛ تیم فنی نباید معنای شاخص را حدس بزند.
7. تغییر Scope، فناوری یا قرارداد بین تیم‌ها باید با ADR یا Change Request ثبت شود.

### 7.2 مالکیت دارایی‌های محصول و استقلال

مطابق جمع‌بندی سند محصول:

- سورس‌کد، معماری، Semantic Model، قواعد محاسباتی، Scriptها، Promptها، Toolها، تنظیمات، Datasetهای Evaluation و مستندات اختصاصی پروژه باید در اختیار شرکت باشد.
- مجوز، منشأ و شرایط استفاده از اجزای ثالث (کتابخانه، مدل، سرویس و داده) باید مشخص و قابل ممیزی باشد.
- تحویل مشاور باید به‌گونه‌ای باشد که تیم فنی پرسیس بدون حضور مستمر مشاور بتواند Metric، Tool، منبع اطلاعاتی و Domain/Assistant جدید اضافه و نگهداری کند.
- محصول نباید به ERP پرسیس قفل شود؛ پرسیس اولین Provider است. Provider Ports باید امکان اتصال به سامانه‌های دیگر را بدهند.
- معیار پذیرش معماری باید شامل یک اتصال آزمایشی به منبع اطلاعاتی با ساختار متفاوت از پرسیس باشد؛ این تست، تعهد توسعه کامل Multi-ERP در MVP نیست.
- دارایی‌های اختصاصی و متمایزکننده محصول شامل Data Warehouse، Semantic Engine، AI Orchestration، Business Tools Framework و Evaluation Dataset هستند؛ مالکیت سازمانی و انتقال دانش آن‌ها باید در قرارداد همکاری تضمین شود.

## 8. معیارهای پذیرش سرتاسری

حداقل سناریوهای پذیرش:

- درخواست عملیاتی ERP فقط با Tool مجاز و پارامترهای معتبر اجرا شود.
- درخواست ناقص به Clarification منجر شود و سیستم مقدار یا فیلتر را حدس نزند.
- عملیات حساس بدون Approval لازم اجرا نشود.
- پرسش خارج از Domain/Capability پیش از LLM، Retrieval و Tool رد شود.
- درخواست تحلیلی به Metric/Dimension معتبر resolve شود؛ ترکیب ناسازگار رد یا شفاف‌سازی شود.
- Analytics Provider فقط درخواست ساختاریافته و مجاز دریافت کند؛ SQL آزاد مدل اجرا نشود.
- محدودیت شرکت/کاربر/نقش در تمام مسیرها رعایت شود؛ تست نشت بین کاربران و شرکت‌ها صفر رخداد داشته باشد.
- نتایج تحلیلی با سناریوهای مرجع مورد توافق Product/DW تطبیق داده شوند.
- هر پاسخ تحلیلی، منبع، بازه، فیلتر و زمان تازگی موجود را نمایش دهد یا محدودیت نبود آن را اعلام کند.
- شکست Provider، Timeout یا پاسخ ناقص به نتیجه جعلی تبدیل نشود.
- Trace یک درخواست از API تا Orchestrator، Model، Retrieval، Provider و Response قابل پیگیری باشد.
- تغییر مدل یا Adapter بدون تغییر منطق کسب‌وکار و با اجرای Contract/Evaluation Tests قابل انجام باشد.

## 9. تصمیم‌های باز و وابستگی‌های بین‌تیمی

این موارد نباید با فرض یا تصمیم یک‌طرفه بسته شوند:

| موضوع باز | تصمیم/ورودی لازم | مالک هماهنگی |
|---|---|---|
| Analytics transport | انتخاب API، MCP یا Query Builder و نسخه قرارداد | CTO + DW |
| Metricهای MVP | فهرست شاخص‌ها، فرمول، واحد، مالک و اولویت | PO + DW |
| Dimensionها و Drill-down | ابعاد مجاز و روابط معتبر | PO + DW |
| Data freshness | SLA تازگی و نحوه اعلام آن | DW |
| Authorization mapping | قرارداد توکن و انتقال Principal/Scope؛ نگاشت مجوزهای پرسیس/Neo4j به کنترل‌های AI و سرویس DW | ERP/Identity + DW + CTO |
| Result schema | نوع داده، واحد، Pagination، Null و خطا | DW + DEV |
| Query limits | سقف ردیف، Timeout، Rate Limit و هزینه | CTO + DW |
| Hosting/HA | ظرفیت، سخت‌افزار، Backup و بازیابی On-Prem | CTO + DEV + زیرساخت |
| Retention | مدت نگهداری History، Memory، اسناد و Audit | PO + CTO |
| Production model | انتخاب مدل بر اساس Evaluation و محدودیت سخت‌افزار | CTO + DEV + CONS |

## 10. تغییرات لازم نسبت به اسناد معماری قبلی

پس از تأیید این سند، اسناد موجود باید به‌صورت کنترل‌شده هم‌راستا شوند:

1. `README.md`: معرفی این سند به‌عنوان مرجع بازنگری معماری و مشخص‌کردن وضعیت تأیید.
2. `architecture.md`: افزودن Semantic Engine، Analytical Request Pipeline، Analytics Provider و جداسازی مسیر Analytics از ERP.
3. `contracts.md` و `module-contracts.md`: افزودن قراردادهای Semantic Query، Analytics Provider Request/Result، Provenance و Authorization.
4. `flows.md`: افزودن جریان تحلیل، Clarification تحلیلی، خطا و نتیجه جزئی.
5. `migration-map.md`: هم‌راستاسازی مراحل با Roadmap جدید.
6. `data-foundation.md`: فقط در صورت نیاز برای افزودن فیلدهای Provenance/Retention یا Audit؛ تصمیم Storage قبلی تغییر نمی‌کند.
7. مستندات Evaluation: افزودن Dataset و سناریوهای Analytics، Security و End-to-End.

این بازنگری به معنی بازنویسی فوری همه اسناد یا کد نیست. ابتدا این سند و قراردادهای بین‌تیمی تأیید می‌شوند؛ سپس تغییرات مستندات جزئی و بعد توسعه مرحله‌ای انجام خواهد شد.

## 11. تأیید و کنترل تغییر

موافقت CTO با اصول و تصمیم‌های صریحاً ثبت‌شده در بازبینی Stage 0 دریافت شده است؛ این موافقت به معنی تأیید موارد باز یا قراردادهای بین‌تیمیِ هنوز توافق‌نشده نیست. تأیید نهایی این سند و موضوعات وابسته باید به تفکیک نقش‌ها انجام شود:

- **CTO:** معماری، مرز مسئولیت تیم AI، امنیت و RACI فنی.
- **مشاور:** امکان‌پذیری فنی، ریسک‌ها، Trade-offها و کفایت معماری.
- **مدیر محصول:** محدوده MVP، KPIها، اولویت و معیار پذیرش.
- **مالک DW:** مرز مسئولیت DW، Analytics Integration Contract و وابستگی‌های تحلیلی.
- **مالک ERP/هویت:** قرارداد هویت و مجوزهای عملیاتی.

پس از تأیید، هر تغییر مهم در مرز ماژول‌ها، فناوری‌های اصلی، قراردادهای Provider، امنیت یا Roadmap باید از طریق ADR/Change Request ثبت و ارزیابی شود.

---

**وضعیت فعلی سند: پیشنهادی برای بررسی و توافق؛ نه اعلام تکمیل قابلیت‌ها و نه تأیید پیاده‌سازی آن‌ها.**
