# ADR-002: مرزبندی Semantic Engine و Analytics Provider

- وضعیت: Proposed — نیازمند تأیید CTO و توافق با Product Owner و مالک DW
- تاریخ: 2026-12-13
- تصمیم‌گیر: CTO
- مرتبط: [Revised Architecture & Scope](../revised-architecture-and-scope.md)، [Analytics Contracts](../analytics-contracts.md)

## زمینه

محصول باید درخواست‌های تحلیلی کسب‌وکار را از زبان طبیعی دریافت کند. مطابق RACI سند محصول، مسئولیت اصلی طراحی و پیاده‌سازی Data Warehouse، مدل فیزیکی و ETL/ELT با مشاور است و این فعالیت در Scope تیم توسعه AI نیست؛ با این حال پلتفرم AI باید بتواند درخواست را به مفهوم کسب‌وکار معتبر تبدیل و از طریق سرویس تحلیلی بیرونی اجرا کند.

استفاده مستقیم از Prompt یا SQL تولیدشده توسط LLM برای تعریف KPI و اجرای Query، موجب وابستگی منطق کسب‌وکار به مدل، خطر خطای عددی و دور زدن کنترل دسترسی می‌شود. همچنین ادغام Analytics با ERP Tool Path، مرز منبع داده و قراردادها را مبهم می‌کند.

## تصمیم پیشنهادی

1. مسیر Analytics از مسیر ERP Operation جدا باشد و از Orchestrator مشترک استفاده کند.
2. Semantic Engine مستقل از LLM، Orchestrator و DW ایجاد شود.
3. Metric، Dimension، Business Terminology، Business Rule، Calendar/Unit و روابط مجاز در Semantic Catalog نسخه‌بندی‌شده تعریف شوند.
4. Analytics Provider به‌عنوان Port در Core تعریف و Adapter آن در Infrastructure پیاده‌سازی شود.
5. Provider می‌تواند به REST API، MCP یا Query Builder توافق‌شده متصل شود؛ انتخاب نهایی پروتکل باز است.
6. فقط Query Plan ساختاریافته و اعتبارسنجی‌شده قابل اجراست؛ SQL آزاد تولیدشده توسط LLM ممنوع است.
7. تیم AI مسئول Semantic Engine و اتصال سمت خود است؛ مشاور مسئول اصلی DW و ETL/ELT طبق RACI سند محصول است؛ تعریف KPI، مجوز و Integration Contract مشترک‌اند.
8. Analytics MVP فقط Read-only است و باید محدودیت Scope، Limit، Timeout، Rate و Provenance داشته باشد.

## پیامدها

### مثبت
- جداسازی منطق معنایی از مدل و فناوری DW.
- امکان تعویض Provider بدون تغییر Orchestrator.
- کنترل‌پذیری و قابلیت ارزیابی صحت KPI و فیلترها.
- روشن‌شدن Scope و مسئولیت تیم AI در برابر DW.

### هزینه‌ها/ریسک‌ها
- نیاز به مالکیت و نگهداری Semantic Catalog.
- نیاز به توافق بین تیم‌ها درباره KPI، Identity، Schema و Data Freshness.
- ایجاد Adapter و تست‌های Contract/Integration جدید.
- کیفیت خروجی وابسته به صحت و تازگی داده DW خواهد بود.

## گزینه‌های بررسی‌شده

- SQL آزاد تولیدشده توسط LLM و اجرای مستقیم: رد می‌شود.
- استفاده از ERP Tools برای تمام تحلیل‌ها: فقط وقتی ERP API/Tool رسمی همان قرارداد تحلیلی را پوشش دهد؛ معماری عمومی بر آن متکی نمی‌شود.
- قرار دادن KPIها فقط در Prompt: رد می‌شود.
- اتصال مستقیم Semantic Engine به جداول DW: رد می‌شود؛ Provider boundary حفظ می‌شود.

## موارد باز پیش از Accepted شدن

- انتخاب پروتکل و قرارداد نهایی Analytics Provider.
- فهرست KPI/Dimensionهای MVP و مالک کسب‌وکاری هرکدام.
- روش انتقال هویت و مجوز به سرویس DW.
- SLA، Data Freshness، Query limits و Result/Error schema.

این ADR تا زمان تکمیل موارد باز و تأیید ذی‌نفعان، پیشنهاد معماری است و مجوز پیاده‌سازی بدون قرارداد نیست.
