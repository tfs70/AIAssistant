# Data Foundation — قراردادهای داده و ذخیره‌سازی

نسخه: 0.1.0  
وضعیت: پیش‌نویس برای تأیید  
مرحله: Stage 0 — Requirements & Architecture

## 1. هدف و محدوده

این سند قرارداد داده‌ای میان Conversation Manager، Orchestrator، Context Builder و لایه‌های ذخیره‌سازی را مشخص می‌کند. این سند طراحی مفهومی و مستقل از زبان برنامه‌نویسی است؛ پیاده‌سازی Python، SQL Schema و Elasticsearch Mapping در مرحله پیاده‌سازی Data Foundation انجام می‌شود.

محدوده MVP:
- Conversation و Message History
- Conversation State و Task State
- Clarification و Approval State
- User Memory
- Company Knowledge در قرارداد RAG، با جزئیات Ingestion و Retrieval در طراحی RAG

Ticketing خارج از MVP است.

## 2. اصول مالکیت داده

| داده | منبع حقیقت | محل ذخیره | توضیح |
|---|---|---|---|
| Conversation metadata و Message History | AI Assistant | Elasticsearch | متن کامل پیام فقط اینجا ذخیره می‌شود |
| User Memory | AI Assistant | Elasticsearch | مستقل از History و با مالکیت User |
| Company Knowledge | منبع اسناد تأییدشده شرکت | Elasticsearch | Index و ACL مستقل |
| Conversation State | AI Assistant | SQL Server | وضعیت جاری و اطلاعات لازم برای ادامه |
| Task State | AI Assistant | SQL Server | وضعیت اجرای Plan/Task |
| Clarification State | AI Assistant | SQL Server | سؤال باز و Slotهای ناقص |
| Approval State | AI Assistant | SQL Server | وضعیت تأیید عملیات |
| داده عملیاتی خرید و فروش | ERP | ERP | از طریق Provider خوانده/تغییر داده می‌شود |

قواعد:
1. Elasticsearch مرجع یگانه متن کامل سؤال‌ها، جواب‌ها و پیام‌های Tool است.
2. SQL Server نباید متن کامل Message یا نسخه دوم قابل‌ویرایش History را نگه دارد.
3. SQL Server می‌تواند شناسه Message، وضعیت Persist شدن آن، شماره ترتیب و اطلاعات کنترلی لازم برای بازیابی را نگه دارد؛ این اطلاعات کپی محتوای پیام نیستند.
4. History، Memory و Knowledge حتی در یک موتور، قرارداد، Index، Retention و فیلتر دسترسی مستقل دارند.
5. هیچ داده‌ای از مخزن بدون فیلتر مالکیت و مجوز وارد Context مدل نمی‌شود.

## 3. شناسه‌ها و کلیدهای ارتباطی

تمام شناسه‌های داخلی در سطح قرارداد UUID هستند و به شکل رشته استاندارد ذخیره/منتقل می‌شوند. تولید شناسه در Application انجام می‌شود؛ شناسه نباید توسط LLM تولید یا تغییر داده شود.

| شناسه | دامنه یکتایی | کاربرد |
|---|---|---|
| company_id | سراسری در نصب | شرکت/مستأجر مالک داده |
| user_id | سراسری در ERP یا نگاشت داخلی پایدار | مالک مکالمه و Memory |
| conversation_id | سراسری | اتصال History در Elasticsearch به State در SQL |
| message_id | سراسری | شناسه پایدار هر Message و کلید Idempotency |
| turn_id | در سطح نصب یکتا | یک نوبت ورودی کاربر و پاسخ متناظر |
| task_id | سراسری | اجرای یک کار چندمرحله‌ای |
| plan_id | سراسری | نسخه Plan تولیدشده |
| approval_id | سراسری | درخواست تأیید |
| memory_id | سراسری | رکورد مستقل Memory |
| correlation_id | در سطح درخواست یکتا | ردیابی یک درخواست در کل سرویس‌ها |

