# نقشه مهاجرت از کد فعلی

نسخه: 0.3.0  
وضعیت: هم‌راستا با Roadmap بازنگری‌شده؛ تأیید رسمی Stage 0 و ذی‌نفعان باقی است

## 1. قواعد مهاجرت

- بازنویسی یک‌باره انجام نمی‌شود.
- ساختار مقصد به‌تدریج ایجاد می‌شود.
- تا وقتی Adapter و تست جایگزین آماده نشده، مسیر فعلی حذف نمی‌شود.
- هر تغییر باید تست واحد یا Integration مستقل داشته باشد.
- تست‌های Live از تست‌های پیش‌فرض جدا می‌شوند.
- تست مخرب نباید داده واقعی را حذف کند.
- Authentication/Authorization در این مرحله فعال نمی‌شود.
- هیچ تستی بدون اجرای واقعی نباید به‌عنوان پاس‌شده گزارش شود.

## 2. نگاشت فایل‌ها

| فایل فعلی | مسئولیت فعلی/مشاهده‌شده | مقصد پیشنهادی | اقدام |
|---|---|---|---|
| `conversation_module.py` | چرخه فعلی مکالمه و فراخوانی تصمیم/اجرا | `application/conversation/` | تبدیل تدریجی به Conversation Manager؛ ابتدا جداسازی orchestration از persistence |
| `conversation_model.py` | مدل مکالمه | `domain/conversations/` | توسعه Conversation و ConversationState |
| `message_model.py` | مدل پیام | `domain/conversations/` | حفظ و استانداردسازی Message |
| `decision_module.py` | انتخاب مسیر/ابزار و استخراج پارامتر | `application/orchestration/` و `planning/` | تفکیک Understanding، Candidate Retrieval و Planner |
| `context_module.py` | ترکیب تاریخچه، Memory و RAG | `application/context/` | تبدیل خروجی متنی به Context ساختاریافته با Provenance |
| `generator_module.py` | تولید پاسخ | `application/response/` | حفظ؛ ورودی آن باید ExecutionResult و SourceReference باشد |
| `mcp_tool_executor_module.py` | کاتالوگ، تصمیم، Validation و اجرای MCP در یک ماژول | `application/execution/` و `domain/tools/` | تفکیک Registry، Validator، Policy و Executor |
| `tool_module.py` | Wrapper وابسته به MCP | `domain/tools/` + Provider adapter | تبدیل به قرارداد Provider-neutral |
| `mcp_module.py` | مدیریت اتصال و Session MCP | `infrastructure/mcp/erp/` | حفظ lifecycle؛ اصلاح cleanup و مدیریت خطا در فاز مربوط |
| `mcp_client.py` | مسیر جداگانه tool-calling مستقیم | تست/نمونه آزمایشی | خارج‌کردن از مسیر اصلی؛ هیچ فراخوانی مستقیم مدل به MCP مجاز نیست |
| `chat_memory_module.py` | ذخیره JSON تاریخچه | `infrastructure/persistence/` | انتقال تدریجی به Repository تراکنشی |
| `long_memory_module.py` | ذخیره JSON حافظه بلندمدت | `infrastructure/persistence/` | تفکیک User Memory از State و History |
| `mem0_memory_module.py` | آزمایش Mem0 | `infrastructure/memory/` | ارزیابی؛ هنوز جایگزین مسیر فعال فرض نمی‌شود |
| `user_fact_model.py` | مدل Fact کاربر | `domain/memory/` | حفظ و افزودن Provenance/Confidence/Expiry در صورت نیاز |
| `fact_extractor_module.py` | استخراج Fact | `application/memory/` | حفظ با تست کیفیت و قواعد تأیید |
| `embedding_module.py` | Embedding | `infrastructure/rag/embedding/` | حفظ Provider فعلی پشت Interface |
| `rag_module.py` | Parsing/Index/Retrieval | `infrastructure/rag/` | تفکیک Ingestion و Retrieval |
| `ui/streamlit_app.py` | UI مستقیم متصل به ماژول‌ها | `ui/` | حفظ فعلی؛ بعداً مصرف‌کننده API و AssistantResponse شود |
| `api/main.py`, `api/models.py`, `api/routes/chat.py` | فایل‌های فعلاً خالی | `api/` | طراحی بر اساس قراردادها؛ پیاده‌سازی در فاز API/UI |
| `test/*` | تست واحد، Live و دستی در یک مجموعه | `tests/` | دسته‌بندی و ایزوله‌سازی تدریجی |

## 3. ریسک‌ها و اصلاحات پیش از توسعه

