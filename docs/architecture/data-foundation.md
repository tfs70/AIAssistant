# Data Foundation — قراردادهای داده و ذخیره‌سازی

نسخه: 0.4.0  
وضعیت: قرارداد اجرایی Stage 2  
مرحله: Stage 2 — Data & Memory Foundation

## 1. هدف و محدوده

این سند قرارداد داده‌ای میان Conversation Manager، Orchestrator، Context Builder و لایه‌های ذخیره‌سازی را مشخص می‌کند. این سند طراحی مفهومی و مستقل از زبان برنامه‌نویسی است؛ پیاده‌سازی Python، SQL Schema و Elasticsearch Mapping در مرحله پیاده‌سازی Data Foundation انجام می‌شود.

محدوده MVP:
- Conversation و Message History
- Conversation State و Task State
- Clarification و Approval State
- User Memory
- Company Knowledge در قرارداد RAG، با جزئیات Ingestion و Retrieval در طراحی RAG

گردش‌کار کامل Ticketing (ایجاد، تغییر وضعیت و مدیریت تیکت) خارج از MVP است؛ تیکت‌های تأییدشده می‌توانند با رعایت ACL و قرارداد منبع، به‌عنوان Company Knowledge در RAG استفاده شوند.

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
| message_id | سراسری | شناسه پایدار هر Message؛ مستقل از کلید Idempotency درخواست |
| turn_id | در سطح نصب یکتا | یک نوبت ورودی کاربر و پاسخ متناظر |
| task_id | سراسری | اجرای یک کار چندمرحله‌ای |
| plan_id | سراسری | نسخه Plan تولیدشده |
| approval_id | سراسری | درخواست تأیید |
| memory_id | سراسری | رکورد مستقل Memory |
| correlation_id | در سطح درخواست یکتا | ردیابی یک درخواست در کل سرویس‌ها |

قواعد:
- کلیدهای ارتباطی در هر دو مخزن بدون تبدیل یا تولید مجدد استفاده می‌شوند.
- company_id و user_id باید از RequestContext معتبر ساخته شوند؛ مقدار ارسالی مستقیم UI قابل اعتماد نیست.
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
| version | integer | بله | نسخه metadata برای کنترل هم‌زمانی |

ذخیره‌سازی:
- Conversation metadata در Elasticsearch و جدا از اسناد Message نگهداری می‌شود (می‌تواند در Index مستقل یا نوع سند مستقل باشد).
- SQL State با conversation_id به Conversation ارجاع می‌دهد؛ SQL مالک عنوان یا متن History نیست.
- تغییر metadata و حذف منطقی Conversation با expected_version انجام می‌شود؛ حذف فیزیکی در قرارداد عمومی وجود ندارد.
- دسترسی به Conversation با company_id و user_id یا مجوز مدیریتی معتبر محدود می‌شود.

## 5. Message Contract

هر پیام یک سند مستقل و append-only در History است.

| فیلد | نوع | الزامی | توضیح |
|---|---|---:|---|
| message_id | UUID | بله | شناسه پایدار و یکتای Message؛ کلید Idempotency در ورودی عملیات جداگانه است |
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
- کلید Idempotency به‌صورت جداگانه به عملیات append داده می‌شود و در محدوده company_id + user_id + conversation_id یکتا است؛ message_id شناسه رکورد است و جایگزین کلید عملیات نیست.

## 6. User Memory Contract

User Memory مجموعه‌ای از Factها و Preferenceهای پایدار درباره یک فرد است که مستقل از Conversation History نگهداری می‌شود و در گفتگوهای مختلف همان فرد قابل استفاده است. History منبع شواهد و زمینه مکالمه است؛ خود History به‌معنی Memory نیست.

