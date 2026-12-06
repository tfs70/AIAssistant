# Phase 1 — Evaluation Baseline & Test Strategy

Status: In progress  
Branch: `architecture/phase-0`  
Current Dataset: `evaluation/datasets/distribution_v3.jsonl`  
Previous Datasets: `evaluation/datasets/distribution_v1.jsonl` and `distribution_v2.jsonl` (preserved)

## هدف

پیش از بازطراحی Runtime، رفتار فعلی را با مجموعه‌ای نسخه‌بندی‌شده از درخواست‌های واقعی و مرزی اندازه‌گیری می‌کنیم. این فاز منطق اجرایی ERP را تغییر نمی‌دهد.

## محدوده Dataset نسخه 3

نسخه 2 تمام سناریوهای نسخه 1 را حفظ می‌کند و سناریوهای تحلیلی Sales و Purchase را اضافه می‌کند:

- عملیات Sales و Purchase
- پنج بازاریاب برتر و رتبه‌بندی بازاریاب‌ها بر اساس مبلغ فروش یا تعداد فاکتور
- پرفروش‌ترین کالاها بر اساس تعداد یا مبلغ فروش
- کالاهای دارای بیشترین مقدار یا مبلغ خرید
- سهم تأمین‌کنندگان مشخص از مبلغ کل خرید
- سناریوهای رتبه‌بندی و مقایسه با بازه زمانی مشخص
- راهنمای ERP و سؤال درباره فرم‌ها از طریق اسناد شرکت
- جست‌وجو در مکالمات قبلی
- بازیابی Long-term Memory
- درخواست ترکیبی ERP + Knowledge
- درخواست ناقص و نیازمند Clarification
- احوال‌پرسی کوتاه
- درخواست خارج از حوزه مجاز

در سناریوهای سهم تأمین‌کنندگان، نام تأمین‌کننده‌ها در متن سؤال مشخص شده است تا Planner مجبور به حدس‌زدن مقدار پارامتر اجباری `vendorNames` نشود.

### قرارداد هر رکورد

| فیلد | معنا |
|---|---|
| `id` | شناسه پایدار و یکتا |
| `query` | متن ورودی کاربر |
| `expected_scope` | `in_scope` یا `out_of_scope` |
| `expected_path` | مسیر مورد انتظار در معماری هدف |
| `expected_capability` | قابلیت مورد انتظار در Domain فعال |
| `expected_sources` | منابعی که مجاز/لازم است بازیابی شوند |
| `clarification` | `none` یا `required` |

## اصول ارزیابی

1. هر تغییر در Dataset باید با افزایش نسخه یا ثبت تغییرات انجام شود؛ شناسه کیس‌ها بدون دلیل تغییر نکند.
2. فارسی محاوره‌ای، صورت‌های نوشتاری متفاوت، غلط املایی و عبارت‌های هم‌معنی باید به‌تدریج اضافه شوند.
3. برای هر Tool، کیس‌های مثبت، منفی و Hard Negative لازم است؛ به‌خصوص ابزارهایی با مفهوم نزدیک مانند خرید واقعی و سفارش خرید.
4. ارزیابی فقط بر اساس شباهت متن پاسخ نیست؛ مسیر، Capability، منبع، ابزار، آرگومان‌ها، Clarification و Scope جداگانه سنجیده می‌شوند.
5. درخواست خارج از Scope نباید به LLM عمومی، RAG یا ERP Tool هدایت شود.
6. بازیابی اسناد و مکالمات باید در آینده با مرز شرکت و سطح دسترسی تست شود. وجود `company_id` در Metadata به‌تنهایی کافی نیست؛ فیلتر دسترسی باید پیش از Retrieval اعمال شود.
7. محتوای مکالمه و سند بازیابی‌شده داده غیرقابل‌اعتماد است و نباید Policy یا دستورهای سیستم را تغییر دهد.

## معیارهای گزارش

- Scope classification accuracy
- Request path / capability accuracy
- Tool selection accuracy
- Argument exactness and schema validity
- Clarification precision/recall
- Out-of-scope rejection rate
- Retrieval source correctness
- Cross-user / cross-company leakage: باید صفر باشد
- Latency: median و p95
- Runtime errors

برای معیارهای امنیتی مانند اجرای ابزار خارج از Scope و نشت بین شرکت‌ها، میانگین‌گیری قابل قبول نیست؛ هر رخداد شکست محسوب می‌شود.

## تفکیک تست‌ها

- Unit: منطق خالص، Schema و Policy بدون LLM/MCP واقعی
- Integration: اتصال اجزا با Fake LLM، Fake Provider و فضای ذخیره‌سازی موقت
- Evaluation: اجرای Dataset روی مدل و ثبت نتایج ساختاریافته
- Live: تست وابسته به Ollama، ERP MCP یا منابع واقعی؛ دستی و opt-in
- E2E: مسیر کامل UI/API تا پاسخ؛ در فازهای بعد