قواعد:
- کلیدهای ارتباطی در هر دو مخزن بدون تبدیل یا تولید مجدد استفاده می‌شوند.
- company_id و user_id باید از UserContext معتبر ساخته شوند؛ مقدار ارسالی مستقیم UI قابل اعتماد نیست.
- اگر ERP شناسه عددی دارد، Adapter آن را به یک شناسه قراردادی پایدار و بدون ابهام نگاشت می‌کند؛ مقدار اصلی ERP نیز در صورت نیاز به‌عنوان external_user_id نگهداری می‌شود.
- هر سند Conversation/Message/Memory در Elasticsearch و هر ردیف State مرتبط در SQL باید company_id و user_id لازم برای اعمال فیلتر دسترسی را داشته باشد.
- Message به Conversation و Turn متصل است؛ Task به Conversation و Turn متصل است؛ State با conversation_id کلید می‌خورد.

## 4. Conversation Contract

Conversation نماینده یک رشته گفتگوی پایدار میان یک User و دستیار است.

| فیلد | نوع | الزامی | توضیح |
|---|---|---:|---|
| conversation_id | UUID | بله | شناسه پایدار |
| company_id | string | بله | مالک سازمانی |
| user_id | string | بله | مالک مکالمه |
| title | string? | خیر | عنوان نمایشی؛ قابل تولید/به‌روزرسانی |
| status | enum | بله | active / archived / deleted |
| created_at | datetime UTC | بله | زمان ایجاد |
| updated_at | datetime UTC | بله | آخرین تغییر metadata |
| last_message_at | datetime UTC? | خیر | زمان آخرین پیام ثبت‌شده |
| schema_version | string | بله | نسخه قرارداد |

ذخیره‌سازی:
- Conversation metadata در Elasticsearch و جدا از اسناد Message نگهداری می‌شود (می‌تواند در Index مستقل یا نوع سند مستقل باشد).
- SQL State با conversation_id به Conversation ارجاع می‌دهد؛ SQL مالک عنوان یا متن History نیست.
- دسترسی به Conversation با company_id و user_id یا مجوز مدیریتی معتبر محدود می‌شود.

## 5. Message Contract

هر پیام یک سند مستقل و append-only در History است.

| فیلد | نوع | الزامی | توضیح |
|---|---|---:|---|
| message_id | UUID | بله | شناسه پایدار و Idempotency key |
| conversation_id | UUID | بله | مکالمه مربوط |
| turn_id | UUID | بله | نوبت مربوط |
| company_id | string | بله | فیلتر مالکیت |
| user_id | string | بله | مالک مکالمه |
| sequence_no | integer | بله | ترتیب یکتا در Conversation |
| role | enum | بله | user / assistant / tool |
| content | string یا ContentPart[] | بله | متن یا محتوای ساختاریافته |
| content_type | enum | بله | text / structured / mixed |
| created_at | datetime UTC | بله | زمان ایجاد در Application |
| status | enum | بله | complete / interrupted |
| metadata | object | خیر | مدل، نام Tool، نوع پاسخ، token usage و غیره |
| correlation_id | UUID/string | بله | ردیابی درخواست |
| schema_version | string | بله | نسخه قرارداد |

قواعد:
- Message پس از ثبت در History ویرایش درجا نمی‌شود؛ اصلاح یا تکمیل با Message جدید یا رویداد اصلاحی مشخص انجام می‌شود.
- sequence_no ترتیب قطعی پیام‌ها را تعیین می‌کند؛ برای تخصیص آن از Conversation State در SQL و کنترل هم‌زمانی استفاده می‌شود.
- پیام‌های system prompt و محتوای داخلی محرمانه مدل به‌صورت پیش‌فرض در History کاربر ذخیره نمی‌شوند.
- پیام Tool فقط در حد لازم برای فهم و بازیابی مکالمه ثبت می‌شود؛ خروجی حساس یا حجیم باید طبق سیاست Redaction/Truncation مدیریت شود.
- محتوای کامل پیام در SQL ذخیره نمی‌شود.
- درج مجدد یک message_id نباید سند تکراری بسازد؛ عملیات append باید Idempotent باشد.

## 6. User Memory Contract

Memory یک Fact یا Preference پایدار و قابل بازیابی درباره User است؛ History منبع شواهد است، اما خود History به‌معنی Memory نیست.