| فیلد | نوع | الزامی | توضیح |
|---|---|---:|---|
| memory_id | UUID | بله | شناسه رکورد |
| company_id | string | بله | مرز سازمانی و مالکیت Factهای وابسته به شرکت |
| user_id | string | بله | مالک حافظه؛ بازیابی فقط برای همین فرد |
| memory_type | enum | بله | profile / preference / goal / workflow_context / recurring_pattern / other |
| fact | string | بله | Fact مستقل، کوتاه و قابل فهم |
| normalized_key | string | بله | کلید معنایی برای جلوگیری از رکورد تکراری و مدیریت تغییر |
| source_conversation_id | UUID | بله | شناسه گفتگویی که Fact از آن استخراج شده؛ صرفاً provenance |
| source_message_ids | UUID[] | بله | پیام‌های منشأ؛ صرفاً شناسه‌های provenance و نه محتوای پیام |
| source_type | enum | بله | explicit / inferred / user_confirmed / imported |
| confidence | number 0..1 | بله | اطمینان استخراج |
| status | enum | بله | active / superseded / deleted |
| sensitivity | enum | بله | normal / restricted |
| valid_from | datetime UTC | بله | شروع اعتبار |
| valid_until | datetime UTC? | خیر | پایان اعتبار احتمالی |
| last_confirmed_at | datetime UTC? | خیر | آخرین تأیید User |
| created_at / updated_at | datetime UTC | بله | زمان‌ها |
| schema_version | string | بله | نسخه قرارداد |

قواعد:
- Memory به یک User تعلق دارد و در گفتگوهای مختلف همان User قابل استفاده است؛ هرگز برای User دیگر قابل بازیابی نیست.
- Memory در Index و Repository مستقل از Conversation History ذخیره می‌شود.
- Factهای شخصی عمومی و Factهای وابسته به یک شرکت باید در Scope مناسب ذخیره شوند؛ Fact وابسته به شرکت نباید به Context شرکت دیگر نشت کند.
- هر Fact باید provenance داشته باشد؛ شناسه منبع برای ردیابی منشأ نگهداری می‌شود، اما محتوای History داخل Memory کپی نمی‌شود.
- Fact Extractor به‌صورت غیرهم‌زمان و از طریق کار پس‌زمینه اجرا می‌شود؛ استخراج نباید مسیر پاسخ‌دهی عادی را بی‌دلیل مسدود کند.
- فقط Factهای پایدار، مفید و با اطمینان کافی ثبت می‌شوند؛ پیام روزمره، موضوع موقت یا سؤال منفرد به‌طور خودکار Memory نیست.
- تکرار سؤال به‌تنهایی اثبات علاقه یا ترجیح نیست؛ تشخیص الگو باید آستانه اطمینان و در صورت نیاز تأیید User داشته باشد.
- Fact مبهم، متناقض یا کم‌اطمینان رد می‌شود یا برای تأیید ارائه می‌شود؛ حدس مدل نباید به‌عنوان واقعیت قطعی ذخیره شود.
- برای هر normalized_key فقط یک Fact فعال معتبر وجود دارد؛ تغییر Fact با ثبت نسخه/وضعیت superseded انجام می‌شود و تاریخچه تغییرات بی‌ردپا بازنویسی نمی‌شود.
- حذف یک Conversation، Memoryهای مستقلی را که پیش‌تر استخراج و ثبت شده‌اند حذف نمی‌کند؛ در نتیجه Factهای پایدار در گفتگوهای بعدی باقی می‌مانند.
- اگر Conversation پیش از تکمیل کار استخراج حذف شود، Job استخراج باید لغو یا پیش از نوشتن دوباره وضعیت Conversation را بررسی و از ایجاد Memory جدید جلوگیری کند.
- حذف یک Fact از طریق Memory Manager انجام می‌شود و باید آن را فوراً از Retrievalهای بعدی خارج کند.
- حذف Conversation باید محتوای همان Conversation و داده‌های وابسته به آن مانند Messageها و Summaryهای مختص همان گفتگو را حذف کند؛ این عملیات نباید User Memory مستقل را حذف کند.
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
- [ ] Factهای پایدار به‌صورت غیرهم‌زمان استخراج و بین گفتگوهای همان User قابل استفاده باشند.
- [ ] حذف Conversation، History آن را حذف کند اما Factهای مستقل و ثبت‌شده User Memory را حفظ کند.
- [ ] Job استخراج در صورت حذف Conversation پیش از ثبت Fact، از ایجاد Memory جدید جلوگیری کند.
- [ ] SQL State دارای version و کنترل هم‌زمانی باشد.
- [ ] ارتباط شناسه‌ها بین SQL و Elasticsearch بدون تبدیل حفظ شود.
- [ ] Retry ثبت پیام idempotent باشد.
- [ ] خطاهای بین دو مخزن قابل Reconciliation باشند.
- [ ] دسترسی به Conversation و Memory با User/Company فیلتر شود.
- [ ] هیچ عملیات ذخیره‌سازی دو مخزن را دارای تراکنش اتمیک فرض نکند.


