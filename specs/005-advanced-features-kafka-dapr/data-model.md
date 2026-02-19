# Data Model: Advanced Todo Features

**Feature**: 005-advanced-features-kafka-dapr
**Date**: 2026-02-18
**Purpose**: Define database entities, relationships, and validation rules for advanced todo features

---

## Entity Overview

This document extends the existing data model from Phase I & II with new entities and attributes required for advanced features.

### Existing Entities (Extended)

| Entity | Status | Changes |
|--------|--------|---------|
| `Task` | Extended | Add: priority, due_date, recurrence_rule_id, search_vector |
| `User` | Unchanged | No modifications required |

### New Entities

| Entity | Purpose | Key Relationships |
|--------|---------|-------------------|
| `Tag` | User-defined categorization labels | One-to-many: User → Tags |
| `TaskTag` | Many-to-many task-tag relationship | Many-to-one: Task, Tag |
| `RecurrenceRule` | Defines task recurrence patterns | One-to-one: Task → RecurrenceRule |
| `Reminder` | Task reminder configurations | Many-to-one: Task → Reminder |
| `TaskEvent` | Audit log and event sourcing | Many-to-one: Task → TaskEvent |

---

## Entity Definitions

### Task (Extended)

**Purpose**: Core task entity with extended attributes for advanced features

```python
class Task(SQLModel, table=True):
    __tablename__ = "task"
    
    # Primary Key (existing)
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True, max_length=36)
    
    # Foreign Keys (existing + new)
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    recurrence_rule_id: Optional[str] = Field(default=None, max_length=36, foreign_key="recurrence_rule.id", index=True)
    
    # Core Attributes (existing)
    title: str = Field(max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)
    
    # NEW: Priority (FR-002)
    priority: int = Field(default=1)  # 0=Low, 1=Medium, 2=High, 3=Urgent
    
    # NEW: Due Date (FR-001)
    due_date: Optional[datetime] = Field(default=None)
    
    # NEW: Search Vector (FR-006)
    search_vector: str = Field(default="", sa_column=Column("search_vector", TSVectorType()))
    
    # Timestamps (existing)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime, onupdate=datetime.utcnow))
    
    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    recurrence_rule: Optional["RecurrenceRule"] = Relationship(back_populates="task")
    reminders: List["Reminder"] = Relationship(back_populates="task")
    tags: List["Tag"] = Relationship(back_populates="tasks", link_model="TaskTag")
    events: List["TaskEvent"] = Relationship(back_populates="task")
    
    # Indexes
    __table_args__ = (
        Index('idx_task_user_priority', 'user_id', 'priority'),
        Index('idx_task_user_due_date', 'user_id', 'due_date'),
        Index('idx_task_user_completed', 'user_id', 'completed'),
        Index('idx_task_search', 'search_vector', postgresql_using='gin'),
    )
```

**Validation Rules**:
- `title`: Required, 1-255 characters
- `description`: Optional, max 1000 characters
- `priority`: Integer 0-3 (Low, Medium, High, Urgent)
- `due_date`: Optional, must be valid ISO 8601 datetime
- `user_id`: Must reference existing user
- `recurrence_rule_id`: Optional, must reference existing RecurrenceRule if provided

**State Transitions**:
```
[Draft] → (create) → [Active] → (complete) → [Completed]
[Active] → (recur) → [Active] + [New Instance]
[Active] → (delete) → [Deleted]
```

---

### Tag (New)

**Purpose**: User-defined categorization labels (FR-005)

```python
class Tag(SQLModel, table=True):
    __tablename__ = "tag"
    
    # Primary Key
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True, max_length=36)
    
    # Foreign Keys
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    
    # Attributes
    name: str = Field(max_length=50, index=True)  # Case-insensitive unique per user
    color: Optional[str] = Field(default="#6B7280", max_length=7)  # Hex color code
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: "User" = Relationship(back_populates="tags")
    tasks: List["Task"] = Relationship(back_populates="tags", link_model="TaskTag")
    
    # Indexes
    __table_args__ = (
        Index('idx_tag_user_name_lower', 'user_id', func.lower('name'), unique=True),
    )
```

