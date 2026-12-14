# ماتریس انطباق معماری و Roadmap با سند مدیر محصول

- مرجع: `Enterprise AI Platform — Product Feature List & Technical Scope of Work`
- نسخه مرجع محصول: 1.0
- تاریخ بازبینی: 2026-12-14
- شاخه: `architecture/phase-0`
- وضعیت: بازبینی معماری انجام شده؛ تأیید نهایی ذی‌نفعان باقی است.

این سند ۲۱ حوزه Product Feature Map (صفحه ۲)، شرح قابلیت‌ها (صفحات ۳ تا ۱۴)، محدوده MVP (صفحه ۱۵)، RACI (صفحات ۱۵ و ۱۶) و جمع‌بندی مالکیت محصول (صفحه ۱۷) را به معماری و Roadmap داخلی نگاشت می‌کند.

**قاعده خواندن وضعیت:** «در معماری» به معنی طراحی/قرارداد است، نه پیاده‌سازی کامل یا Production-ready. وضعیت کد و تست باید جداگانه با شواهد مخزن و گزارش اجرای واقعی تأیید شود.

## 1. نگاشت ۲۱ حوزه محصول

| # | حوزه Product Feature Map | نگاشت در معماری/Stage | وضعیت و شکاف باقی‌مانده |
|---:|---|---|---|
| 1 | Solution Architecture | Stage 0؛ Shared Core، Domain Package، Provider Ports، Model-Agnostic | اصول معماری تعریف شده؛ تأیید رسمی، آزمون Domain دوم و اتصال آزمایشی به منبع غیرپرسیس باقی است. |
| 2 | Infrastructure & Hardware | Stage 8؛ همکاری CTO/زیرساخت/مشاور | طراحی نرم‌افزار On-Prem مشخص است؛ Benchmark سخت‌افزار، ظرفیت GPU/CPU/RAM، شبکه، HA و Backup/Restore هنوز خروجی اجرایی جداگانه می‌خواهند. |
| 3 | Data Source Integration | Stage 4؛ Generic Connector و ERP Provider | ERP MCP فعلی حفظ می‌شود؛ قرارداد عمومی Connector و Adapterهای SQL/API/فایل و مدیریت اتصال‌ها تکمیل نشده‌اند. |
| 4 | Data Warehouse | مسئولیت اصلی مشاور طبق RACI سند محصول؛ خارج از Scope تیم توسعه AI | تیم AI نباید DW، Fact/Dimension فیزیکی یا Data Mart را پیاده کند؛ باید با سرویس DW قرارداد و اتصال داشته باشد. |
| 5 | Data Integration Pipelines (ETL/ELT) | مسئولیت اصلی مشاور طبق RACI سند محصول؛ خارج از Scope تیم توسعه AI | طراحی و اجرای ETL/ELT، بارگذاری، پاک‌سازی، زمان‌بندی و کیفیت داده در کار تیم توسعه AI نیست؛ تحویل سرویس و Freshness باید با تیم AI قرارداد شود. |
| 6 | Semantic Engine | Stage 5 | مرز مستقل از LLM و DW و اجزای Metric/Dimension/Terminology/Rules/Calendar/Units طراحی شده؛ Registry و Validation اجرایی هنوز باید ساخته و با مالک KPI تأیید شوند. |
| 7 | AI & LLM Management | Stage 1 و 7؛ Model Provider/Configuration | Local model و امکان تعویض مدل جزو هدف است؛ Benchmark فارسی/ERP، مدیریت Prompt/نسخه و رفتار Failover و پنل مدیریت هنوز کامل نیست. |
| 8 | Natural Language to Query | Stage 5؛ Analytical Request Pipeline | مسیر Query Plan معنایی و بدون SQL آزاد طراحی شده؛ Entity resolution، تاریخ/فیلترها، Clarification و ارزیابی End-to-End باقی است. |
| 9 | Query Executor | Stage 4 و 5؛ Analytics Provider و Policy Validation | اجرای Read-only و محدود از طریق Provider بیرونی تعریف شده؛ کنترل‌های Limit/Timeout/ACL/Cost و قرارداد نهایی DW باید پیاده و آزموده شوند. |
| 10 | Analytical Reporting | Stage 5 و 7 | MVP پایه: پاسخ متنی، جدول، رتبه‌بندی، مقایسه و روند ساده؛ Drill-down کامل، anomaly پیشرفته، export و گزارش زمان‌بندی‌شده مؤخرند. |
| 11 | RAG & Knowledge Base | Stage 3 | RAG اسناد آموزشی/سازمانی و **تیکت‌های تأییدشده** در MVP منبع دانشی هستند؛ Ticketing کامل (ایجاد/مدیریت/گردش‌کار) خارج از MVP است. ACL، ingestion، نسخه‌بندی، Hybrid Search و Citation باید تکمیل شوند. |
| 12 | Conversation Memory | Stage 2 | SQL State و قرارداد History/Memory تثبیت شده؛ SQL Server State Adapterها تست زنده شده‌اند؛ Elasticsearch History در حال پیاده‌سازی است و Memory پس از آن می‌آید. |
| 13 | AI Orchestration | Stage 6 | Orchestrator مرکزی، Scope Guard، Clarification، Approval و ترکیب مسیرها طراحی شده؛ تکمیل جریان‌های ترکیبی و تست E2E باقی است. |
| 14 | AI Tools & ERP Integration | Stage 4 | Tool Registry، Provider boundary و اجرای کنترل‌شده تعریف شده؛ Generic Connector و تست Permission/Idempotency/Timeout باید تکمیل شوند. |
| 15 | AI Assistant & Chatbot | Stage 7 | فارسی/RTL، API/UI، فایل، منابع پاسخ، جدول/نمودار و استفاده درون/بیرون ERP باید در معیار پذیرش محصول لحاظ شوند؛ UI فعلی صرفاً نمونه توسعه است. |
| 16 | Administration Panel | Stage 7 | پنل پایه برای مدل، اتصال‌ها، دانش، ابزارها، کاربران/دسترسی و سلامت سرویس در MVP لازم است؛ در حال حاضر محصولی پیاده‌سازی نشده است. |
| 17 | Security & Access Control | از Stage 0 در همه Stageها؛ Go-live در Stage 8 | هویت ERP، دسترسی شرکت/کاربر/نقش/رکورد/فیلد/سلسله‌مراتب، رمزنگاری، Audit، Prompt Injection و امنیت فایل باید از ابتدا طراحی و قبل از پذیرش عملیاتی اجرا شوند. |
| 18 | Monitoring & Observability | همه Stageها؛ تکمیل در Stage 8 | Trace/Logging و سلامت سرویس باید از ابتدا؛ OpenTelemetry/Grafana، متریک مدل و RAG، توکن/هزینه و منابع GPU/CPU/RAM در تکمیل Production. |
| 19 | Evaluation & Quality Assurance | Stage 1 و دروازه هر Stage | Dataset و Baseline موجود؛ ارزیابی E2E برای Analytics، RAG، Memory، Security، پاسخ و پذیرش عددی باید اضافه شود. |
| 20 | Deployment & Maintenance | آماده‌سازی از ابتدا؛ تحویل کامل در Stage 8 | محصول باید Local/On-Prem و قابل نصب باشد؛ Container/Kubernetes، نصب آفلاین، Migration، Backup/Restore و Runbook معیار تحویل‌اند. |
| 21 | Documentation & Knowledge Transfer | همه Stageها؛ تحویل نهایی Stage 8 | مستند معماری، قراردادها، اتصال‌ها، نصب، RAG، گردش‌کار، سورس/اسکریپت قابل بازتولید و انتقال دانش باید همراه توسعه تحویل شوند. |

