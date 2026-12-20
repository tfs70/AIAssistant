/*
    AI Assistant - Stage 2 SQL Server State schema.
    Stores transactional state only; no message bodies, History, or User Memory.
*/

IF OBJECT_ID(N'dbo.ConversationStates', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.ConversationStates
    (
        ConversationId nvarchar(36) NOT NULL,
        CompanyId nvarchar(128) NOT NULL,
        UserId nvarchar(128) NOT NULL,
        DomainId nvarchar(128) NOT NULL,
        Status nvarchar(40) NOT NULL,
        Version int NOT NULL,
        UpdatedAt datetime2(7) NOT NULL,
        PayloadJson nvarchar(max) NOT NULL,
        CONSTRAINT PK_ConversationStates PRIMARY KEY (ConversationId),
        CONSTRAINT CK_ConversationStates_Version CHECK (Version >= 1),
        CONSTRAINT CK_ConversationStates_Status CHECK
            (Status IN (N'idle', N'processing', N'waiting_clarification', N'waiting_approval', N'failed')),
        CONSTRAINT CK_ConversationStates_Json CHECK (ISJSON(PayloadJson) = 1)
    );
    CREATE INDEX IX_ConversationStates_Owner
        ON dbo.ConversationStates (CompanyId, UserId, UpdatedAt DESC);
END;
GO

IF OBJECT_ID(N'dbo.TaskStates', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.TaskStates
    (
        TaskId nvarchar(36) NOT NULL,
        ConversationId nvarchar(36) NOT NULL,
        CompanyId nvarchar(128) NOT NULL,
        UserId nvarchar(128) NOT NULL,
        Status nvarchar(40) NOT NULL,
        Version int NOT NULL,
        UpdatedAt datetime2(7) NOT NULL,
        PayloadJson nvarchar(max) NOT NULL,
        CONSTRAINT PK_TaskStates PRIMARY KEY (TaskId),
        CONSTRAINT CK_TaskStates_Version CHECK (Version >= 1),
        CONSTRAINT CK_TaskStates_Status CHECK
            (Status IN (N'created', N'planning', N'waiting_clarification', N'waiting_approval',
                        N'running', N'partially_completed', N'completed', N'failed', N'cancelled')),
        CONSTRAINT CK_TaskStates_Json CHECK (ISJSON(PayloadJson) = 1)
    );
    CREATE INDEX IX_TaskStates_Owner_Status
        ON dbo.TaskStates (CompanyId, UserId, Status, UpdatedAt DESC);
    CREATE INDEX IX_TaskStates_Conversation
        ON dbo.TaskStates (ConversationId, Status, UpdatedAt DESC);
END;
GO

IF OBJECT_ID(N'dbo.Clarifications', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Clarifications
    (
        ClarificationId nvarchar(36) NOT NULL,
        ConversationId nvarchar(36) NOT NULL,
        CompanyId nvarchar(128) NOT NULL,
        UserId nvarchar(128) NOT NULL,
        Status nvarchar(24) NOT NULL,
        Version int NOT NULL,
        CreatedAt datetime2(7) NOT NULL,
        ExpiresAt datetime2(7) NULL,
        PayloadJson nvarchar(max) NOT NULL,
        CONSTRAINT PK_Clarifications PRIMARY KEY (ClarificationId),
        CONSTRAINT CK_Clarifications_Version CHECK (Version >= 1),
        CONSTRAINT CK_Clarifications_Status CHECK
            (Status IN (N'pending', N'resolved', N'cancelled', N'expired')),
        CONSTRAINT CK_Clarifications_Json CHECK (ISJSON(PayloadJson) = 1)
    );
    CREATE UNIQUE INDEX UX_Clarifications_PendingConversation
        ON dbo.Clarifications (ConversationId)
        WHERE Status = N'pending';
    CREATE INDEX IX_Clarifications_Owner_Status
        ON dbo.Clarifications (CompanyId, UserId, Status, CreatedAt DESC);
END;
GO

IF OBJECT_ID(N'dbo.Approvals', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Approvals
    (
        ApprovalId nvarchar(36) NOT NULL,
        ConversationId nvarchar(36) NOT NULL,
        TaskId nvarchar(36) NOT NULL,
        CompanyId nvarchar(128) NOT NULL,
        UserId nvarchar(128) NOT NULL,
        PlanHash nvarchar(128) NOT NULL,
        Status nvarchar(24) NOT NULL,
        Version int NOT NULL,
        CreatedAt datetime2(7) NOT NULL,
        ExpiresAt datetime2(7) NOT NULL,
        PayloadJson nvarchar(max) NOT NULL,
        CONSTRAINT PK_Approvals PRIMARY KEY (ApprovalId),
        CONSTRAINT CK_Approvals_Version CHECK (Version >= 1),
        CONSTRAINT CK_Approvals_Status CHECK
            (Status IN (N'pending', N'approved', N'rejected', N'cancelled', N'expired')),
        CONSTRAINT CK_Approvals_Json CHECK (ISJSON(PayloadJson) = 1)
    );
    CREATE INDEX IX_Approvals_Owner_Status
        ON dbo.Approvals (CompanyId, UserId, Status, CreatedAt DESC);
    CREATE INDEX IX_Approvals_Task
        ON dbo.Approvals (TaskId, PlanHash);
END;
GO

IF OBJECT_ID(N'dbo.IdempotencyLedger', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.IdempotencyLedger
    (
        CompanyId nvarchar(128) NOT NULL,
        UserId nvarchar(128) NOT NULL,
        ConversationId nvarchar(36) NOT NULL,
        MessageId nvarchar(36) NOT NULL,
        IdempotencyKey nvarchar(256) NOT NULL,
        PayloadHash nvarchar(128) NOT NULL,
        Status nvarchar(16) NOT NULL,
        CreatedAt datetime2(7) NOT NULL,
        UpdatedAt datetime2(7) NOT NULL,
        CONSTRAINT CK_IdempotencyLedger_Status CHECK
            (Status IN (N'pending', N'completed'))
    );

    CREATE UNIQUE INDEX UX_IdempotencyLedger_Message
        ON dbo.IdempotencyLedger
            (CompanyId, UserId, ConversationId, MessageId);

    CREATE UNIQUE INDEX UX_IdempotencyLedger_Key
        ON dbo.IdempotencyLedger
            (CompanyId, UserId, ConversationId, IdempotencyKey);

    CREATE INDEX IX_IdempotencyLedger_Owner_Status
        ON dbo.IdempotencyLedger
            (CompanyId, UserId, Status, UpdatedAt);
END;
GO
