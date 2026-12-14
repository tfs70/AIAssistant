/*
    AI Assistant - Test database bootstrap.
    Creates an isolated SQL Server database for Stage 2 Data Foundation tests.

    Safe to re-run:
      - Does not drop or overwrite an existing database.
      - Creates missing tables and indexes only.
      - Does not modify the ERP database.

    Run in SQL Server Management Studio or sqlcmd with permission to create
    databases and database objects.
*/

USE [master];
GO

IF DB_ID(N'Persis_AI_Test') IS NULL
BEGIN
    PRINT N'Creating database Persis_AI_Test...';
    EXEC(N'CREATE DATABASE [Persis_AI_Test]');
END
ELSE
BEGIN
    PRINT N'Database Persis_AI_Test already exists; keeping its data.';
END;
GO

USE [Persis_AI_Test];
GO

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
END;
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.ConversationStates') AND name = N'IX_ConversationStates_Owner')
    CREATE INDEX IX_ConversationStates_Owner ON dbo.ConversationStates (CompanyId, UserId, UpdatedAt DESC);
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
END;
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.TaskStates') AND name = N'IX_TaskStates_Owner_Status')
    CREATE INDEX IX_TaskStates_Owner_Status ON dbo.TaskStates (CompanyId, UserId, Status, UpdatedAt DESC);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.TaskStates') AND name = N'IX_TaskStates_Conversation')
    CREATE INDEX IX_TaskStates_Conversation ON dbo.TaskStates (ConversationId, Status, UpdatedAt DESC);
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
END;
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.Clarifications') AND name = N'UX_Clarifications_PendingConversation')
    CREATE UNIQUE INDEX UX_Clarifications_PendingConversation ON dbo.Clarifications (ConversationId) WHERE Status = N'pending';
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.Clarifications') AND name = N'IX_Clarifications_Owner_Status')
    CREATE INDEX IX_Clarifications_Owner_Status ON dbo.Clarifications (CompanyId, UserId, Status, CreatedAt DESC);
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
END;
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.Approvals') AND name = N'IX_Approvals_Owner_Status')
    CREATE INDEX IX_Approvals_Owner_Status ON dbo.Approvals (CompanyId, UserId, Status, CreatedAt DESC);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.Approvals') AND name = N'IX_Approvals_Task')
    CREATE INDEX IX_Approvals_Task ON dbo.Approvals (TaskId, PlanHash);
GO

SELECT DB_NAME() AS DatabaseName, t.name AS TableName
FROM sys.tables AS t
WHERE t.name IN (N'ConversationStates', N'TaskStates', N'Clarifications', N'Approvals')
ORDER BY t.name;
GO

PRINT N'Persis_AI_Test database bootstrap completed.';
GO