## 14. اصل استقلال زیرسیستم‌ها و قابلیت جایگزینی

این اصل برای تمام معماری الزامی است: **هیچ ماژولی نباید به جزئیات داخلی یا فناوری ذخیره‌سازی ماژول دیگر وابسته شود.** انتخاب فعلی Elasticsearch و SQL Server تصمیم زیرساختی MVP است، نه بخشی از قرارداد کسب‌وکار.

### 14.1 مرزهای مستقل

| زیرسیستم | مالکیت و مسئولیت | قرارداد قابل مشاهده برای سایر بخش‌ها | جزئیاتی که باید پنهان بماند |
|---|---|---|---|
| Conversation History | ثبت و بازیابی Conversation/Message | History Repository | Index، Mapping، Query DSL، Analyzer و تنظیمات Elasticsearch |
| User Memory | چرخه عمر Factهای کاربر | Memory Repository | ساختار Index، Vector و الگوریتم جست‌وجو |
| Company Knowledge / RAG | ورود، نسخه‌بندی، ACL و بازیابی اسناد شرکت | Knowledge/RAG Provider | Chunking، Embedding، Index و موتور Retrieval |
| Conversation State | وضعیت جاری مکالمه و کنترل هم‌زمانی | Conversation State Repository | جدول‌ها، Stored Procedureها و جزئیات SQL |
| Task Execution State | وضعیت Task و Actionها و بازیابی اجرای نیمه‌تمام | Task State Repository | Schema، JSON storage و تراکنش‌های SQL |
| Clarification | سؤال باز، Slotهای ناقص و چرخه پاسخ | Clarification Service/Repository | نحوه نگهداری و Query داخلی |
| Approval | درخواست و نتیجه تأیید | Approval Service/Repository | جدول‌ها و پیاده‌سازی داخلی |
| ERP Integration | دسترسی به داده و عملیات ERP | ERP Provider | پروتکل MCP، جزئیات شبکه و شکل پاسخ خام ERP |

هر زیرسیستم مالک داده و قواعد چرخه عمر خودش است. سایر بخش‌ها فقط از طریق قرارداد عمومی آن با آن تعامل می‌کنند.

### 14.2 جهت وابستگی

- Orchestrator فقط به قراردادهای Application/Domain وابسته است؛ نباید Elasticsearch Client، SQL Client یا ساختار جدول‌ها را بشناسد.
- Conversation Manager از Repository Contract استفاده می‌کند، نه از پیاده‌سازی Elasticsearch یا SQL.
- Context Builder از History، Memory و Knowledge از طریق قراردادهای مستقل داده می‌گیرد؛ نباید مستقیماً Index یا جدول آن‌ها را Query کند.
- RAG نباید برای خواندن History یا Memory به Indexهای آن‌ها دسترسی مستقیم داشته باشد.
- History، Memory و Knowledge حتی اگر همگی روی Elasticsearch باشند، نباید Repository، Mapping یا منطق دسترسی مشترک و درهم‌تنیده داشته باشند.
- SQL Repositoryها نیز می‌توانند از یک اتصال یا زیرساخت مشترک استفاده کنند، اما مالکیت Schema، Migration و قرارداد هر زیرسیستم باید مشخص و مستقل بماند.
- وابستگی پیاده‌سازی‌ها فقط به سمت قراردادهای پایدار است؛ قراردادها نباید به کلاس‌ها یا SDKهای Vendor وابسته شوند.

### 14.3 Adapter و Composition Root

