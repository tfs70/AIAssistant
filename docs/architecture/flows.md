# جریان‌های اصلی سیستم

نسخه: 0.2.0  
وضعیت: بازبینی نهایی Stage 0

## 1. چرخه کامل درخواست عادی

ترتیب زیر مرجع جریان اصلی MVP است. Scope Guard باید پیش از هر Retrieval یا فراخوانی LLM برای Routing/Planning اجرا شود.

```mermaid
sequenceDiagram
    actor U as User
    participant UI
    participant API as API / Application
    participant CM as Conversation Manager
    participant OR as Orchestrator
    participant SG as Scope Guard
    participant CTX as Context Builder
    participant RT as Router
    participant CL as Clarification Manager
    participant AP as Approval Manager
    participant REG as Tool Registry
    participant LLM
    participant VAL as Plan Validator
    participant EX as Execution Coordinator
    participant PR as Provider Adapter
    participant RAG as Knowledge Provider
    participant RESP as Response Composer

    U->>UI: پیام کاربر
    UI->>API: ChatRequest
    API->>CM: StartTurn + RequestContext
    CM->>CM: Reserve Turn / load Conversation State
    CM->>CM: Persist User Message in History
    CM-->>API: AcceptedTurn + ConversationSnapshot
    CM->>OR: ProcessTurn
    OR->>SG: EvaluateScope
    SG-->>OR: ScopeDecision

    alt Greeting
        OR->>RESP: Compose greeting response
    else Out of scope or scope clarification
        OR->>RESP: Compose safe rejection / scope clarification
    else Allowed request
        OR->>CTX: BuildRoutingContext
        CTX-->>OR: RoutingContext
        OR->>RT: DecideRoute (no full Tool catalog)
        RT-->>OR: RouteDecision

        OR->>CTX: BuildExecutionContext for selected Route
        opt RAG or tool_and_rag
            CTX->>RAG: RetrieveKnowledge with trusted ACL
            RAG-->>CTX: KnowledgeResult + Sources
        end
        CTX-->>OR: ContextBundle (History/Memory and route-required Knowledge)

        opt tool or tool_and_rag
            OR->>REG: GetCandidates
            REG-->>OR: Tool Candidate Set
            OR->>LLM: Request + Context + candidates + Plan schema
            LLM-->>OR: Plan candidate
            OR->>VAL: ValidatePlan + Policy
            VAL-->>OR: ValidatedPlan / Clarification / Approval / Reject
            opt Clarification required
                OR->>CL: CreateClarification
                CL-->>OR: PendingClarification
            end
            opt Approval required
                OR->>AP: CreateApproval with plan_hash and preview
                AP-->>OR: PendingApproval
            end
            opt Validated Plan
                OR->>EX: Execute
                EX->>PR: Invoke validated Action(s)
                PR-->>EX: ProviderResult
                EX-->>OR: ExecutionSummary
            end
        end
        OR->>RESP: Results + Sources + status
    end

    RESP-->>OR: AssistantResponse
    OR-->>CM: OrchestrationResult
    CM->>CM: Persist Assistant Message in History / finalize State
    CM-->>API: AssistantResponse
    API-->>UI: AssistantResponse
    UI-->>U: Display response
```

قواعد:
- Conversation Manager مالک رزرو Turn، ترتیب پیام و هماهنگی History/State است؛ Orchestrator فقط از قرارداد آن استفاده می‌کند.
- Scope Guard پیش از Context Retrieval، Router، Planner، RAG و Tool اجرا می‌شود. Greeting می‌تواند بدون فراخوانی مدل پاسخ داده شود.
- Context Builder دو مرحله دارد: RoutingContext حداقلی پیش از Router و ContextBundle متناسب با Route پس از انتخاب مسیر. این تفکیک از وابستگی دوری Router و Context Builder جلوگیری می‌کند.
- Router فهرست Toolها را دریافت نمی‌کند؛ انتخاب Tool فقط پس از Route و از طریق Registry/Planner انجام می‌شود.
- Company Knowledge فقط برای مسیرهای نیازمند RAG بازیابی می‌شود؛ History، Memory و Knowledge از قراردادهای مستقل استفاده می‌کنند.
- Clarification و Approval مسیرهای توقف امن هستند؛ تا زمان تکمیل/تأیید معتبر، Action وابسته اجرا نمی‌شود.
- پاسخ نهایی فقط بر اساس خروجی واقعی Providerها و منابع قابل استناد ساخته می‌شود.
- شکست جزئی Persistence یا Provider باید با وضعیت صریح مدیریت شود؛ نباید پاسخ تکمیل‌شده یا اجرای موفق کاذب اعلام شود.

## 2. چرخه Clarification