| فیلد | نوع | الزامی | توضیح |
|---|---|---:|---|
| memory_id | UUID | بله | شناسه رکورد |
| company_id | string | بله | مرز سازمانی |
| user_id | string | بله | مالک حافظه |
| memory_type | enum | بله | preference / profile / workflow_context / other |
| fact | string | بله | متن Fact مستقل و کوتاه |
| normalized_key | string | بله | کلید معنایی برای جلوگیری از رکورد تکراری |
| source_message_ids | UUID[] | بله | پیام‌های منشأ در History |
| confidence | number 0..1 | بله | اطمینان استخراج |
| status | enum | بله | active / superseded / deleted |
| sensitivity | enum | بله | normal / restricted |
| valid_from | datetime UTC | بله | شروع اعتبار |
| valid_until | datetime UTC? | خیر | پایان اعتبار احتمالی |
| last_confirmed_at | datetime UTC? | خیر | آخرین تأیید User |
| created_at / updated_at | datetime UTC | بله | زمان‌ها |
| schema_version | string | بله | نسخه قرارداد |

قواعد:
- Memory به User و Company مشخص تعلق دارد؛ Memory یک User هرگز برای User دیگر قابل بازیابی نیست.
- Memory در Index مستقل از Conversation History ذخیره می‌شود.
- هر Fact باید provenance داشته باشد؛ یعنی به پیام یا منبعی که از آن استخراج شده ارجاع دهد.
- تغییر یک Fact، رکورد قبلی را بی‌ردپا بازنویسی نمی‌کند؛ رکورد قبلی superseded یا versioned می‌شود.
- حذف Memory باید وضعیت حذف را اعمال کند و از Retrieval بعدی جلوگیری کند؛ حذف/نگهداری شواهد منبع طبق سیاست Retention جداگانه است.
- Memory نباید حدس مدل را به‌عنوان واقعیت قطعی ثبت کند. confidence پایین یا Fact مبهم باید برای ذخیره‌سازی رد یا نیازمند تأیید باشد.
- داده حساس بدون سیاست و مجوز صریح نباید به Memory تبدیل شود.

## 7. Conversation State Contract

State فقط اطلاعات عملیاتی لازم برای ادامه مکالمه را نگه می‌دارد؛ متن کامل History یا Memory در آن قرار نمی‌گیرد.

| فیلد | نوع | الزامی | توضیح |
|---|---|---:|---|
| conversation_id | UUID | بله | کلید اصلی |
| company_id | string | بله | مالک سازمانی |
| user_id | string | بله | مالک مکالمه |
| status | enum | بله | idle / processing / waiting_clarification / waiting_approval / failed |
| active_turn_id | UUID? | خیر | نوبت جاری |
| phase | enum | بله | مرحله جاری Orchestration |
| intent | string? | خیر | Intent تشخیص داده‌شده |
| domain_id | string | بله | باید با Domain نصب فعال برابر باشد |
| slots | JSON object | بله | مقادیر استخراج‌شده/تأییدشده |
| missing_slots | string[] | بله | Slotهای ضروری ناقص |
| pending_plan | JSON object? | خیر | Plan جاری، بدون متن کامل مکالمه |
| pending_clarification_id | UUID? | خیر | سؤال باز |
| pending_approval_id | UUID? | خیر | تأیید باز |
| last_message_id | UUID? | خیر | آخرین Message ثبت‌شده در ES |
| next_sequence_no | integer | بله | شماره بعدی پیام |
| version | integer | بله | Optimistic concurrency |
| expires_at | datetime UTC? | خیر | انقضای State موقت |
| created_at / updated_at | datetime UTC | بله | زمان‌ها |

قواعد:
- SQL Server مرجع یگانه State است.
- هر تغییر State با expected_version انجام می‌شود؛ عدم تطابق باید concurrency_conflict برگرداند.
- درخواست هم‌زمان برای یک Conversation باید با رزرو Turn یا کنترل Version سریال‌سازی شود؛ دو Turn نباید بی‌قید هم‌زمان State را بازنویسی کنند.
- State فقط داده لازم برای ادامه را دارد؛ برای متن قبلی باید به HistoryRepository مراجعه شود.
- State منقضی‌شده قابل بازیابی خودکار نیست مگر اینکه سیاست مشخصی برای resume تعریف شده باشد.