برای هر قرارداد، یک Adapter قابل تعویض پیاده‌سازی می‌شود؛ برای نمونه:
- `ElasticsearchConversationHistoryRepository`
- `ElasticsearchUserMemoryRepository`
- `ElasticsearchKnowledgeRepository`
- `SqlConversationStateRepository`
- `SqlTaskStateRepository`

این نام‌ها نمونه‌اند و الزام به همین نام‌گذاری نیستند.

انتخاب Adapterها در نقطه راه‌اندازی برنامه (Composition Root / Dependency Injection) انجام می‌شود. منطق اصلی برنامه فقط Interface/Protocol یا قرارداد معادل را دریافت می‌کند. تعویض فناوری باید با جایگزینی Adapter و تنظیمات مربوط انجام شود، نه با تغییر Orchestrator و منطق کسب‌وکار.

### 14.4 استقلال در کد و ساختار پروژه

در پیاده‌سازی:
1. برای هر زیرسیستم ماژول/Package مشخص با API عمومی محدود تعریف شود.
2. مدل‌های داخلی و ORM/SDK Modelها از قراردادهای عمومی جدا باشند.
3. هیچ ماژولی به Repository داخلی زیرسیستم دیگر دسترسی نداشته باشد.
4. ارتباط بین ماژول‌ها از طریق قراردادهای صریح و تزریق وابستگی باشد؛ Import دوری و دسترسی به Global Singleton ممنوع است.
5. تنظیمات اتصال، نام Index/Table و جزئیات Provider در Configuration همان Adapter نگهداری شوند.
6. Migration و Versioning هر مخزن مستقل و قابل اجرا/بازگشت باشد.
7. تغییر قرارداد عمومی نسخه‌بندی شود و تا حد امکان با نسخه قبلی سازگار بماند.
8. تست‌های Contract برای هر Adapter اجرا شوند تا هر پیاده‌سازی جدید همان رفتار مورد انتظار را ارائه کند.

### 14.5 معیار تعویض فناوری

تعویض یک فناوری زمانی مستقل محسوب می‌شود که:
- قرارداد عمومی آن زیرسیستم تغییر نکند؛ یا تغییر آن فقط از طریق نسخه‌بندی کنترل‌شده انجام شود.
- Adapter جدید تمام Contract Testهای همان زیرسیستم را پاس کند.
- داده‌ها با Migration/Backfill مستقل منتقل و صحت آن‌ها مقایسه شود.
- در دوره مهاجرت، مسیر خواندن/نوشتن و نقطه بازگشت مشخص باشد.
- سایر زیرسیستم‌ها و Orchestrator مجبور به شناخت فناوری جدید نشوند.

## 15. محدودیت اندازه و کارایی Task State

SQL Server برای Task State انتخاب شده چون این داده تراکنشی، ساختاریافته، نیازمند کنترل هم‌زمانی و بازیابی قابل اتکاست. برای جلوگیری از تبدیل آن به محل ذخیره خروجی‌های حجیم:

- فقط وضعیت Task/Action، شناسه‌ها، زمان‌ها، تعداد تلاش، خطای استاندارد و Checkpoint کوچک مورد نیاز برای ادامه ذخیره می‌شود.
- `output_snapshot` اختیاری و محدود است؛ فقط داده ساختاریافته‌ای ذخیره می‌شود که Action بعدی یا Recovery واقعاً به آن نیاز دارد.
- متن کامل پاسخ، جدول‌های بزرگ، فایل‌ها و خروجی حجیم Tool در Task State قرار نمی‌گیرند؛ فقط Reference پایدار به محل نگهداری نتیجه ثبت می‌شود.
- از نگهداری داده تکراری که از History یا ERP قابل بازیابی است خودداری می‌شود، مگر اینکه بازیابی مجدد ناامن یا غیرممکن باشد.
- تراکنش‌های SQL کوتاه هستند؛ فراخوانی LLM، ERP، Elasticsearch یا پردازش طولانی داخل تراکنش SQL انجام نمی‌شود.
- فیلدهای پرتکرار جست‌وجو مانند task_id، conversation_id، company_id، status و version ساختاریافته و در صورت نیاز Index می‌شوند؛ محتوای JSON بزرگ مبنای Indexگذاری عمومی قرار نمی‌گیرد.
- Redis در MVP منبع حقیقت Task State نیست و برای این بخش الزام معماری ندارد. اگر Benchmark بعدی نیاز به Cache یا هماهنگ‌کننده موقت را ثابت کرد، به‌صورت لایه اختیاری و بدون تغییر قرارداد Task State اضافه می‌شود.