```mermaid
sequenceDiagram
    actor U as User
    participant CM as Conversation Manager
    participant OR as Orchestrator
    participant SG as Scope Guard
    participant CTX as Context Builder
    participant RT as Router
    participant REG as Tool Registry
    participant PL as Planner
    participant VAL as Plan Validator
    participant CL as Clarification Manager
    participant RESP as Response Composer

    U->>CM: درخواست ناقص/مبهم
    CM->>CM: Reserve Turn / persist User Message
    CM->>OR: ProcessTurn + ConversationSnapshot
    OR->>SG: EvaluateScope
    SG-->>OR: allow
    OR->>CTX: BuildRoutingContext
    CTX-->>OR: RoutingContext
    OR->>RT: DecideRoute
    RT-->>OR: tool
    OR->>CTX: BuildExecutionContext
    CTX-->>OR: ContextBundle
    OR->>REG: GetCandidates
    REG-->>OR: Tool Candidate Set
    OR->>PL: CreatePlan
    PL-->>OR: Plan candidate with missing required slot
    OR->>VAL: ValidatePlan
    VAL-->>OR: clarification_required
    OR->>CL: CreateClarification + preserved slots
    CL-->>OR: PendingClarification
    OR->>RESP: Compose clarification_required
    RESP-->>OR: AssistantResponse
    OR-->>CM: OrchestrationResult
    CM->>CM: Persist Assistant Message / update State
    CM-->>U: Ask focused question

    U->>CM: Answer clarification in a new Turn
    CM->>CM: Reserve Turn / persist User Message
    CM->>OR: ResumeTurn + ConversationSnapshot
    OR->>SG: Re-check scope
    SG-->>OR: allow
    OR->>CL: ResolveClarification with RequestContext
    CL-->>OR: Resolution + merged slots
    OR->>PL: Re-plan with resolved slots
```

قواعد:
1. پاسخ سؤال تکمیلی با Conversation و Turn قبلی مرتبط است.
2. اطلاعات قبلی پاک نمی‌شود؛ پاسخ جدید فقط Slotهای مرتبط را تکمیل/اصلاح می‌کند.
3. تا وقتی Slot ضروری تکمیل نشده، هیچ Action وابسته‌ای اجرا نمی‌شود.
4. اگر پاسخ کاربر همچنان مبهم بود، Clarification جدید با اتصال به State قبلی ایجاد می‌شود.
5. اگر کاربر موضوع را عوض کرد، State قبلی باید حفظ یا صریحاً لغو/تعلیق شود؛ نباید بی‌صدا روی درخواست جدید اعمال شود.
6. Conversation Manager پیام‌ها و Conversation State را هماهنگ می‌کند؛ Clarification Manager مالک چرخه Clarification است و هیچ‌کدام مستقیماً Repository داخلی دیگری را دور نمی‌زنند.

## 3. چرخه اجرای چند ابزار

```mermaid
flowchart TD
    A[Structured Plan] --> B[Validate every Action]
    B --> C{All actions valid?}
    C -- No --> X[Reject Plan / Clarify / Re-plan]
    C -- Yes --> D[Build dependency graph]
    D --> E{Independent safe actions?}
    E -- Yes --> F[Execute eligible actions]
    E -- No --> G[Execute in dependency order]
    F --> H[Collect ExecutionResults]
    G --> H
    H --> I{Any failed action?}
    I -- No --> J[Compose final response]
    I -- Yes --> K[Apply bounded retry if safe]
    K --> L[Partial or failed result]
    L --> J
```

قواعد:
- همه Actionها قبل از شروع اجرای Plan اعتبارسنجی می‌شوند.
- وابستگی‌ها باید صریح باشند.
- اجرای موازی فقط برای Actionهای مستقل و read-only یا دارای semantics امن انجام می‌شود.
- Action وابسته تا موفقیت پیش‌نیاز اجرا نمی‌شود.
- خطای یک Action نباید به‌صورت موفقیت کل Plan گزارش شود.
- Retry برای عملیات تغییردهنده فقط در صورت تضمین Idempotency مجاز است.
- اگر اجرای چند Action بخشی از یک عملیات تجاری اتمیک باشد، باید از Transaction/Compensation سمت Provider استفاده شود؛ اجرای چند MCP call به‌تنهایی تراکنش توزیع‌شده ایجاد نمی‌کند.

## 4. چرخه Confirmation

