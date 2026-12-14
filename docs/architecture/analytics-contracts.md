# قراردادهای Analytics و Semantic Engine

نسخه: 0.1.0  
وضعیت: قرارداد مفهومی پیشنهادی؛ نیازمند توافق CTO، Product Owner و مالک Data Warehouse  
مرجع معماری: [Revised Architecture & Scope](./revised-architecture-and-scope.md)

این سند قرارداد سمت پلتفرم AI را تعریف می‌کند. قرارداد نهایی روی سیم (Wire Contract)، پروتکل، Authentication و جزئیات Provider پس از توافق با مشاور/مالک سرویس DW تعیین می‌شود. هیچ‌یک از نمونه‌های این سند به معنی الزام به پیاده‌سازی DW توسط تیم AI نیست.

## 1. مرز مسئولیت

**تیم AI:** فهم درخواست طبیعی، Semantic Resolution، اعتبارسنجی، ساخت Query Plan، کنترل مجوز و محدودیت، Analytics Provider Adapter سمت AI، نرمال‌سازی نتیجه و پاسخ.

**مشاور (مسئول اصلی طبق RACI سند محصول):** طراحی و پیاده‌سازی Data Warehouse، مدل فیزیکی Fact/Dimension، Data Mart و ETL/ELT. در صورت واگذاری اجرای فیزیکی به تیم DW جداگانه، مسئولیت تحویل و هماهنگی با مشاور باقی می‌ماند.

**مشترک:** تعریف KPI و Business Rule، Dimensionهای قابل استفاده، قرارداد هویت/مجوز، API/Query schema، خطاها، SLA و تست پذیرش عددی.

## 2. قرارداد Semantic Registry

هر Metric حداقل باید این مشخصات را داشته باشد:

| فیلد | توضیح |
|---|---|
| id | شناسه پایدار و غیرقابل ابهام |
| display_name | نام قابل نمایش |
| description | تعریف کسب‌وکاری دقیق |
| aliases | نام‌ها و مترادف‌های فارسی/انگلیسی |
| owner | مالک تأییدکننده تعریف |
| unit | واحد خروجی |
| value_type | نوع داده |
| aggregation | تجمیع‌های مجاز |
| formula_reference | ارجاع به فرمول/تعریف مصوب؛ نه الزاماً SQL |
| allowed_dimensions | ابعاد مجاز |
| allowed_filters | فیلترهای مجاز |
| sensitivity | سطح حساسیت/محدودیت دسترسی |
| version/status | نسخه و وضعیت انتشار |

هر Dimension حداقل شامل شناسه پایدار، نام و مترادف‌ها، نوع داده، مقادیر/Entity resolution موردنیاز، Metricهای سازگار، قابلیت فیلتر/گروه‌بندی و Drill-down مجاز است.

Semantic Catalog باید نسخه‌دار باشد. Query Plan و Trace نسخه مورد استفاده را ثبت می‌کنند. تغییر فرمول یا معنای KPI نیازمند مالک، توضیح تغییر و تست Regression است.

## 3. Analytics Query Plan

Query Plan یک مدل معنایی مستقل از SQL و Provider است. نمونه مفهومی:

```json
{
  "schema_version": "1",
  "request_id": "request-identifier",
  "semantic_catalog_version": "catalog-version",
  "metric": {
    "id": "net_sales",
    "aggregation": "default"
  },
  "dimensions": [
    { "id": "salesperson" }
  ],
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
  "sort": [
    { "field": "net_sales", "direction": "desc" }
  ],
  "limit": 5,
  "pagination": null,
  "drilldown": null
}
```

این نمونه صرفاً برای نمایش شکل درخواست است. شناسه Metric/Dimension، نام فیلدها، Operatorها و قرارداد تاریخ باید توسط Semantic Owner و تیم DW تصویب شوند.

### قواعد Query Plan

- فقط شناسه‌های Registry قابل استفاده‌اند؛ نام آزاد ستون/جدول پذیرفته نیست.
- هر Filter دارای نوع، Operator مجاز و مقدار اعتبارسنجی‌شده است.
- تاریخ باید تقویم و مرز ابتدا/انتها را روشن کند؛ تبدیل تقویم باید صریح باشد.
- Sort فقط روی Metric یا Dimension مجاز انجام می‌شود.
- Limit دارای سقف اجباری سمت سرور است.
- Metric و Dimension ناسازگار، Filter نامعتبر یا Entity حل‌نشده رد یا Clarification می‌شود.
- فیلتر حذف‌شده یا نام resolve‌نشده نباید به‌صورت خاموش به دامنه وسیع‌تر تبدیل شود.
- Queryهای MVP فقط Read-only هستند.
- SQL آزاد، نام جدول/ستون آزاد و Expression اجرایی تولیدشده توسط LLM ممنوع است.

## 4. Analytics Provider Port

قرارداد داخلی پیشنهادی:

```python
class AnalyticsProvider(Protocol):
    async def execute(
        self,
        query: ValidatedAnalyticsQuery,
        context: TrustedRequestContext,
    ) -> AnalyticsProviderResult:
        ...
```