حد عددی برای اندازه Checkpoint در این مرحله تثبیت نمی‌شود؛ اندازه و زمان پاسخ در Stage 2 با بار واقعی Benchmark خواهد شد. اصل ثابت این است که Task State دفتر وضعیت اجراست، نه آرشیو خروجی ابزارها.

## 16. مرز هویت و Company Context

- `company_id` مرز مالکیت داده در نصب‌هایی است که چند شرکت/مستأجر را پشتیبانی می‌کنند؛ برای جلوگیری از اختلاط History، Memory، Knowledge و State شرکت‌ها استفاده می‌شود.
- `company_id` و `user_id` از هویت معتبر و عضویت تأییدشده ساخته می‌شوند؛ UI، LLM و Tool Plan اجازه تعیین یا بازنویسی آن‌ها را ندارند.
- در هر درخواست، Application یک Context معتبر ایجاد می‌کند و آن را به Repository/Provider می‌دهد. Repository فیلترهای مالکیت را خودش اعمال می‌کند.
- اگر یک کاربر عضو چند شرکت باشد، شرکت فعال باید از Context احراز هویت‌شده و انتخاب معتبر کاربر تعیین شود؛ انتخاب UI به‌تنهایی مجوز دسترسی ایجاد نمی‌کند.
- جدا کردن فیزیکی شرکت‌ها در Index یا Database می‌تواند بعداً یک تصمیم عملیاتی باشد؛ قراردادها نباید به Shared Index یا Dedicated Index وابسته باشند.
- حتی اگر در یک Deployment فقط یک شرکت فعال باشد، حفظ این مرز در قراردادها مانع بازطراحی پرهزینه در آینده و یک لایه دفاعی اضافه است.



## 17. نگاشت قرارداد اجرایی Python در Stage 2

قراردادهای مستقل از Storage در Package زیر پیاده‌سازی می‌شوند:

- `data_contracts.models`: مدل‌های immutable و مستقل از SDK/ORM
- `data_contracts.repositories`: Protocolهای Repository
- `data_contracts.errors`: خطاهای پایدار Repository

### 17.1 قرارداد دسترسی

تمام عملیات Repositoryهای State باید `AccessContext` معتبر دریافت کنند. این Context شامل `company_id` و `user_id` است و فقط توسط Application ساخته می‌شود. Adapter موظف است هر دو مقدار را در شرط Query اعمال کند؛ بارگذاری رکورد با شناسه و بررسی مالکیت پس از دریافت کافی نیست.

### 17.2 کنترل هم‌زمانی

- ایجاد State با `version=1` انجام می‌شود.
- هر Update باید `expected_version` دریافت کند.
- مقدار نسخه رکورد ورودی باید دقیقاً `expected_version + 1` باشد.
- Update فقط در صورت تطابق هم‌زمان شناسه، company_id، user_id و نسخه انجام می‌شود.
- اگر رکورد در محدوده دسترسی وجود نداشته باشد، `RepositoryNotFoundError` و اگر نسخه تغییر کرده یا کلید تکراری باشد، `RepositoryConflictError` صادر می‌شود.
- Adapter نباید Conflict را با خواندن مجدد و overwrite خودکار حل کند؛ تصمیم Retry متعلق به Application است.

### 17.3 Clarification و Approval

