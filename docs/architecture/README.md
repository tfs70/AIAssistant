# معماری ERP AI Assistant

نسخه: 0.3.0  
وضعیت: تصمیم‌های معماری مورد توافق ثبت شده‌اند؛ توافق‌های بین‌تیمی و تأییدهای بیرونی همچنان در انتظارند  
شاخه: `architecture/phase-0`

## مرجع بازنگری معماری

سند [بازنگری معماری، محدوده، نقشه راه و RACI](./revised-architecture-and-scope.md) مرجع معماری پیشنهادی است و [ماتریس انطباق با سند مدیر محصول](./product-alignment-matrix.md) نگاشت ۲۱ حوزه محصول، MVP و فازبندی را ثبت می‌کند. این سند شامل Gap Analysis، معماری اصلاح‌شده با Semantic Engine و Analytics Provider، محدوده مسئولیت تیم AI در برابر Data Warehouse، Roadmap و RACI است.

تا زمان تأیید این سند، تصمیم‌های قبلی معماری که با آن تعارض ندارند معتبر می‌مانند. سند بازنگری، Data Warehouse را خارج از Scope تیم AI قرار می‌دهد؛ اما Semantic Engine، Analytics Request Pipeline و Analytics Provider سمت AI را داخل Scope نگه می‌دارد.

## هدف

تبدیل دستیار فعلی ERP به یک پلتفرم دستیار سازمانی قابل توسعه با پشتیبانی از:
- ابزارهای ERP از طریق MCP
- دانش سازمانی از طریق RAG
- تاریخچه مکالمه، وضعیت مکالمه و حافظه کاربر
- Orchestration مبتنی بر Plan ساختاریافته و اجرای کنترل‌شده
- مسیر تحلیلی مستقل با Semantic Engine و Analytics Provider
- رابط کاربری فعلی Streamlit و API مستقل در مراحل بعد

## محدوده فعلی

- اجرا روی سیستم Local توسعه
- هویت آزمایشی فعلی برای محیط واقعی قابل اعتماد نیست؛ Authentication/Authorization واقعی پیش‌نیاز Production است.
- عدم تغییر در ERP MCP Server تا زمان تعریف قرارداد و بررسی ابزارهای واقعی
- Elasticsearch برای Conversation History، User Memory و Company Knowledge/RAG انتخاب شده است؛ جست‌وجوی متنی و برداری/ترکیبی
- SQL Server برای Conversation State، Task State، Clarification و Approval State استفاده می‌شود
- PostgreSQL به پروژه اضافه نمی‌شود؛ از SQL Server موجود استفاده می‌کنیم
- طراحی، پیاده‌سازی و نگهداری Data Warehouse و ETL/ELT خارج از Scope تیم AI است.
- اتصال به سرویس تحلیلی DW از طریق قرارداد و Analytics Provider در Scope تیم AI است.
- گردش‌کار کامل Ticketing خارج از MVP است؛ اما تیکت‌های تأییدشده باید در صورت ارائه منبع و مجوز، به‌عنوان منبع RAG در MVP قابل استفاده باشند.

## اسناد

- [بازنگری معماری، محدوده، Roadmap و RACI](./revised-architecture-and-scope.md)
- [ماتریس انطباق با سند مدیر محصول](./product-alignment-matrix.md)
- [قراردادهای Semantic Engine و Analytics Provider](./analytics-contracts.md)
- [ADR-002 — مرزبندی Semantic Engine و Analytics Provider](./decisions/ADR-002-semantic-analytics-boundary.md)
- [Phase 1 — Evaluation Baseline & Test Strategy](../evaluation/phase-1-baseline.md)
- [بازبینی و بستن مرحله صفر](./phase-0-review.md)
- [قراردادهای Data Foundation](./data-foundation.md)
- [Data Foundation & Application Compatibility Matrix](./data-foundation-application-compatibility.md)
- [قراردادهای بین ماژول‌ها](./module-contracts.md)
- [تصمیم‌های معماری (ADR)](./decisions/)
- [معماری و مسئولیت لایه‌ها](./architecture.md)
- [مدل‌ها و قراردادهای بین لایه‌ای](./contracts.md)
- [جریان‌های اصلی و ماشین وضعیت مکالمه](./flows.md)
- [نقشه مهاجرت از کد فعلی](./migration-map.md)

## تصمیم‌های تثبیت‌شده