## 8. Task State Contract

Task نماینده اجرای یک درخواست است که ممکن است چند Action، Clarification یا Approval داشته باشد.

فیلدهای اصلی:
- task_id, conversation_id, turn_id, company_id, user_id
- plan_id, plan_version
- status: created / planning / waiting_clarification / waiting_approval / running / partially_completed / completed / failed / cancelled
- current_action_id
- action_states: فهرست شناسه Action، status، attempt، شروع/پایان، error_code و output_snapshot ساختاریافته در حد لازم برای ادامه Task
- result_references: شناسه پیام یا مرجع نتیجه قابل نمایش در History؛ نه کپی متن پاسخ نهایی
- version, created_at, updated_at, expires_at

Task State در SQL Server نگهداری می‌شود. برای بازیابی پس از Restart، خروجی ساختاریافته و محدود هر Action که برای ادامه Plan لازم است می‌تواند در Task State ذخیره شود؛ این خروجی، متن کامل پاسخ مکالمه نیست. نتیجه قابل نمایش و محتوای پیام نهایی در Elasticsearch ذخیره می‌شود. خروجی حساس باید پیش از ذخیره‌سازی Redact شود و برای خروجی حجیم فقط Reference نگهداری شود.

## 9. Turn Reservation و ترتیب پردازش

برای جلوگیری از پردازش هم‌زمان و دوباره‌کاری:
1. Application یک turn_id، message_id و correlation_id تولید می‌کند.
2. SQL با تراکنش کوتاه، Turn را برای conversation_id رزرو و sequence_no را تخصیص می‌دهد؛ فقط شناسه‌ها، وضعیت و زمان‌ها ذخیره می‌شوند، نه متن پیام.
3. پیام User با همان message_id در Elasticsearch ثبت می‌شود.
4. پس از تأیید Elasticsearch، SQL وضعیت ثبت پیام را به persisted تغییر می‌دهد و پردازش Orchestration آغاز می‌شود.
5. پاسخ Assistant نیز ابتدا با message_id مستقل و Idempotency در Elasticsearch ثبت می‌شود؛ سپس SQL State به وضعیت نهایی Turn تغییر می‌کند.
6. در Clarification یا Approval، Message پاسخ در History ثبت و State متناظر در SQL به waiting_clarification یا waiting_approval تغییر می‌کند.

این ترتیب تضمین تراکنش توزیع‌شده ایجاد نمی‌کند؛ برای همین مرحله بعدی بازیابی خطای جزئی الزامی است.

## 10. Consistency، Idempotency و بازیابی خطا

تراکنش اتمیک بین SQL Server و Elasticsearch فرض نمی‌شود. الگوی MVP، هماهنگ‌سازی مرحله‌ای و قابل Retry است.

| نقطه شکست | وضعیت ممکن | رفتار بازیابی |
|---|---|---|
| پیش از رزرو Turn در SQL | هیچ داده‌ای ثبت نشده | درخواست قابل ارسال مجدد است |
| پس از رزرو SQL و پیش از ثبت ES | Turn در حالت pending و پیام در ES وجود ندارد | Retry ثبت ES با همان message_id |
| پس از ثبت ES و پیش از به‌روزرسانی SQL | پیام وجود دارد، SQL هنوز pending است | بررسی message_id در ES و تکمیل وضعیت SQL |
| هنگام ثبت پاسخ Assistant در ES | Task در SQL هنوز processing است | Retry با همان message_id؛ از تولید پیام تکراری جلوگیری شود |
| پس از ثبت پاسخ ES و پیش از تکمیل SQL | پاسخ موجود است ولی State نهایی نیست | Reconciliation با بررسی مرجع پیام و تکمیل State |