- در هر Conversation حداکثر یک Clarification با وضعیت pending مجاز است.
- Resolve کردن Clarification فقط با وضعیت pending و expected_version جاری ممکن است؛ پاسخ باید به message_id پیام کاربر ارجاع دهد.
- Approval به snapshot دقیق Plan متصل است و `plan_hash` آن پس از ایجاد تغییر نمی‌کند.
- تصمیم Approval فقط approve یا reject است؛ فقط رکورد pending قابل Resolve است.
- هر دو جریان با Compare-and-Swap اجرا می‌شوند تا پاسخ تکراری یا هم‌زمان نتواند وضعیت را بازنویسی کند.

### 17.4 مرز SQL State

SQL Server فقط metadata قابل جست‌وجو، وضعیت، نسخه و JSON محدود State را نگه می‌دارد. متن کامل Message، محتوای کامل History، خروجی حجیم Tool و پاسخ نهایی در این مخزن قرار نمی‌گیرند. هر فراخوانی Repository یک تراکنش کوتاه مستقل است؛ هیچ فراخوانی LLM، ERP یا Elasticsearch داخل تراکنش SQL انجام نمی‌شود.

### 17.5 خطاهای پایدار

خطاهای Repository به این دسته‌ها محدود می‌شوند:
- `RepositoryConflictError`: کلید تکراری یا نسخه منقضی
- `RepositoryNotFoundError`: رکورد در محدوده مالکیت پیدا نشد
- `RepositoryValidationError`: ورودی با قرارداد داده سازگار نیست
- `RepositoryError`: خطای عمومی Persistence

جزئیات خام Driver و Connection در خطای عمومی یا پاسخ UI افشا نمی‌شوند.


## 18. پیاده‌سازی Adapterهای SQL Server در Stage 2

پیاده‌سازی فعلی در مسیر `storage/sql_server` قرار دارد:

| Adapter | قرارداد |
|---|---|
| `SqlServerConversationStateRepository` | `ConversationStateRepository` |
| `SqlServerTaskStateRepository` | `TaskStateRepository` |
| `SqlServerClarificationRepository` | `ClarificationRepository` |
| `SqlServerApprovalRepository` | `ApprovalRepository` |

- اتصال با Connection Pool مبتنی بر `aioodbc` انجام می‌شود؛ ساخت Pool در Composition Root است.
- Adapterها فقط قراردادهای `data_contracts` را پیاده می‌کنند و SDK/ORM مدل عمومی ندارند.
- فایل `sql/001_data_foundation.sql` جداول و Indexهای State را ایجاد می‌کند.
- Payload JSON فقط snapshot محدود State است؛ ستون‌های شناسه، مالکیت، وضعیت و نسخه برای Query و Compare-and-Swap ساختاریافته‌اند.
- تمام Queryهای خواندن و نوشتن با company_id و user_id محدود می‌شوند.
- زمان‌ها در مدل UTC هستند و پیش از ارسال به ستون‌های datetime2 به UTC بدون timezone تبدیل می‌شوند؛ زمان کامل دارای offset در Payload JSON حفظ می‌شود.
- هر عملیات مستقل در یک تراکنش کوتاه اجرا می‌شود؛ Connection پس از عملیات Read نیز Commit می‌شود تا Transaction باز به Pool برنگردد.
- SQL Server ODBC Driver باید روی میزبان نصب باشد و DSN/Connection String از Configuration محیط تزریق شود؛ Connection String نباید در Repository یا Source Code قرار گیرد.

این مرحله فقط Adapterهای State را پیاده می‌کند. History و User Memory همچنان فقط Port مستقل دارند و Adapter آن‌ها در مرحله بعد با Elasticsearch پیاده‌سازی می‌شود.


### 17.6 تکمیل Portهای History و Memory

- History Port علاوه بر ثبت و بازیابی پیام‌ها، ایجاد، دریافت، فهرست‌کردن، به‌روزرسانی metadata و حذف منطقی Conversation را پوشش می‌دهد.
- تغییر metadata Conversation با expected_version انجام می‌شود تا عنوان یا وضعیت با Update هم‌زمان بازنویسی نشود.
- Messageها append-only هستند؛ Repository عملیات Update یا Delete عمومی برای متن پیام ارائه نمی‌کند.
- Memory Port هر دو عملیات جست‌وجوی معنایی/متنی و فهرست‌کردن Factهای فعال را ارائه می‌دهد؛ شکل Query و موتور جست‌وجو جزئیات Adapter است.
- حذف Memory از طریق قرارداد Repository انجام می‌شود و Adapter موظف است آن را از نتایج Retrieval بعدی خارج کند.