**Validation Rules**:
- `name`: Required, 1-50 characters, alphanumeric + spaces/hyphens only
- `color`: Optional, valid hex color code (#RRGGBB format), default #6B7280
- `user_id`: Must reference existing user
- Unique constraint: `(user_id, LOWER(name))` - prevents case-based duplicates

**Business Logic**:
- Tag names are case-insensitive within a user's namespace
- Tags can be renamed; all task associations preserved
- Deleting a tag removes all TaskTag associations (cascade)

---

### TaskTag (New)

**Purpose**: Many-to-many relationship between tasks and tags (FR-005)

```python
class TaskTag(SQLModel, table=True):
    __tablename__ = "task_tag"
    
    # Composite Primary Key
    task_id: str = Field(max_length=36, foreign_key="task.id", ondelete="CASCADE", primary_key=True)
    tag_id: str = Field(max_length=36, foreign_key="tag.id", ondelete="CASCADE", primary_key=True)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    task: "Task" = Relationship(back_populates="tags")
    tag: "Tag" = Relationship(back_populates="tasks")
```

**Validation Rules**:
- `task_id`: Must reference existing Task
- `tag_id`: Must reference existing Tag
- Unique constraint: `(task_id, tag_id)` - prevents duplicate associations

**Business Logic**:
- A task can have multiple tags (unlimited)
- A tag can be associated with multiple tasks
- Deleting either task or tag removes the association (cascade delete)

---

### RecurrenceRule (New)

**Purpose**: Defines how tasks recur over time (FR-003, FR-004)

```python
class RecurrenceRule(SQLModel, table=True):
    __tablename__ = "recurrence_rule"
    
    # Primary Key
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True, max_length=36)
    
    # Foreign Keys
    task_id: str = Field(max_length=36, foreign_key="task.id", unique=True, index=True)
    
    # Attributes
    frequency: str = Field(max_length=10)  # DAILY, WEEKLY, MONTHLY, YEARLY
    interval: int = Field(default=1, ge=1)  # Repeat every N units
    end_date: Optional[datetime] = Field(default=None)  # When recurrence stops
    
    # WEEKLY: Specific days (0=Monday, 6=Sunday)
    days_of_week: Optional[str] = Field(default=None, max_length=20)  # JSON array: "[0,2,4]"
    
    # MONTHLY: Specific day of month (1-31) or pattern (e.g., "first Monday")
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)
    
    # YEARLY: Month (1-12) and optional day_of_month
    month_of_year: Optional[int] = Field(default=None, ge=1, le=12)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    task: "Task" = Relationship(back_populates="recurrence_rule")
    
    # Indexes
    __table_args__ = (
        Index('idx_recurrence_end_date', 'end_date'),
    )
```

**Validation Rules**:
- `frequency`: Required, one of: DAILY, WEEKLY, MONTHLY, YEARLY
- `interval`: Required, minimum 1 (every 1 day/week/month/year)
- `end_date`: Optional, must be in the future if provided
- `days_of_week`: Required if frequency=WEEKLY, JSON array of integers 0-6
- `day_of_month`: Required if frequency=MONTHLY, integer 1-31
- `month_of_year`: Required if frequency=YEARLY, integer 1-12
- `task_id`: Must reference existing Task, unique (one rule per task)

**Business Logic**:
- **Edge Case Handling** (FR-015):
  - Monthly on 31st → Use last day of month if day doesn't exist (Feb 28/29, Apr 30)
  - Yearly on Feb 29 → Use Feb 28 in non-leap years
  - Weekly on Monday → Skip if no days_of_week specified
- Next occurrence calculated when current task's due_date is reached/passed
- Original task completion status preserved; new instance created as incomplete

---

### Reminder (New)

**Purpose**: Task reminder configurations with datetime and delivery method (FR-009)

```python
class Reminder(SQLModel, table=True):
    __tablename__ = "reminder"
    
    # Primary Key
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True, max_length=36)
    
    # Foreign Keys
    task_id: str = Field(max_length=36, foreign_key="task.id", index=True)
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    
    # Attributes
    reminder_datetime: datetime = Field()  # When to send reminder
    delivery_method: str = Field(default="in_app", max_length=20)  # in_app, email
    is_sent: bool = Field(default=False)
    message: Optional[str] = Field(default=None, max_length=255)  # Custom reminder message
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = Field(default=None)
    
    # Relationships
    task: "Task" = Relationship(back_populates="reminders")
    user: "User" = Relationship()
    
    # Indexes
    __table_args__ = (
        Index('idx_reminder_datetime', 'reminder_datetime'),
        Index('idx_reminder_user_unsent', 'user_id', 'is_sent'),
    )
```

**Validation Rules**:
- `reminder_datetime`: Required, must be valid ISO 8601 datetime
- `delivery_method`: Required, one of: in_app, email
- `is_sent`: Boolean, default false
- `message`: Optional, max 255 characters
- `task_id`: Must reference existing Task
- `user_id`: Must reference existing user (owner of the task)

**Business Logic**:
- Reminders triggered by background scheduler when `reminder_datetime <= now AND is_sent = false`
- In-app notifications created in database
- Email reminders sent via SMTP/transactional email service
- `is_sent` set to true after successful delivery
- **DST Handling**: Store in UTC, convert to user's timezone for display

---

### TaskEvent (New)

**Purpose**: Audit log and event sourcing for all task operations (FR-010, FR-011)

```python
class TaskEvent(SQLModel, table=True):
    __tablename__ = "task_event"
    
    # Primary Key
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True, max_length=36)
    
    # Foreign Keys
    task_id: str = Field(max_length=36, foreign_key="task.id", index=True)
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    
    # Attributes
    event_type: str = Field(max_length=50)  # TASK_CREATED, TASK_UPDATED, TASK_DELETED, TASK_COMPLETED
    correlation_id: str = Field(max_length=36)  # UUID for tracing related events
    before_state: Optional[str] = Field(default=None)  # JSON of task state before change
    after_state: Optional[str] = Field(default=None)  # JSON of task state after change
    metadata: Optional[str] = Field(default=None)  # JSON of additional context
    
    # Timestamps
    occurred_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    task: "Task" = Relationship(back_populates="events")
    user: "User" = Relationship()
    
    # Indexes
    __table_args__ = (
        Index('idx_task_event_occurred', 'occurred_at'),
        Index('idx_task_event_type', 'event_type'),
        Index('idx_task_event_correlation', 'correlation_id'),
    )
```

**Validation Rules**:
- `event_type`: Required, one of: TASK_CREATED, TASK_UPDATED, TASK_DELETED, TASK_COMPLETED, TASK_RECURRED
- `correlation_id`: Required, UUID for distributed tracing
- `before_state`: Required for UPDATE/COMPLETE, null for CREATE
- `after_state`: Required for CREATE/UPDATE/COMPLETE, null for DELETE
- `task_id`: Must reference existing Task (or deleted task ID for TASK_DELETED)
- `user_id`: Must reference existing user who performed the action

**Business Logic**:
- Events are immutable once created
- Published to Kafka topic corresponding to event_type
- Stored in database for queryability and audit trail
- Used for real-time synchronization (User Story 4)
- Correlation ID links related events (e.g., user action → Kafka event → sync broadcast)

---

## Entity Relationship Diagram

```
┌─────────────┐       ┌──────────────────┐       ┌─────────────┐
│    User     │       │      Task        │       │     Tag     │
├─────────────┤       ├──────────────────┤       ├─────────────┤
│ id (PK)     │◄──────│ user_id (FK)     │       │ id (PK)     │
│ email       │   1:N │ id (PK)          │   N:M │ user_id(FK) │
└─────────────┘       │ priority         │◄──────│ name        │
                      │ due_date         │       │ color       │
                      │ completed        │       └─────────────┘
                      │ recurrence_rule_id│              ▲
                      │ search_vector    │              │
                      │ created_at       │              │
                      │ updated_at       │              │
                      └────────┬─────────┘              │
                               │ 1:1                    │ N:M
                               │                        │
                      ┌────────▼─────────┐       ┌──────┴──────┐
                      │ RecurrenceRule   │       │   TaskTag   │
                      ├──────────────────┤       ├─────────────┤
                      │ id (PK)          │       │ task_id(FK) │
                      │ task_id (FK)     │       │ tag_id (FK) │
                      │ frequency        │       │ created_at  │
                      │ interval         │       └─────────────┘
                      │ end_date         │
                      │ days_of_week     │
                      │ day_of_month     │
                      │ month_of_year    │
                      └──────────────────┘

                      ┌──────────────────┐       ┌─────────────┐
                      │    TaskEvent     │       │   Reminder  │
                      ├──────────────────┤       ├─────────────┤
                      │ id (PK)          │       │ id (PK)     │
                      │ task_id (FK)     │       │ task_id(FK) │
                      │ user_id (FK)     │       │ user_id(FK) │
                      │ event_type       │       │ reminder_dt │
                      │ correlation_id   │       │ delivery_mtd│
                      │ before_state     │       │ is_sent     │
                      │ after_state      │       │ message     │
                      │ occurred_at      │       │ sent_at     │
                      └──────────────────┘       └─────────────┘
```

---

## Database Migrations

### Migration Order

1. **Create new tables** (no dependencies):
   - `tag`
   - `recurrence_rule`
   - `reminder`
   - `task_event`

2. **Create junction table**:
   - `task_tag`

3. **Extend existing table**:
   - `task`: Add columns (priority, due_date, search_vector, recurrence_rule_id FK)

4. **Create indexes**:
   - All indexes defined in entity models above

5. **Create triggers**:
   - Auto-update `search_vector` on title/description changes

### Backfill Strategy

```sql
-- Backfill existing tasks with default priority (Medium = 1)
UPDATE task SET priority = 1 WHERE priority IS NULL;

-- Initialize search_vector for existing tasks
UPDATE task 
SET search_vector = to_tsvector('english', COALESCE(title, '') || ' ' || COALESCE(description, ''))
WHERE search_vector = '';
```

---

## Validation Rules Summary

| Entity | Field | Validation |
|--------|-------|------------|
| Task | title | Required, 1-255 chars |
| Task | priority | Integer 0-3 (Low, Medium, High, Urgent) |
| Task | due_date | Optional, ISO 8601 datetime |
| Task | recurrence_rule_id | Optional, must exist if provided |
| Tag | name | Required, 1-50 chars, unique per user (case-insensitive) |
| Tag | color | Optional, hex #RRGGBB format |
| RecurrenceRule | frequency | Required, DAILY/WEEKLY/MONTHLY/YEARLY |
| RecurrenceRule | interval | Required, integer >= 1 |
| RecurrenceRule | days_of_week | Required if WEEKLY, JSON array [0-6] |
| RecurrenceRule | day_of_month | Required if MONTHLY, integer 1-31 |
| RecurrenceRule | month_of_year | Required if YEARLY, integer 1-12 |
| Reminder | reminder_datetime | Required, future datetime |
| Reminder | delivery_method | Required, in_app or email |
| TaskEvent | event_type | Required, predefined enum values |
| TaskEvent | before_state | Required for UPDATE/COMPLETE |
| TaskEvent | after_state | Required for CREATE/UPDATE/COMPLETE |

---

## Query Patterns

### Common Queries with Indexes

1. **Get user's tasks filtered by priority**:
   ```sql
   SELECT * FROM task 
   WHERE user_id = :user_id AND priority = :priority
   ORDER BY due_date ASC;
   -- Uses: idx_task_user_priority
   ```

2. **Search tasks by text**:
   ```sql
   SELECT * FROM task 
   WHERE user_id = :user_id AND search_vector @@ to_tsquery('english', :query)
   ORDER BY ts_rank(search_vector, to_tsquery('english', :query)) DESC;
   -- Uses: idx_task_search (GIN)
   ```

3. **Get tasks by tag**:
   ```sql
   SELECT t.* FROM task t
   JOIN task_tag tt ON t.id = tt.task_id
   WHERE t.user_id = :user_id AND tt.tag_id = :tag_id;
   -- Uses: idx_task_tag_task, idx_task_user_id
   ```

4. **Get recurring tasks due for regeneration**:
   ```sql
   SELECT t.* FROM task t
   JOIN recurrence_rule rr ON t.recurrence_rule_id = rr.id
   WHERE t.due_date <= :today AND rr.end_date IS NULL;
   -- Uses: idx_task_due_date, idx_recurrence_end_date
   ```

5. **Get unsent reminders**:
   ```sql
   SELECT * FROM reminder 
   WHERE reminder_datetime <= :now AND is_sent = false
   ORDER BY reminder_datetime ASC;
   -- Uses: idx_reminder_datetime, idx_reminder_user_unsent
   ```

6. **Get task events for audit**:
   ```sql
   SELECT * FROM task_event 
   WHERE task_id = :task_id 
   ORDER BY occurred_at DESC;
   -- Uses: idx_task_event_occurred
   ```

---

## Performance Considerations

### Index Strategy

| Query Pattern | Index | Type |
|---------------|-------|------|
| User isolation | `task(user_id)` | B-tree |
| Priority filter + sort | `task(user_id, priority)` | B-tree composite |
| Due date filter + sort | `task(user_id, due_date)` | B-tree composite |
| Completion status filter | `task(user_id, completed)` | B-tree composite |
| Full-text search | `task(search_vector)` | GIN |
| Tag filtering | `task_tag(tag_id, task_id)` | B-tree composite |
| Reminder scheduling | `reminder(reminder_datetime, is_sent)` | B-tree composite |
| Event audit trail | `task_event(occurred_at)` | B-tree |

### Partitioning Strategy (Future Scale)

If task volume exceeds 1M tasks per user:
- Partition `task` table by `user_id` (hash partitioning)
- Partition `task_event` by `occurred_at` (range partitioning, monthly)
- Keep `tag`, `recurrence_rule`, `reminder` unpartitioned (smaller tables)

---

## Data Retention Policy

| Entity | Retention | Rationale |
|--------|-----------|-----------|
| Task | Indefinite (until deleted) | Core user data |
| Tag | Indefinite (until deleted) | User organization |
| RecurrenceRule | Indefinite (until task deleted) | Recurring task logic |
| Reminder | 90 days after sent_at | Compliance, debugging |
| TaskEvent | 1 year (archivable) | Audit trail, debugging |

**Archival Strategy**:
- Move TaskEvents older than 1 year to cold storage (S3, archive table)
- Retain most recent 1000 events per task in hot storage
- User can export all data (GDPR compliance)