1. تست چندکاربره حافظه که فایل‌های JSON واقعی را حذف می‌کند باید به tmp_path یا دیتابیس تستی منتقل شود؛ اجرای فعلی آن روی داده واقعی ایمن نیست.
2. تست‌های Live و وابسته به Ollama/MCP باید از تست‌های سریع واحد جدا شوند.
3. مسیر مستقیم tool-calling در `mcp_client.py` نباید در Runtime اصلی استفاده شود.
4. JSON read-modify-write برای History/Memory با درخواست‌های هم‌زمان ایمن نیست؛ پیش از افزایش concurrency باید Repository تراکنشی جایگزین شود.
5. Context باید منبع و نوع داده را حفظ کند؛ متن خام RAG/تیکت نباید با دستورهای قابل اعتماد ادغام شود.
6. در بررسی قبلی، مقدار پیش‌فرض شبیه JWT در سورس `mcp_module.py` و `mcp_client.py` مشاهده شد. اگر Credential واقعی یا هنوز معتبر است باید خارج از کد مدیریت و در صورت لزوم باطل شود؛ این سند هیچ مقدار محرمانه‌ای را بازنشر نمی‌کند. فعال‌سازی Auth در این فاز انجام نمی‌شود.
7. قراردادهای فعلی MCP برای همه ابزارها output schema مشخصی ارائه نمی‌کردند؛ Adapter داخلی باید خروجی را نرمال‌سازی و اعتبارسنجی کند.

## 4. ترتیب مهاجرت مطابق Roadmap بازنگری‌شده

نقشه فایل‌های بخش 2 مقصد تدریجی را نشان می‌دهد؛ ترتیب اجرای کار باید از Roadmap نه‌مرحله‌ای پروژه پیروی کند. گام‌های قدیمی A تا G نباید به‌عنوان ترتیب مستقل یا جایگزین Roadmap تلقی شوند.

### Stage 0 — Requirements & Architecture
- نهایی‌سازی قراردادهای بین‌ماژولی، Data Foundation و جریان‌ها.
- ثبت مالکیت داده، مرزهای امنیتی و تصمیم‌های زیرساختی.
- Stage 0 مرحله تثبیت نیازمندی‌ها، مرزها و قراردادهاست؛ توسعه‌های موجود باید با تصمیم‌های ثبت‌شده تطبیق داده شوند.
- شروع یا وجود کار اجرایی در Stageهای دیگر به معنی بسته‌شدن Stage 0 یا تأیید خودکار تصمیم‌های باز نیست.

### Stage 1 — Dataset & Evaluation
- حفظ Dataset و Baseline نسخه‌بندی‌شده.
- افزودن سناریوهای ارزیابی معماری و جریان‌های چندنوبتی در کنار تست‌های موجود.
- تغییر Router/Planner فقط در صورت شواهد ارزیابی کل سیستم، نه برای ادامه این مهاجرت.

### Stage 2 — Data & Memory Foundation
- تعریف مدل‌های عمومی و Repository Contracts مستقل.
- پیاده‌سازی SQL Server برای Conversation State، Task State، Clarification و Approval.
- پیاده‌سازی Elasticsearch Adapterهای مستقل برای Conversation History و User Memory.
- حفظ مرز Company/User، idempotency، concurrency و reconciliation.
- Company Knowledge در قرارداد RAG مستقل می‌ماند و جزئیات Ingestion/Retrieval در Stage 3 تکمیل می‌شود.

### Stage 3 — RAG Redesign
- Document Ingestion، Parsing/OCR، Chunking و Metadata/ACL.
- Embedding، Hybrid Retrieval، Reranking و Citation/Evaluation.
- پیاده‌سازی Knowledge Repository/Provider مستقل روی Elasticsearch.

### Stage 4 — Tool Registry & Execution Layer
- Provider-neutral ToolDefinition و Registry.
- ERP MCP Adapter، Plan Validator/Policy و Execution Coordinator.
- Analytics Provider Adapter سمت AI با قرارداد مستقل از پروتکل DW.
- تست جلوگیری از اجرای Tool خارج از Plan معتبر.

### Stage 5 — Semantic Engine & Analytics
- ایجاد Metric/Dimension Registry، اصطلاحات کسب‌وکار، قواعد، تقویم و واحدها.
- Semantic Validation و تولید Analytics Query Plan مستقل از SQL و Provider.
- اتصال End-to-End به Analytics Provider و ارزیابی صحت نتایج با سناریوهای مرجع مورد توافق Product/DW.

### Stage 6 — Orchestration & Workflow Completion
- اتصال Scope Guard، Context Builder، Router و Planner به مسیرهای ERP، RAG، History/Memory و Analytics.
- تکمیل Clarification، Approval، اجرای چندمرحله‌ای، خطا و نتیجه جزئی.
- Orchestration باید از قرارداد Providerها استفاده کند و به جزئیات داخلی آن‌ها وابسته نشود.

### Stage 7 — UI & API
- انتقال UI به مصرف‌کننده API و AssistantResponse.
- وضعیت پردازش، Clarification، Confirmation، جدول‌ها، منابع و وضعیت Ticket.

### Stage 8 — Production Readiness
- Authentication/Authorization واقعی، تست امنیت و نشت داده.
- Load test، Observability، Monitoring و بهبود مستمر.

## 5. معیار تکمیل هر PR

هر PR باید شامل:
- هدف و دلیل تغییر
- فایل‌های تغییرکرده
- قرارداد یا رفتار تغییرکرده
- تست‌های اضافه‌شده
- فرمان اجرای تست
- نتیجه واقعی تست
- ریسک و روش بازگشت