### 17.7 وضعیت پیاده‌سازی Elasticsearch History

- پیاده‌سازی اولیه `ElasticsearchConversationHistoryRepository` در `storage/elasticsearch/history_repository.py` اضافه شده است.
- Indexهای نسخه‌دار Conversation و Message مستقل از Indexهای Memory و Company Knowledge هستند.
- فیلترهای `company_id` و `user_id` در Queryهای خواندن و جست‌وجو اعمال می‌شوند.
- Messageها با عملیات Create و شناسه قطعی مبتنی بر Scope و Idempotency Key ثبت می‌شوند؛ retry یکسان باید همان سند را بازیابی کند.
- Mapping فیلدهای ساختاریافته، metadata غیرقابل جست‌وجوی پیش‌فرض و dense_vector اختیاری را تعریف می‌کند.
- جست‌وجوی lexical پیاده‌سازی شده است. جست‌وجوی semantic/hybrid فقط زمانی قابل استفاده است که embedding provider سازگار به Adapter تزریق شود؛ Adapter در صورت نبود Provider نباید بی‌صدا به lexical تنزل کند.
- تست واحد در `test/test_elasticsearch_history_repository.py` و تست زنده opt-in در `test/integration/test_elasticsearch_history_repository.py` اضافه شده‌اند.
- تست زنده هنوز در محیط توسعه اجرا نشده است؛ تا اجرای آن، این Adapter Production-ready تلقی نمی‌شود.
- محدودیت فعلی: کنترل تعارض `message_id` در برابر دو Idempotency Key متفاوت، پیش از درج بررسی می‌شود؛ برای تضمین اتمیک این قید در رقابت هم‌زمان بین دو کلید، به قید یکتایی/ledger تراکنشی مستقل نیاز است. این موضوع پیش از اعلام تکمیل قرارداد Idempotency باید تعیین تکلیف شود.


## 14. RequestContext و مرز اعتماد

دو Context با مسئولیت‌های متفاوت تعریف می‌شوند:

### AccessContext — قرارداد Data Access
- company_id
- user_id

AccessContext فقط هویت مالک داده را حمل می‌کند. این Context باید توسط لایه احراز هویت/مجوز سمت سرور ساخته شود و تمام Repositoryهای History، Memory و State آن را برای اعمال فیلتر مالکیت دریافت می‌کنند. هیچ Repository نباید company_id یا user_id را از ورودی آزاد کاربر یا خروجی LLM بپذیرد.

### RequestContext — قرارداد Application
- access_context: AccessContext
- correlation_id: شناسه ردیابی درخواست
- domain_id: Domain فعال و پیکربندی‌شده برای نصب

RequestContext در مرز Application ساخته می‌شود و در طول پردازش درخواست به سرویس‌های Application و Orchestrator منتقل می‌شود. domain_id از پیکربندی معتبر نصب می‌آید و نباید توسط UI یا LLM انتخاب یا بازنویسی شود.

Repositoryها فقط AccessContext دریافت می‌کنند؛ وابستگی آن‌ها به correlation_id، domain_id، HTTP، Session یا جزئیات Application ممنوع است. اگر یک Adapter به correlation logging نیاز دارد، باید آن را از لایه instrumentation دریافت کند، نه اینکه قرارداد مالکیت داده را گسترش دهد.

این دو Context مجوز جدید ایجاد نمی‌کنند؛ RequestContext حامل داده‌های معتبر ساخته‌شده پس از Authentication/Authorization است.

## 15. قرارداد دقیق History Retrieval و Idempotency

### 15.1 History Retrieval

ConversationHistoryRepository دو مسیر بازیابی مستقل دارد:

1. get_messages: بازیابی ترتیبی پیام‌های یک Conversation با cursor مبتنی بر sequence_no؛ این مسیر برای بازسازی تاریخچه مکالمه است.
2. search_messages: بازیابی رتبه‌بندی‌شده برای یافتن مکالمات/پیام‌های مرتبط؛ این مسیر برای Conversation Retrieval و Context Assembly است.

