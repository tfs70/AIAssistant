# معماری ERP AI Assistant

نسخه: 0.1.0  
وضعیت: بازبینی نهایی قراردادها انجام شده؛ در انتظار تأیید نهایی  
شاخه: `architecture/phase-0`

## هدف

تبدیل دستیار فعلی ERP به یک پلتفرم دستیار سازمانی قابل توسعه با پشتیبانی از:
- ابزارهای ERP از طریق MCP
- ابزارهای Ticketing از طریق MCP مستقل
- دانش سازمانی از طریق RAG
- تاریخچه مکالمه، وضعیت مکالمه و حافظه کاربر
- Orchestration مبتنی بر Plan ساختاریافته و اجرای کنترل‌شده
- رابط کاربری فعلی Streamlit و API مستقل در مراحل بعد

## محدوده فعلی

- اجرا روی سیستم Local توسعه
- بدون پیاده‌سازی Login یا فعال‌سازی Authentication/Authorization در این مرحله
- هویت آزمایشی از ورودی فعلی برنامه؛ این هویت برای محیط واقعی قابل اعتماد تلقی نمی‌شود
- عدم تغییر در ERP MCP Server و Ticketing تا زمان تعریف قرارداد و بررسی ابزارهای واقعی
- عدم تصمیم قطعی درباره Deployment
- Elasticsearch برای Conversation History، User Memory و Company Knowledge/RAG انتخاب شده است؛ جست‌وجوی متنی و برداری/ترکیبی
- SQL Server برای Conversation State، Task State، Clarification و Approval State استفاده می‌شود
- PostgreSQL به پروژه اضافه نمی‌شود؛ از SQL Server موجود استفاده می‌کنیم

## اسناد

- [Phase 1 — Evaluation Baseline & Test Strategy](../evaluation/phase-1-baseline.md)
- [بازبینی و بستن مرحله صفر](./phase-0-review.md)
- [قراردادهای Data Foundation](./data-foundation.md)
- [قراردادهای بین ماژول‌ها](./module-contracts.md)

1. [معماری و مسئولیت لایه‌ها](./architecture.md)
2. [مدل‌ها و قراردادهای بین لایه‌ای](./contracts.md)
3. [قراردادهای بین ماژول‌ها](./module-contracts.md)
4. [قراردادهای Data Foundation](./data-foundation.md)
5. [جریان‌های اصلی و ماشین وضعیت مکالمه](./flows.md)
6. [نقشه مهاجرت از کد فعلی](./migration-map.md)

## تصمیم‌های تثبیت‌شده

- مدل زبانی ابزار را مستقیماً اجرا نمی‌کند.
- مدل فقط خروجی ساختاریافته شامل Plan یا درخواست Clarification تولید می‌کند.
- اعتبارسنجی Plan و اجرای ابزار در Python انجام می‌شود.
- تمام اجراها از Tool Registry و Execution Layer عبور می‌کنند.
- ERP و Ticketing دو Provider مستقل هستند؛ هر دو می‌توانند MCP باشند.
- RAG برای دانش و جست‌وجوی تاریخی است، نه جایگزین API/MCP برای داده عملیاتی و لحظه‌ای.
- Conversation State، Conversation History، User Memory و Organizational Knowledge داده‌های جداگانه‌اند.
- پیاده‌سازی Data Foundation پس از تأیید نهایی قراردادها آغاز می‌شود؛ تغییرات اجرایی باید مطابق Roadmap و با تست مستقل انجام شوند.

## معیار تکمیل فاز صفر

- مسئولیت هر لایه و ماژول تأیید شود.
- مدل‌های اصلی و قراردادها تأیید شوند.
- جریان عادی، Clarification، اجرای چندابزاری و Confirmation تأیید شوند.
- مرز ERP، Ticketing، RAG و Memory مشخص باشد.
- نقشه مهاجرت فایل‌به‌فایل و تست‌های لازم تأیید شود.


## تصمیم‌های معماری تأییدشده

- Shared AI Core مستقل از صنعت است.
- هر نصب/نسخه محصول دقیقاً یک Domain فعال دارد.
- هر Domain می‌تواند چند Business Capability داشته باشد؛ مانند خرید، فروش، بازاریابی و انبار در حوزه پخش.
- Capabilityها در نسخه اول ماژول/گروه ابزار/قواعد تخصصی‌اند، نه Agentهای مستقل.
- یک Orchestrator مرکزی، درخواست‌ها را در محدوده Domain فعال مدیریت می‌کند.
- اضافه‌کردن صنعت جدید عمدتاً با Domain Package و Integrationهای آن انجام می‌شود، نه تغییر Core.
- Elasticsearch مخزن اصلی Conversation History، User Memory و Company Knowledge/RAG است؛ متن کامل سؤال و جواب‌ها فقط در Elasticsearch ذخیره می‌شود.
- SQL Server مخزن اصلی Stateهای عملیاتی/تراکنشی شامل Conversation State، Task State، Clarification و Approval است.
- PostgreSQL در معماری MVP استفاده نمی‌شود.
- History، Memory و Knowledge حتی با وجود موتور مشترک، قرارداد و Index مستقل دارند.
- این پلتفرم برای ارائه نسخه‌های تخصصی به شرکت‌های متعدد طراحی می‌شود؛ پیاده‌سازی اجرایی چندمستاجری و Auth در این فاز نیست.