این امضای مفهومی است؛ مدل اجرایی نهایی باید با conventions پروژه و قراردادهای موجود هم‌راستا شود.

Adapter مسئول موارد زیر است:
- احراز هویت سرویس‌به‌سرویس و انتقال Scope معتبر؛
- نگاشت Query Plan داخلی به API/MCP/Query Builder بیرونی؛
- Timeout، Cancellation، Rate Limit و Retry محدود؛
- Mapping خطاها و اعتبارسنجی ساختار پاسخ؛
- ثبت Provider name/version و correlation/query ID.

Adapter نباید سیاست‌های معنایی را دور بزند یا مجوز را از متن LLM بپذیرد.

## 5. Analytics Provider Result

نتیجه استاندارد حداقل شامل این بخش‌هاست:

| بخش | محتوای لازم |
|---|---|
| status | موفق، جزئی، ناموفق |
| columns | شناسه/نام، نوع داده، واحد و عنوان نمایشی |
| rows | داده‌های نوع‌دار و محدود به سقف مجاز |
| pagination | cursor/has_more در صورت پشتیبانی |
| totals | جمع/تعداد فقط در صورت تعریف قرارداد |
| provenance | Provider، Query ID، Semantic Catalog version، فیلترهای اعمال‌شده |
| freshness | زمان آخرین به‌روزرسانی داده در صورت ارائه DW |
| execution | زمان اجرا، زمان پاسخ، metadata عملیاتی |
| error | کد پایدار، پیام امن و retryability |

اگر فیلد optional توسط DW ارائه نشود، باید null/unknown/unavailable باقی بماند. زمان اجرا با زمان تازگی داده یکی نیست.

## 6. Authorization و Query Policy

پیش از Provider call:
- هویت، Company/Workspace و Scope از Trusted Request Context سمت سرور تأمین شوند.
- دسترسی Metric، Dimension، Entity، فیلتر و Drill-down بررسی شود.
- حداقل بازه زمانی/حداکثر بازه، سقف ردیف، Timeout و Rate Limit اعمال شود.
- Query Plan از نظر Read-only بودن و Schema اعتبارسنجی شود.

DW/Provider نیز باید هویت یا Scope را به‌نحوی معتبر اعمال کند؛ اعتماد صرف به فیلتر ارسالی از کلاینت AI کافی نیست. روش دقیق propagation (service identity، delegated token یا claims) تصمیم باز بین CTO، ERP/Identity و DW است.

## 7. Error Contract

کدهای داخلی پیشنهادی:

- `ANALYTICS_SCOPE_DENIED`
- `ANALYTICS_METRIC_UNKNOWN`
- `ANALYTICS_DIMENSION_UNKNOWN`
- `ANALYTICS_SEMANTIC_CONFLICT`
- `ANALYTICS_FILTER_INVALID`
- `ANALYTICS_ENTITY_UNRESOLVED`
- `ANALYTICS_QUERY_LIMIT_EXCEEDED`
- `ANALYTICS_PROVIDER_UNAVAILABLE`
- `ANALYTICS_PROVIDER_TIMEOUT`
- `ANALYTICS_PROVIDER_REJECTED`
- `ANALYTICS_RESULT_SCHEMA_INVALID`
- `ANALYTICS_DATA_FRESHNESS_UNKNOWN`

این‌ها کدهای پیشنهادی داخلی‌اند؛ نگاشت به خطاهای واقعی Provider در Adapter انجام می‌شود. پیام خطا نباید SQL، Secret، داده محرمانه یا جزئیات زیرساخت را افشا کند.

## 8. Provenance و پاسخ

پاسخ عددی باید در صورت وجود اطلاعات، Metric/تعریف، واحد، بازه، فیلتر، Dimension، Provider، زمان اجرا و Data Freshness را همراه داشته باشد. Response Composer نباید مقدار محاسباتی را از متن مدل یا حافظه مکالمه بسازد؛ فقط داده نرمال‌شده Provider و محاسبات نمایشی مصوب مجاز است.

## 9. قراردادهای باز برای توافق با DW

- پروتکل: REST، MCP یا Query Builder.
- مدل Authentication و انتقال Scope.
- فهرست Metric/Dimensionهای MVP و مالک هر تعریف.
- تاریخ شمسی/میلادی، منطقه زمانی و واحد پول/مقدار.
- Pagination، سقف ردیف، Timeout و Rate Limit.
- Result Schema و Error Schema.
- SLA و Data Freshness.
- Drill-down و مسیرهای مجاز.
- نسخه‌بندی و سیاست سازگاری رو به عقب.

## 10. معیار پذیرش

- Query Plan نامعتبر قبل از Provider رد شود.
- کاربر فاقد مجوز نتواند Metric/Dimension یا داده خارج از Scope را بخواند.
- ابهام به Clarification منجر شود، نه حدس.
- فیلترهای درخواست در خروجی/Provenance قابل مشاهده باشند.
- نتیجه با سناریوی مرجع مورد توافق Product/DW تطبیق داشته باشد.
- Timeout، پاسخ خراب یا نبود داده به عدد ساختگی منجر نشود.
- Trace شامل Query ID، Semantic Version و زمان‌ها باشد.