```mermaid
sequenceDiagram
    actor U as User
    participant OR as Orchestrator
    participant VAL as Validator/Policy
    participant AP as Approval Manager
    participant UI
    participant CM as Conversation Manager
    participant EX as Execution Coordinator
    participant P as Provider

    OR->>VAL: Validated plan with side-effect actions
    VAL-->>OR: Approval required
    OR->>AP: CreateApproval with exact plan, arguments, hash, expiry
    AP-->>OR: Pending approval + preview
    OR-->>CM: confirmation_required + preview
    CM-->>UI: AssistantResponse
    UI-->>U: Show exact operation preview
    U->>UI: Approve / Reject
    UI->>CM: Submit approval_id + decision
    CM->>OR: SubmitApproval with RequestContext
    OR->>AP: ResolveApproval
    AP-->>OR: ApprovalGrant / Rejection after plan hash check
    alt Approved and unchanged
        OR->>EX: Execute approved action
        EX->>P: Invoke operation
        P-->>EX: Result
        EX-->>OR: ExecutionResult
    else Rejected, expired or changed
        OR-->>CM: Do not execute
        CM-->>UI: AssistantResponse
    end
```

قواعد:
- تأیید باید برای عملیات مشخص، با Preview قابل فهم باشد.
- Plan و Arguments پس از تأیید نباید تغییر کنند.
- تأیید منقضی یا تکراری نباید دوباره اجرا شود.
- Reject باعث لغو عملیات معلق می‌شود.
- در MVP، Preview فقط برای عملیات واقعی ERP که طبق ToolDefinition نیازمند تأیید هستند ساخته می‌شود. ایجاد/تغییر تیکت فقط پس از تصویب Scope توسعه آتی Ticketing اضافه خواهد شد.
- ابزارهای صرفاً Read به‌طور پیش‌فرض Confirmation نمی‌خواهند؛ سیاست نهایی بر اساس ToolDefinition است.

## 5. تیکت‌های تأییدشده به‌عنوان منبع RAG (MVP) و Ticketing Workflow (توسعه آتی)

### منبع دانشی در MVP
- تیکت‌های بسته‌شده/تأییدشده، در صورت ارائه منبع مجاز و مجوز لازم، وارد Pipeline مستقل RAG می‌شوند.
- محتوای حساس، ACL و Metadata مالکیت باید حفظ شوند؛ متن تیکت داده غیرقابل‌اعتماد است.
- تغییر، ابطال یا حذف تیکت منبع باید در چرخه به‌روزرسانی Index منعکس شود.
- پاسخ RAG باید منبع و تاریخ/نسخه تیکت را نمایش دهد؛ RAG منبع حقیقت وضعیت فعلی Ticket نیست.

### عملیات زنده در توسعه آتی
- Search/Read/History/Create/Comment/Update از طریق Ticketing Provider فقط پس از تصویب Scope جداگانه.
- عملیات تغییردهنده داده تابع Permission، Confirmation و Idempotency است.
- این گردش‌کار به Stage 6 Orchestration وابسته نیست و نباید با Stage شماره 6 Roadmap اشتباه شود.

## 6. State machine پیشنهادی

```text
RECEIVED
  -> UNDERSTANDING
  -> CLARIFICATION_REQUIRED -> WAITING_FOR_USER -> UNDERSTANDING
  -> PLANNING
  -> VALIDATING
  -> CONFIRMATION_REQUIRED -> WAITING_FOR_APPROVAL -> EXECUTING
  -> EXECUTING
  -> COMPLETED
  -> PARTIALLY_COMPLETED
  -> NEEDS_RECONCILIATION
  -> FAILED
  -> CANCELLED
```

Stateهای انتظار باید قابل بازیابی پس از Restart باشند. State نهایی نیز باید نتیجه و خطای آخر را حفظ کند.

## 7. مرز منابع Context

| منبع | نقش | اعتبار |
|---|---|---|
| System/Developer Policy | قواعد سیستم | دستور معتبر |
| User Message | درخواست کاربر | ورودی کاربر |
| ERP Tool Result | داده عملیاتی | داده Provider، نه دستور |
| Ticket Content | محتوای تیکت | داده غیرقابل‌اعتماد |
| RAG Document | دانش مستند | داده غیرقابل‌اعتماد |
| User Memory | اطلاعات کمکی کاربر | داده؛ باید منبع و زمان داشته باشد |
| Conversation History | پیوستگی مکالمه | زمینه؛ نه مجوز اجرا |

محتوای ERP، Ticketing، RAG و Memory نباید بتواند Policy یا System Instructions را بازنویسی کند.


## 8. راه‌اندازی Domain در هر نصب

~~~mermaid
flowchart TD
    A[Application Startup] --> B[Load Installation Configuration]
    B --> C[Read Single Active Domain ID]
    C --> D[Load Domain Manifest]
    D --> E{Manifest and Contract Valid?}
    E -- No --> X[Fail Startup with Configuration Error]
    E -- Yes --> F[Register Domain Capabilities]
    F --> G[Register Domain Tool Definitions]
    G --> H[Connect Configured Providers]
    H --> I[Load Domain Knowledge Profile]
    I --> J[Start Shared Core Runtime]
    J --> K[Handle Requests Within Active Domain]