الزامات:
- هیچ Retry نباید شناسه جدید برای همان عملیات منطقی تولید کند.
- message_id و idempotency_key در Retry ثابت می‌مانند.
- SQL باید وضعیت‌های pending/persisted/failed را برای مراحل ثبت نگه دارد.
- یک Reconciliation Worker/Job دوره‌ای، Turnهای pending یا ناسازگار را بررسی می‌کند؛ این Worker در MVP می‌تواند ساده و زمان‌بندی‌شده باشد.
- اگر Elasticsearch در دسترس نیست، درخواست نباید به‌عنوان پیام پذیرفته‌شده یا پاسخ تکمیل‌شده اعلام شود.
- اگر پیام در Elasticsearch ثبت شده ولی به‌روزرسانی SQL شکست خورد، پیام حذف نمی‌شود؛ SQL از روی شناسه و وضعیت ثبت‌شده Reconcile می‌شود.
- خطاهای transient قابل Retry هستند؛ خطاهای validation/policy قابل Retry خودکار نیستند.
- Dead-letter یا وضعیت نیازمند بررسی برای مواردی که پس از تعداد Retry مجاز بازیابی نشده‌اند باید وجود داشته باشد.
- Reconciliation مربوط به ذخیره‌سازی پیام هرگز نباید به‌تنهایی باعث اجرای مجدد Tool شود. Retry عملیات ERP تابع idempotency و سیاست همان Tool است؛ اگر معلوم نباشد عملیات جانبی انجام شده یا نه، Task باید در وضعیت نامشخص/نیازمند بررسی قرار گیرد و نتیجه از Provider استعلام شود، نه اینکه کورکورانه اجرا تکرار شود.

## 11. قرارداد دسترسی و جداسازی داده

- تمام Queryهای Conversation و Memory باید هم‌زمان با company_id و user_id فیلتر شوند، مگر اینکه یک مجوز مدیریتی مشخص و معتبر وجود داشته باشد.
- فیلترهای امنیتی در لایه Repository/Provider اعمال می‌شوند؛ اتکا به فیلتر تولیدشده توسط LLM ممنوع است.
- Retrieval برداری و متنی باید دقیقاً همان محدودیت‌های ACL را اعمال کند.
- SQL State نیز با conversation_id به‌تنهایی خوانده نمی‌شود؛ مالکیت company_id/user_id باید کنترل شود.
- داده UI یا مدل منبع هویت نیست.
- تست‌های جداسازی User/Company باید معیار پذیرش صفر نشت داشته باشند.

## 12. خارج از محدوده این قرارداد

این سند عمداً جزئیات زیر را نهایی نمی‌کند:
- نام و تعداد دقیق Elasticsearch Indexها، Aliasها و ILM Policy
- Mapping نهایی Vector و Analyzerها
- نوع دقیق SQL Tableها، Indexها و Migrationها
- انتخاب Job Scheduler و مکانیزم اجرای Worker
- Retention عددی و مدت نگهداری داده‌ها
- پیاده‌سازی Auth واقعی و اتصال به ERP Identity
- مدل دقیق Ingestion و Chunking اسناد؛ در سند RAG تکمیل می‌شود

این موارد باید در طراحی/پیاده‌سازی مرحله مربوطه با تست و Benchmark تعیین شوند؛ نباید به‌صورت حدس در قرارداد پایه تثبیت شوند.

## 13. معیار پذیرش قرارداد Data Foundation

- [ ] Conversation و Message دارای شناسه پایدار و مالکیت مشخص باشند.
- [ ] متن کامل Message فقط در Elasticsearch نگهداری شود.
- [ ] History، Memory و Knowledge از نظر قرارداد و Index مستقل باشند.
- [ ] Memory دارای provenance، confidence، validity و lifecycle باشد.
- [ ] SQL State دارای version و کنترل هم‌زمانی باشد.
- [ ] ارتباط شناسه‌ها بین SQL و Elasticsearch بدون تبدیل حفظ شود.
- [ ] Retry ثبت پیام idempotent باشد.
- [ ] خطاهای بین دو مخزن قابل Reconciliation باشند.
- [ ] دسترسی به Conversation و Memory با User/Company فیلتر شود.
- [ ] هیچ عملیات ذخیره‌سازی دو مخزن را دارای تراکنش اتمیک فرض نکند.