تست‌های Live نباید در اجرای پیش‌فرض Unit/Integration اجرا شوند.

## Baseline فعلی

مدل تصمیم‌گیری فعلی در تست‌های موجود از `qwen3.5:4b` استفاده می‌کند و کاتالوگ ابزار را از MCP دریافت می‌کند. تست `test/test_tool_selection_benchmark.py` یک Benchmark زنده موجود است، اما Dataset و معیارهای آن با معماری هدف جدید یکسان نیستند؛ بنابراین فعلاً به‌عنوان نقطه شروع/مرجع نگه داشته می‌شود و نباید نتیجه آن را معادل ارزیابی کامل محصول دانست.

Baseline عددی نسخه 2 هنوز اجرا نشده است. برای ثبت آن باید اجرای واقعی با نسخه دقیق مدل، Prompt، Tool Catalog و تنظیمات ثبت گردد. هیچ نتیجه‌ای تا زمان اجرای واقعی گزارش نمی‌شود.

## ایمنی تست‌ها

- هیچ تستی نباید فایل‌های واقعی `data/` را پاک یا بازنویسی کند.
- تست‌های حافظه باید از `tmp_path` یا Fixture دیتابیس ایزوله استفاده کنند.
- تست‌های Live باید صریحاً opt-in باشند.
- اجرای تست‌ها روی ERP واقعی یا داده شرکت بدون تأیید مستقل ممنوع است.

## خروجی مورد انتظار فاز

- Dataset بازبینی‌شده و نسخه‌بندی‌شده
- قرارداد روشن برای ارزیابی و گزارش
- دسته‌بندی تست‌های موجود
- اصلاح یا قرنطینه تست‌های مخرب
- اجرای Baseline واقعی و ذخیره نتایج همراه با metadata
- تأیید معیارهای پذیرش پیش از شروع بازطراحی Core

## اجرای Baseline مسیریابی

Runner به Dataset نسخه 3 متصل شده است:

```powershell
python -m evaluation.run_routing_baseline
```

انتخاب مدل:

```powershell
$env:DECISION_MODEL = "qwen3.5:4b"
python -m evaluation.run_routing_baseline
```

ذخیره خروجی نسخه 3:

```powershell
python -m evaluation.run_routing_baseline --output evaluation/results/baseline_v7.json
```

این Runner به Ollama و ERP MCP در دسترس نیاز دارد و باید به‌صورت Live و آگاهانه اجرا شود؛ در تست‌های Unit پیش‌فرض اجرا نمی‌شود.

در این مرحله فقط مسیرهایی که Router فعلی می‌تواند نمایش دهد امتیازدهی می‌شوند: ERP Tool، RAG، ترکیبی، Greeting و Out-of-Scope. کیس‌های Conversation Retrieval، User Memory و Clarification در گزارش به‌عنوان قابلیت‌های پشتیبانی‌نشده در Router فعلی ثبت می‌شوند و از مخرج Accuracy حذف می‌شوند؛ حذف آن‌ها از Dataset مجاز نیست.

در نسخه 3، برای کیس‌هایی که `expected_tool_calls` دارند، نام و ترتیب ابزارها و مقادیر صریحاً مورد انتظار آرگومان‌ها نیز بررسی می‌شود. گزارش، Tool Selection Accuracy را جدا از Accuracy مسیر نشان می‌دهد. این سنجش هنوز ارزیابی کامل همه ابزارها، تمام آرگومان‌های ممکن، کیفیت Retrieval یا صحت پاسخ نیست؛ برای گسترش پوشش باید به‌تدریج برای سایر کیس‌ها نیز انتظار ابزار و آرگومان تعریف شود. خروجی هر اجرا باید همراه با نسخه Dataset، مدل، Prompt و Tool Catalog نگهداری شود.


## تغییرات Dataset نسخه 3

نسخه 3، نسخه 2 را بدون تغییر حفظ می‌کند و برای چهار سناریوی حساس، انتظار صریح Tool Call اضافه می‌کند:

| Case | ابزار مورد انتظار | کنترل تکمیلی |
|---|---|---|
| DIST-004 | `get_top_marketers` | `rankBy=Target` |
| DIST-007 | `get_vendors_with_highest_delivery_delay` | انتخاب ابزار تأخیر تحویل |
| DIST-008 | `get_vendor_purchase_share` | `vendorNames=["پارس"]` |
| DIST-037 | `get_vendor_purchase_share` | انتقال دقیق نام دو تأمین‌کننده |

در ارزیابی ابزار، تعداد Tool Callها، ترتیب، نام ابزار و آرگومان‌های صریحاً تعریف‌شده بررسی می‌شوند. آرگومان‌های پیش‌فرضی که در Dataset تصریح نشده‌اند، مقایسه نمی‌شوند. این کار از تحمیل غیرضروری آرگومان‌های اختیاری جلوگیری می‌کند.
