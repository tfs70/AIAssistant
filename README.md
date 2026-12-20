# Persis Enterprise AI Assistant

پلتفرم دستیار هوشمند سازمانی On-Prem برای ERP پرسیس؛ با معماری ماژولار، اجرای کنترل‌شده ابزارها، دانش سازمانی، حافظه مکالمه و تحلیل داده مبتنی بر Semantic Engine.

## مرجع محصول و معماری

- **سند نیازمندی مدیر محصول:** `Enterprise AI Platform — Product Feature List & Technical Scope of Work v1.0` (فایل مرجع ارائه‌شده در پروژه).
- [ماتریس انطباق ۲۱ حوزه محصول، MVP و RACI](docs/architecture/product-alignment-matrix.md)
- [بازنگری معماری، Scope، Roadmap و مسئولیت‌ها](docs/architecture/revised-architecture-and-scope.md)
- [راهنمای مستندات معماری](docs/architecture/README.md)
- [قراردادهای Data Foundation](docs/architecture/data-foundation.md)
- [قراردادهای Semantic Engine و Analytics Provider](docs/architecture/analytics-contracts.md)
- [نقشه مهاجرت و Roadmap اجرایی](docs/architecture/migration-map.md)

## مرزهای مهم Scope

- تیم توسعه AI مسئول Core، Orchestration، RAG، History/Memory، Tool/Provider adapters و Semantic/Analytics pipeline سمت AI است.
- مطابق RACI سند محصول، مسئولیت اصلی طراحی و پیاده‌سازی Data Warehouse و ETL/ELT با مشاور است؛ تیم توسعه AI این بخش را پیاده‌سازی نمی‌کند.
- تیکت‌های تأییدشده می‌توانند منبع RAG در MVP باشند؛ گردش‌کار کامل Ticketing در MVP نیست.
- استقرار Local/On-Prem و یکپارچگی واقعی مجوزهای پرسیس معیار تحویل MVP هستند؛ سخت‌سازی و آمادگی Production در Stage 8 تکمیل می‌شود.
- سورس‌کد، Semantic Model، Promptها، ابزارها، تنظیمات، Evaluation Dataset و مستندات اختصاصی باید در اختیار شرکت باشند؛ جزئیات مالکیت و مجوز اجزای ثالث باید ثبت شود.

## وضعیت جاری

- **SQL Server State Foundation:** چهار Repository و Integration Test واقعی SQL Server با موفقیت اجرا شده‌اند.
- **Composition Root:** ساخت Pool/Client و Repositoryهای مشترک در یک نقطه متمرکز شده و چرخه عمر بستن منابع مدیریت می‌شود؛ اتصال آن به lifespan میزبان API در زمان پیاده‌سازی API انجام می‌شود.
- **Elasticsearch Conversation History:** Adapter اولیه، mappingهای مستقل Conversation/Message و تست واحد/Integration opt-in اضافه شده‌اند؛ تست واقعی Elasticsearch هنوز باید در محیط توسعه اجرا شود. تضمین اتمیک تعارض یک `message_id` با دو Idempotency Key متفاوت در رقابت هم‌زمان هنوز نیازمند تصمیم درباره ledger تراکنشی است.
- **Elasticsearch User Memory:** مرحله بعد پس از تثبیت History.
- **Company Knowledge/RAG:** Stage مستقل بعدی؛ Index و Lifecycle آن با History و Memory مشترک نخواهد بود.

## راه‌اندازی محیط توسعه (Windows / PowerShell)

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

فایل نمونه را کپی کن و تنظیمات محیط توسعه را در فایل محلی `.env` قرار بده:

```powershell
Copy-Item .env.example .env
```

متغیرهای Runtime برنامه با متغیرهای مخصوص تست جدا هستند:

- `PERSIS_AI_SQLSERVER_DSN`
- `PERSIS_AI_ELASTICSEARCH_URL`
- `PERSIS_AI_ELASTICSEARCH_USERNAME` و `PERSIS_AI_ELASTICSEARCH_PASSWORD` یا API Key
- `PERSIS_AI_ELASTICSEARCH_VERIFY_CERTS`

برای ساخت منابع مشترک در کد برنامه:

```python
from application import create_application_resources

resources = await create_application_resources()
try:
    # Pass resources/repositories to application services.
    ...
finally:
    await resources.close()
```

در میزبان ASGI، همین ساخت و بستن منابع باید به startup/shutdown lifespan متصل شود. هر Repository در یک Process از همان Pool/Client مشترک استفاده می‌کند؛ Repositoryها نباید خودشان Connection Pool یا Elasticsearch Client بسازند. ساخت خودکار Indexها یا اجرای DDL در Composition Root انجام نمی‌شود؛ Migration و Index provisioning باید مرحله استقرار مستقل باقی بماند.

## تست‌ها

تست‌های سریع:

```powershell
python -m pytest -q
```

تست زنده SQL Server فقط با دیتابیس تست اختصاصی:

```powershell
python -m pytest -q test/integration/test_sql_server_idempotency_ledger.py
```

تست زنده Elasticsearch فقط با Indexهای موقت، Cluster توسعه و حساب اختصاصی تست:

```powershell
python -m pytest -q test/integration/test_elasticsearch_history_repository.py
```

تست Elasticsearch فقط از متغیرهای `PERSIS_AI_ELASTICSEARCH_TEST_*` استفاده می‌کند و به تنظیمات عمومی Elasticsearch برنامه fallback نمی‌کند. اگر URL تنظیم نشده باشد تست skip می‌شود؛ اگر URL وجود داشته باشد اما نام کاربری یا رمز عبور تنظیم نشده باشد، تست با خطای روشن متوقف می‌شود. اعتبارسنجی TLS برای اتصال HTTPS تست همیشه فعال است.

**تنظیم سمت Elasticsearch:** حساب تست باید اجازه ساخت، خواندن، نوشتن و حذف Indexها را فقط برای الگوی `persis-ai-test-*` داشته باشد؛ تست نباید روی Indexهای عملیاتی اجرا شود. تست برای هر اجرا نام Index تصادفی می‌سازد و پس از اجرا آن‌ها را حذف می‌کند.

**هشدار:** تست‌های Integration را به دیتابیس یا Cluster عملیاتی وصل نکن. فایل `.env` محلی است و نباید Commit شود؛ فقط `.env.example` بدون Secret در Git قرار می‌گیرد.