ورودی search_messages:
- query: متن جست‌وجو؛ خالی یا whitespace-only رد می‌شود.
- access_context: مالکیت معتبر؛ فیلتر company_id و user_id باید قبل از امتیازدهی/رتبه‌بندی اعمال شود.
- limit: تعداد نتایج؛ باید مثبت و در سقف تنظیم‌شده Adapter باشد.
- mode: lexical / semantic / hybrid؛ پیش‌فرض hybrid.
- conversation_id: فیلتر اختیاری برای محدودکردن جست‌وجو به یک مکالمه متعلق به همان مالک.

خروجی هر نتیجه:
- message: MessageRecord
- score: امتیاز رتبه‌بندی تولیدشده توسط Adapter؛ مقایسه score بین Adapterها یا نسخه‌های مختلف Index تضمین نمی‌شود.
- matched_text: بخش منطبق/توضیح تطبیق، در صورت ارائه Provider.

قواعد:
- نتایج فقط شامل پیام‌های مجاز متعلق به همان company_id و user_id هستند.
- فیلتر مالکیت باید در Query/Filter خود Elasticsearch اعمال شود، نه پس از دریافت نتایج.
- پیام‌های متعلق به Conversation حذف‌شده یا پیام‌های خارج از سیاست Retention نباید بازیابی شوند.
- جست‌وجوی semantic/hybrid باید از همان ACL و فیلترهای امنیتی جست‌وجوی lexical استفاده کند.
- این API برای بازیابی معنایی مکالمات است و جایگزین get_messages برای بازسازی کامل و مرتب مکالمه نیست.

### 15.2 Idempotency برای append_message

ورودی:
- MessageRecord
- AccessContext
- idempotency_key غیرخالی و پایدار برای همان عملیات منطقی

محدوده یکتایی کلید:
(company_id, user_id, conversation_id, idempotency_key)

رفتار:
- اولین درخواست معتبر، پیام را append کرده و MessageRecord ذخیره‌شده را برمی‌گرداند.
- تکرار همان کلید با همان message_id و payload تغییرناپذیر یکسان، همان MessageRecord قبلی را برمی‌گرداند و سند جدید ایجاد نمی‌کند.
- تکرار همان کلید با message_id یا payload متفاوت، RepositoryConflictError می‌دهد.
- استفاده از message_id موجود با idempotency_key متفاوت، RepositoryConflictError می‌دهد.
- درخواست با مالکیت ناسازگار، پیش از هر دسترسی/نوشتن به مخزن با RepositoryValidationError رد می‌شود.
- Message پس از ثبت append-only است؛ idempotent retry مجوز ویرایش پیام نیست.

### 15.3 Idempotency برای upsert_user_memory

ورودی:
- MemoryRecord
- AccessContext
- idempotency_key غیرخالی و پایدار

رفتار:
- اولین درخواست معتبر، رکورد حافظه را ثبت/به‌روزرسانی کرده و رکورد ذخیره‌شده را برمی‌گرداند.
- تکرار همان کلید با همان memory_id و payload یکسان، همان رکورد را برمی‌گرداند.
- استفاده مجدد از کلید با payload یا memory_id متفاوت، RepositoryConflictError می‌دهد.
- upsert بر اساس normalized_key و سیاست supersede کردن Factهای قبلی، یک عملیات معنایی جدا از Idempotency است و نباید با retry یک درخواست اشتباه گرفته شود.

### 15.4 خطاهای قراردادی

- RepositoryValidationError: ورودی ناقص/نامعتبر، کلید خالی یا عدم تطابق مالکیت.
- RepositoryConflictError: کلید Idempotency با payload متفاوت، شناسه تکراری ناسازگار یا تعارض نسخه.
- RepositoryNotFoundError: فقط در عملیاتی که قرارداد آن صراحتاً نبود رکورد را خطا می‌داند؛ Get معمولی برای رکورد ناموجود None برمی‌گرداند.