هیچ تغییر ساختاری بزرگ در یک PR واحد ادغام نشود.


## 6. ملاحظات مهاجرت به پلتفرم چندحوزه‌ای

مهاجرت ابتدا برای Domain فعلی پخش انجام می‌شود؛ اما قراردادها از ابتدا Domain-neutral طراحی می‌شوند.

### گام F — استخراج Domain Package پخش
- تعریف DomainManifest برای distribution
- تعریف Capabilityهای اولیه: Sales، Purchase، Marketing، Inventory و سایر موارد پس از فهرست‌برداری
- انتقال واژگان، قواعد، Prompt Fragments، Tool Definitions و Workflowهای تخصصی از Core به Domain Package
- نگاشت ابزارهای ERP MCP فعلی به Capabilityهای پخش
- تیکت‌های تأییدشده می‌توانند از طریق منبع مجاز به RAG وارد شوند؛ اتصال کامل Ticketing برای ایجاد/مدیریت تیکت در MVP نیست.
- تعریف Knowledge Profile و Evaluation Dataset پخش

### گام G — اثبات قابلیت تعویض حوزه
- ساخت Domain Package نمونه دوم (مثلاً Insurance) در حد قرارداد و Fixtureهای تست، بدون نیاز به اتصال واقعی بیمه در این فاز
- تست بارگذاری هر Domain در نصب مجزا
- تست اینکه Core برای Domain جدید نیازمند شرط hard-coded یا تغییر منطق نیست
- تست ردکردن Tool/Plan متعلق به Domain ناسازگار
- تست اینکه درخواست خارج از Capabilityهای Domain فعال به ابزار مشابه حوزه دیگر منحرف نمی‌شود

### اصول مهم
- در یک نصب، Domainهای متعدد با هم فعال نمی‌شوند.
- Capabilityهای متعدد درون Domain فعال مجازند.
- Domain Package نباید منطق تراکنشی Conversation/Planning/Execution را کپی کند.
- Provider Adapter نباید قواعد تخصصی کسب‌وکار را در خود پنهان کند.
- هر Domain باید Evaluation Dataset مستقل داشته باشد؛ موفقیت در ارزیابی پخش تضمین‌کننده کیفیت در بیمه نیست.


---

## 7. اصلاح Roadmap و ترتیب مهاجرت (جایگزین ترتیب مرحله‌ای قدیمی)

این بخش بر جدول‌ها و ترتیب‌های قبلی مهاجرت اولویت دارد. Roadmap بازنگری‌شده مرجع در [Revised Architecture & Scope](./revised-architecture-and-scope.md) نگهداری می‌شود.

| Stage | عنوان | خروجی/وابستگی |
|---|---|---|
| 0 | Architecture & Requirements Alignment | توافق محدوده، معماری، مرز DW، قراردادها و RACI |
| 1 | End-to-End Evaluation Foundation | Dataset و معیارهای ERP، Analytics، RAG، Memory، Clarification و Security |
| 2 | Data & Memory Foundation | SQL State Adapters و ES History/Memory با تست واقعی و Isolation |
| 3 | RAG & Company Knowledge | Ingestion، ACL، Retrieval، Provenance و Evaluation |
| 4 | Tool & Integration Framework | Tool Registry/Execution، ERP Adapter، Generic Connector و Analytics Provider Adapter |
| 5 | Semantic Engine & Analytics | Metric/Dimension Registry، Validation، Query Plan و Analytics E2E |
| 6 | Orchestration & Workflow Completion | هماهنگی ERP/RAG/Memory/Analytics و Clarification/Approval |
| 7 | API, Chatbot & Administration | API، UI محصولی، جدول/نمودار پایه و Admin |
| 8 | Production Readiness | Auth واقعی، سخت‌سازی، Backup/Restore، Observability و Load/Security Test |

### 7.1 موارد صریحاً خارج از MVP

گردش‌کار کامل Ticketing (ایجاد/مدیریت/تغییر وضعیت) خارج از MVP است؛ اما تیکت‌های تأییدشده مطابق سند محصول می‌توانند منبع RAG در Stage 3 باشند.

Data Warehouse و ETL/ELT در هیچ‌یک از Stageهای تیم توسعه AI پیاده‌سازی نمی‌شوند؛ مطابق RACI سند محصول، مسئولیت اصلی آن‌ها با مشاور است. Stage 4 شامل Analytics Provider Adapter سمت AI و Stage 5 شامل Semantic Engine و مسیر تحلیلی است.

### 7.2 قاعده اجرای مرحله‌ای

Stage 1 معیار کیفیت کل سیستم را می‌سازد. Router/Planner فعلی Freeze می‌ماند و فقط اگر Evaluation سرتاسری یک نقص مشخص را اثبات کند، Change Request برای اصلاح آن ثبت می‌شود. انجام Stage 2 یا سایر Stageها به بهینه‌سازی بی‌پایان Router/Planner وابسته نیست.