## 2. تطبیق محدوده MVP صفحه ۱۵

| الزام سند محصول | تفسیر اجرایی پروژه |
|---|---|
| استقرار کامل Local | نصب و اجرای کامل On-Prem بخشی از تحویل MVP است؛ سخت‌سازی و ظرفیت‌سنجی نهایی در Stage 8 تکمیل می‌شود. |
| منبع داده پرسیس ERP | ERP منبع هویت و داده عملیاتی؛ اتصال از طریق Provider/MCP/API معتبر. |
| اجرای کنترل‌شده درخواست‌های خواندنی | مسیر Analytics فقط Read-only؛ Plan ساختاریافته، ACL، Limit و Timeout اجباری. |
| گزارش‌ها، میزکار و داشبوردهای پرسیس | DW منبع این گزارش‌هاست؛ تیم AI از طریق Analytics Provider مصرف‌کننده سرویس است، نه سازنده DW. |
| حداقل شاخص‌های Semantic Engine | فهرست و تعریف KPIها باید با مدیر محصول/مالک کسب‌وکار و مشاور/مالک داده توافق شود؛ تعداد در سند محصول هنوز خالی است. |
| LLM | اجرای Local و ارزیابی فارسی/ERP؛ انتخاب مدل با Evaluation و Benchmark. |
| RAG مستندات آموزشی و تیکت‌های تأییدشده | هر دو منبع در RAG MVP لحاظ می‌شوند، مشروط به دسترسی و مجوز؛ این الزام به معنی Ticketing workflow نیست. |
| Orchestration درخواست‌های تحلیلی، مستنداتی، ابزاری و ترکیبی | Orchestrator مرکزی باید این مسیرها و ترکیب آن‌ها را پوشش دهد. |
| ابزارهای کاربردی پرسیس | ابزارهای منتخب و مجاز، با Validation و Approval متناسب. |
| Chatbot فارسی، جدول، نمودار، فایل و منابع | فارسی/RTL، پیوست فایل در محدوده فرمت‌های توافق‌شده، جدول/نمودار و Citation/Deep Link مجاز. |
| Admin Panel | مدیریت پایه مدل، منابع، دانش، ابزار و دسترسی جزو MVP است؛ پنل پیچیده/Workflow Designer مؤخر است. |
| یکپارچگی کامل با دسترسی‌های پرسیس | صرفاً قرارداد کافی نیست؛ اتصال واقعی Identity/Authorization و تست عدم نشت باید پیش از پذیرش عملیاتی انجام شود. |
| نصب مجدد روی محیط تست و عملیاتی | اسکریپت/بسته نصب قابل تکرار و تست‌شده باید تحویل شود. |
| مستندات و انتقال دانش | بخشی از معیار تحویل MVP و Stage 8 است، نه فعالیت اختیاری انتهای پروژه. |