- مدل زبانی ابزار را مستقیماً اجرا نمی‌کند.
- مدل فقط خروجی ساختاریافته شامل Plan یا درخواست Clarification تولید می‌کند.
- اعتبارسنجی Plan و اجرای ابزار در Python انجام می‌شود.
- تمام اجراها از Tool Registry و Execution Layer عبور می‌کنند.
- ERP Provider مستقل از پروتکل MCP است؛ MCP Adapter فعلی می‌تواند پیاده‌سازی آن باشد.
- RAG برای دانش و جست‌وجوی تاریخی است، نه جایگزین API/MCP برای داده عملیاتی و لحظه‌ای.
- Conversation State، Conversation History، User Memory و Organizational Knowledge داده‌های جداگانه‌اند.
- Shared AI Core مستقل از صنعت است.
- هر نصب/نسخه محصول دقیقاً یک Domain فعال دارد.
- هر Domain می‌تواند چند Business Capability داشته باشد؛ مانند خرید، فروش، بازاریابی و انبار در حوزه پخش.
- Capabilityها در نسخه اول ماژول/گروه ابزار/قواعد تخصصی‌اند، نه Agentهای مستقل.
- یک Orchestrator مرکزی، درخواست‌ها را در محدوده Domain فعال مدیریت می‌کند.
- Elasticsearch مخزن اصلی Conversation History، User Memory و Company Knowledge/RAG است؛ متن کامل سؤال و جواب‌ها فقط در Elasticsearch ذخیره می‌شود.
- SQL Server مخزن اصلی Stateهای عملیاتی/تراکنشی شامل Conversation State، Task State، Clarification و Approval است.
- PostgreSQL در معماری MVP استفاده نمی‌شود.
- History، Memory و Knowledge حتی با وجود موتور مشترک، قرارداد و Index مستقل دارند.
- مطابق سند محصول، مسئولیت اصلی طراحی/پیاده‌سازی DW و ETL/ELT با مشاور است؛ تیم توسعه AI فقط Semantic Engine، مسیر تحلیلی و Provider Adapter سمت خود را می‌سازد. اگر مجری DW جدا باشد، زیر مسئولیت تحویل مشاور تعریف می‌شود.
- بهینه‌سازی Router/Planner فعلاً Freeze است و فقط با شواهد Evaluation سرتاسری بازنگری می‌شود.

## اصل تغییرپذیری معماری

تصمیم‌های ثبت‌شده، انتخاب فعلی پروژه‌اند و نباید به وابستگی دائمی به یک فناوری یا Vendor تبدیل شوند. ماژول‌ها از طریق قراردادهای مستقل و Port/Adapter به هم متصل می‌شوند؛ جزئیات فناوری در Adapter و Configuration محصور می‌ماند. جایگزینی یک زیرسیستم باید با حفظ قرارداد و اجرای Contract Test ممکن باشد. هر تغییر قرارداد عمومی نیز نیازمند ADR/Change، نسخه‌بندی، تحلیل اثر، Migration و در صورت لزوم Rollback است. جزئیات الزام‌آور این اصل در [بخش ۱۳ بازبینی و بستن مرحله صفر](./phase-0-review.md#13-اصل-تغییرپذیری-و-مدیریت-تغییر-معماری) ثبت شده است.

## معیار تکمیل بازنگری معماری

- [ ] محدوده MVP و مرز Data Warehouse / AI تأیید شود.
- [ ] Semantic Engine و Analytics Provider به‌عنوان اجزای مستقل تأیید شوند.
- [ ] قرارداد Analytics با تیم DW تعیین و مالک هر بخش مشخص شود.
- [ ] Roadmap و معیار خروج Stageها تأیید شود.
- [ ] RACI توسط CTO، مشاور، Product Owner و تیم‌های وابسته تأیید شود.
- [ ] پس از تأیید، اسناد تفصیلی و قراردادهای فنی به‌صورت مرحله‌ای هم‌راستا شوند.

## اسناد تفصیلی قبلی

اسناد زیر جزئیات طراحی و قراردادهای موجود را نگه می‌دارند. در صورت تعارض با سند بازنگریِ تأییدشده، ابتدا باید ADR/Change Request ثبت و سپس سند جزئی مربوط اصلاح شود:
- `architecture.md`
- `contracts.md`
- `module-contracts.md`
- `data-foundation.md`
- `flows.md`
- `migration-map.md`