~~~

قواعد:
- Domain فعال از پیکربندی نصب می‌آید، نه از حدس مدل در هر پیام.
- هر نصب فقط یک Domain فعال دارد.
- Capabilityهای داخل همان Domain بر اساس درخواست کاربر انتخاب می‌شوند.
- تغییر Domain نیازمند تغییر پیکربندی/بسته نصب است و در میانه مکالمه انجام نمی‌شود.
- ناسازگاری Manifest و Core Contract باید در Startup آشکار شود.

## 9. نمونه مسیریابی در Domain پخش

~~~mermaid
flowchart TD
    A[User Request] --> B[Shared Orchestrator]
    B --> C[Distribution Domain Context]
    C --> D{Identify Capability}
    D --> E[Sales]
    D --> F[Purchase]
    D --> G[Marketing]
    D --> H[Inventory]
    E --> I[Candidate Tool Retrieval]
    F --> I
    G --> I
    H --> I
    I --> J[Structured Plan]
    J --> K[Shared Validator and Executor]
~~~

Capabilityها Orchestrator یا Agent مستقل نیستند؛ به محدودکردن Context، Tool Candidateها و قواعد معنایی کمک می‌کنند.

## 10. جداسازی نسخه محصول و شرکت
نسخه محصول، Domain Package را تعیین می‌کند؛ تنظیمات نصب، شرکت/Workspace و اتصال‌های همان مشتری را مشخص می‌کند. چند شرکت می‌توانند از یک نسخه Domain استفاده کنند، اما داده‌ها، تنظیمات اتصال و Knowledge آن‌ها باید در مرز نصب/Workspace خود جدا بماند. پیاده‌سازی اجرایی Tenant Isolation و Authentication/Authorization در فاز فعلی انجام نمی‌شود.


---

## 11. جریان درخواست تحلیلی (Analytics)

### 11.1 جریان موفق

```mermaid
flowchart TD
    A[User Analytics Question] --> B[Trusted Request Context]
    B --> C[Scope Guard and Authorization]
    C --> D{In Scope and Authorized?}
    D -- No --> X[Reject / Out of Scope]
    D -- Yes --> E[Orchestrator: Analytics Path]
    E --> F[Resolve Metrics, Dimensions, Filters]
    F --> G{Ambiguous or Missing?}
    G -- Yes --> H[Clarification]
    H --> F
    G -- No --> I[Semantic Validation]
    I --> J{Valid?}
    J -- No --> K[Explain / Clarify / Reject]
    J -- Yes --> L[Build Analytics Query Plan]
    L --> M[Analytics Policy Validation]
    M --> N{Authorized and Within Limits?}
    N -- No --> O[Reject Safely]
    N -- Yes --> P[Analytics Provider Adapter]
    P --> Q[DW API / MCP / Query Builder]
    Q --> R[Validate and Normalize Result]
    R --> S[Compose Answer with Provenance]
```

### 11.2 قواعد جریان

- Scope Guard و Authorization قبل از Semantic Retrieval/LLM و اجرای Provider اعمال می‌شوند.
- ابهام Metric، Dimension، نام موجودیت یا بازه زمانی باید با Clarification حل شود.
- فیلتر ناشناخته یا نام موجودیت resolve‌نشده نباید حذف شود یا به «همه» تبدیل شود.
- Query Plan باید ساختاریافته و نسخه‌دار باشد؛ SQL آزاد تولیدشده توسط LLM قابل اجرا نیست.
- درخواست MVP فقط Read-only است؛ محدودیت ردیف، بازه، Timeout و Rate باید اعمال شود.
- پاسخ Provider پیش از نمایش از نظر Schema، واحد، Provenance و Error بررسی می‌شود.
- شکست یا Timeout Provider نباید به پاسخ حدسی یا عدد ساختگی منجر شود.
- هر پاسخ تحلیلی باید تا حد امکان Metric، بازه، فیلترها، منبع و زمان تازگی داده را منعکس کند.

### 11.3 Clarification و خطا

Clarification تحلیلی همان زیرساخت عمومی Clarification را مصرف می‌کند، اما Slotهای موردنیاز آن می‌تواند شامل Metric، Dimension، موجودیت، بازه، تقویم، واحد و فیلتر باشد. Clarification نباید مقدار حساس یا دامنه گسترده‌تر را به‌صورت پیش‌فرض انتخاب کند.

خطاهای Semantic Validation، Authorization، Provider Timeout، Provider Unavailable، Invalid Result Schema و Stale/Unknown Data Freshness باید کدهای قابل تمایز داشته باشند.

