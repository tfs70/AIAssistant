# جریان‌های اصلی سیستم

نسخه: 0.1.0  
وضعیت: پیش‌نویس

## 1. چرخه کامل درخواست عادی

```mermaid
sequenceDiagram
    actor U as User
    participant UI
    participant CM as Conversation Manager
    participant CTX as Context & Memory
    participant OR as Orchestrator
    participant REG as Tool Registry
    participant LLM
    participant VAL as Plan Validator
    participant EX as Executor
    participant PR as Provider
    participant RESP as Response Composer

    U->>UI: پیام کاربر
    UI->>CM: SendMessage
    CM->>CM: Load/Create Conversation
    CM->>CTX: Load history, state, memory
    CTX-->>CM: Structured Context
    CM->>OR: HandleTurn
    OR->>REG: Retrieve candidate tools
    REG-->>OR: Candidate ToolDefinitions
    OR->>LLM: Context + candidates + output contract
    LLM-->>OR: Structured Plan
    OR->>VAL: Validate Plan
    VAL-->>OR: Validated Plan
    OR->>EX: Execute
    EX->>PR: Invoke tool(s)
    PR-->>EX: Provider results
    EX-->>OR: ExecutionResults
    OR->>RESP: Results + sources
    RESP-->>CM: AssistantResponse
    CM->>CM: Persist messages and state
    CM-->>UI: AssistantResponse
    UI-->>U: Display response
```

قواعد:
- اگر درخواست فقط دانشی باشد، Orchestrator می‌تواند مسیر RAG را انتخاب کند و نیازی به Tool ERP ندارد.
- اگر داده زنده ERP یا Ticketing لازم باشد، از Provider عملیاتی استفاده می‌شود.
- اگر هیچ Tool یا منبع مناسبی وجود ندارد، سیستم باید شفاف اعلام کند؛ نباید Tool مشابه اما نامرتبط را حدس بزند.
- پاسخ نهایی فقط بر اساس خروجی واقعی Providerها و منابع قابل استناد ساخته می‌شود.

## 2. چرخه Clarification

```mermaid
sequenceDiagram
    actor U as User
    participant CM as Conversation Manager
    participant OR as Orchestrator
    participant LLM
    participant ST as State Repository

    U->>CM: درخواست ناقص/مبهم
    CM->>ST: Load State
    CM->>OR: Request + existing slots
    OR->>LLM: Analyze intent and required slots
    LLM-->>OR: ClarificationRequest
    OR-->>CM: clarification_required
    CM->>ST: Save pending state and slots
    CM-->>U: Ask focused question
    U->>CM: Answer clarification
    CM->>ST: Load pending state
    CM->>CM: Merge answer into existing slots
    CM->>OR: Resume with accumulated context
    OR->>LLM: Re-plan or complete missing slots
```

قواعد:
1. پاسخ سؤال تکمیلی با Conversation و Turn قبلی مرتبط است.
2. اطلاعات قبلی پاک نمی‌شود.
3. تا وقتی Slot ضروری تکمیل نشده، هیچ Action وابسته‌ای اجرا نمی‌شود.
4. اگر پاسخ کاربر همچنان مبهم بود، سؤال دقیق‌تری پرسیده می‌شود.
5. اگر کاربر موضوع را عوض کرد، State قبلی باید حفظ یا صریحاً لغو/تعلیق شود؛ نباید بی‌صدا روی درخواست جدید اعمال شود.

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
    participant ST as State Store
    participant UI
    participant EX as Executor
    participant P as Provider

    OR->>VAL: Validated plan with side-effect actions
    VAL-->>OR: Approval required
    OR->>ST: Save exact plan, arguments, hash, expiry
    OR-->>UI: confirmation_required + preview
    UI-->>U: Show exact operation preview
    U->>UI: Approve / Reject
    UI->>ST: Submit approval_id + decision
    ST-->>OR: Verify pending approval and plan hash
    alt Approved and unchanged
        OR->>EX: Execute approved action
        EX->>P: Invoke operation
        P-->>EX: Result
        EX-->>OR: ExecutionResult
    else Rejected, expired or changed
        OR-->>UI: Do not execute
    end
```

قواعد:
- تأیید باید برای عملیات مشخص، با Preview قابل فهم باشد.
- Plan و Arguments پس از تأیید نباید تغییر کنند.
- تأیید منقضی یا تکراری نباید دوباره اجرا شود.
- Reject باعث لغو عملیات معلق می‌شود.
- برای Create Ticket، Preview باید حداقل عنوان، شرح، دسته‌بندی و فیلدهای اجباری واقعی سیستم را نشان دهد.
- ابزارهای صرفاً Read به‌طور پیش‌فرض Confirmation نمی‌خواهند؛ سیاست نهایی بر اساس ToolDefinition است.

## 5. Ticketing MCP و RAG دوره‌ای

### عملیات زنده
- Search/Read/History از Ticketing MCP
- Create/Comment/Update فقط با ابزار واقعی و سیاست تأیید مناسب
- نتیجه و وضعیت لحظه‌ای از Provider برمی‌گردد

### همگام‌سازی دانشی
- Job جداگانه Ticketهای انتخاب‌شده را دریافت می‌کند.
- تیکت‌های بسته‌شده یا تأییدشده برای Knowledge انتخاب می‌شوند.
- محتوای حساس و Metadata دسترسی حفظ می‌شود.
- Update/Delete در سیستم Ticketing باید در Index منعکس شود.
- پاسخ دانشی از RAG باید منبع و تاریخ/نسخه تیکت را نمایش دهد.
- RAG منبع حقیقت وضعیت فعلی Ticket نیست.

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
  -> PARTIALLY_FAILED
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