## 3. تطبیق فازبندی پیشنهادی محصول با Roadmap داخلی

فازبندی ۱۰‌گانه سند محصول حفظ هدف کسب‌وکاری را لازم می‌کند؛ Roadmap داخلی ۹ Stage، ترتیب اجرایی و وابستگی‌های فنی را مشخص می‌کند. این دو شماره‌گذاری جایگزین یکدیگر نیستند.

| فاز سند محصول | پوشش در Roadmap داخلی |
|---|---|
| 1. معماری، تکنولوژی و زیرساخت | Stage 0، بخشی از Stage 1 و Stage 8 |
| 2. اجرای Local Model، تست فارسی، RAG و نمونه Query | Stage 1، Stage 3 و نمونه مسیر Stage 5 |
| 3. طراحی/پیاده‌سازی DW فروش و ETL | مسئولیت اصلی مشاور طبق RACI؛ موازی با Stageهای وابسته، خارج از تیم توسعه AI |
| 4. Semantic Engine، Query و Reporting | Stage 4 و Stage 5، سپس نمایش در Stage 7 |
| 5. Knowledge Base، مستندات و حافظه مکالمات | Stage 2 و Stage 3 |
| 6. ابزارها و عملیات پرسیس | Stage 4 |
| 7. Chatbot، Admin و یکپارچگی ERP | Stage 7 با وابستگی به Stage 4 و امنیت |
| 8. تست، بهینه‌سازی، استقرار و انتقال دانش | دروازه‌های تست همه مراحل و تکمیل Stage 8 |
| 9. توسعه حوزه‌های خرید، مالی، انبار و سایر ماژول‌ها | توسعه Capabilityهای Domain پخش پس از MVP؛ خرید/فروش اولویت فعلی |
| 10. اتصال سایر ERPها و قابلیت‌های پیشرفته | توسعه آتی؛ معماری Provider-neutral از ابتدا آماده می‌شود. |

## 4. اصلاحات/تأییدهای لازم

1. **RACI مشاور و DW:** سند محصول مسئولیت اصلی طراحی و پیاده‌سازی DW و ETL/ELT را به مشاور می‌دهد. اگر تیم/پیمانکار DW جداگانه اجرا کند، باید به‌عنوان مجری زیر مسئولیت تحویل مشاور معرفی شود؛ نباید بی‌صدا نقش جدید «DW Owner» جایگزین مشاور شود.
2. **تیکت‌های تأییدشده:** منبع RAG در MVP هستند؛ Ticketing کامل نیست. این دو باید در تمام مستندات جدا بمانند.
3. **Local deployment و Security:** استقرار On-Prem و یکپارچگی کامل دسترسی‌های پرسیس، معیار تحویل MVP هستند. Stage 8 سخت‌سازی و تأیید نهایی را تکمیل می‌کند، نه اینکه اصل این الزامات را به بعد از MVP موکول کند.
4. **Metricهای MVP:** تعداد و فهرست KPIها در فایل محصول خالی است و باید توسط مدیر محصول/مالک کسب‌وکار تعیین شود؛ معماری نباید آن را حدس بزند.
5. **استقلال محصول و مالکیت دانش:** سورس‌کد، Semantic Model، قواعد، Promptها، ابزارها، Scriptها، تنظیمات، Evaluation Dataset و مستندات باید در اختیار شرکت باشد؛ مجوز اجزای ثالث مشخص شود و انتقال دانش، استقلال از مشاور را تضمین کند. یک اتصال آزمایشی به منبعی غیر از پرسیس با ساختار متفاوت، معیار پذیرش معماری باشد.
6. **قابلیت‌های مؤخر:** anomaly detection پیشرفته، زمان‌بندی گزارش، exportهای کامل، Multi-ERP کامل، Multi-Agent و Workflow Designer عمومی باید با اولویت و معیار پذیرش جداگانه تصویب شوند.

## 5. منابع مرجع

- سند محصول، صفحات ۱ تا ۲: اهداف و Product Feature Map.
- سند محصول، صفحات ۳ تا ۱۴: شرح فنی ۲۱ حوزه.
- سند محصول، صفحه ۱۵: محدوده MVP و مسئولیت‌های DW/ETL.
- سند محصول، صفحه ۱۶: RACI تکمیلی Semantic، LLM، RAG، Orchestration، Tools، Chatbot، Security، QA و Deployment.
- سند محصول، صفحه ۱۷: مالکیت دانش فنی، استقلال از مشاور و استقلال از ERP.
