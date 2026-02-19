# Technical Research: Advanced Todo Features with Event-Driven Architecture

**Feature**: 005-advanced-features-kafka-dapr
**Date**: 2026-02-18
**Purpose**: Resolve technical unknowns and document architectural decisions for Phase 1 design

---

## Technical Decisions

### 1. Event-Driven Architecture with Kafka

**Decision**: Use Apache Kafka for event streaming and task operation events

**Rationale**:
- Provides durable, ordered event logs for audit trail (FR-011)
- Enables real-time synchronization across devices (FR-012, SC-003)
- Supports high throughput (1,000+ concurrent users per SC-004)
- Allows asynchronous event processing for scalability (User Story 5)
- Built-in replication for 99.99% reliability (SC-006)

**Alternatives Considered**:
| Option | Why Rejected |
|--------|--------------|
| Redis Streams | Less durable, no built-in schema registry, limited replay capability |
| RabbitMQ | Push-based model less suitable for event sourcing, harder to scale |
| AWS SNS/SQS | Vendor lock-in, higher latency for real-time sync requirements |
| PostgreSQL LISTEN/NOTIFY | Tightly couples events to database, doesn't support event replay |

**Implementation Approach**:
- Kafka topics: `task-created`, `task-updated`, `task-deleted`, `task-completed`
- Event schema: JSON with correlation_id for tracing
- Consumer groups: real-time-sync, audit-log, notification-service
- Use Kafka Connect for database change data capture (CDC) if needed

---

### 2. Dapr Integration Strategy

**Decision**: Integrate Dapr as sidecar for state management, pub/sub, and observability

**Rationale**:
- Provides production-ready distributed system primitives out-of-the-box
- State management API abstracts database complexity (User Story 6)
- Pub/sub component integrates with Kafka for event-driven architecture
- Built-in distributed tracing for observability (User Story 6, SC-006)
- Enables horizontal scaling without code changes
- Service-to-service invocation simplifies microservices communication

**Alternatives Considered**:
| Option | Why Rejected |
|--------|--------------|
| Direct Kafka + PostgreSQL | More boilerplate code, no built-in observability |
| Istio service mesh | Overkill for single application, higher operational complexity |
| Custom event bus | Reinventing the wheel, lacks battle-tested reliability |
| AWS Step Functions | Vendor lock-in, not suitable for real-time requirements |

**Dapr Components to Configure**:
1. **State Store**: PostgreSQL (aligns with existing database)
2. **Pub/Sub Broker**: Kafka (aligns with event-driven architecture)
3. **Observability**: OpenTelemetry with Jaeger/Zipkin integration
4. **Secrets Store**: Kubernetes secrets or local file (development)

---

### 3. Database Schema Extensions

**Decision**: Extend existing SQLModel schema with new entities

**Rationale**:
- Maintains consistency with existing codebase (SQLModel ORM)
- PostgreSQL supports JSONB for flexible metadata storage
- Foreign key constraints ensure referential integrity
- Indexes on user_id maintain query performance at scale

**New Tables Required**:
1. `tag` - User-defined tags with name, color
2. `task_tag` - Many-to-many junction table
3. `recurrence_rule` - Recurrence patterns (frequency, interval, end_date)
4. `reminder` - Reminder configurations with datetime and delivery method
5. `task_event` - Event log for audit and sync (can be separate from Kafka for queryability)

**Migration Strategy**:
- Use Alembic for schema migrations
- Backfill existing tasks with default priority (Medium)
- Create indexes on frequently queried columns (user_id, priority, due_date, tags)

---

### 4. Real-Time Synchronization Architecture

**Decision**: WebSocket-based push with optimistic UI updates

**Rationale**:
- Enables sub-2-second sync (SC-003)
- Optimistic UI provides instant feedback to users
- WebSocket connections maintain persistent session for push notifications
- Fallback to polling for clients that don't support WebSockets

**Implementation Approach**:
- FastAPI WebSocket endpoints for real-time updates
- Kafka consumer broadcasts task events to connected WebSocket clients
- Version vector or timestamp-based conflict detection (FR-013)
- Optimistic locking with `updated_at` timestamp for concurrent modifications

**Alternatives Considered**:
| Option | Why Rejected |
|--------|--------------|
| Server-Sent Events (SSE) | Unidirectional (server→client only), less flexible |
| Long polling | Higher latency, more resource intensive |
| GraphQL Subscriptions | Adds GraphQL complexity when REST already in use |
| Firebase Realtime Database | Vendor lock-in, overkill for this use case |

---

### 5. Search Implementation

**Decision**: PostgreSQL full-text search with tsvector/tsquery

**Rationale**:
- Leverages existing PostgreSQL database (no new infrastructure)
- Sufficient for datasets up to 10,000 tasks per user (SC-002)
- Supports ranking, stemming, and phrase matching
- Can be extended with trigram indexes for fuzzy matching

**Implementation Approach**:
- Add `search_vector` column to task table (tsvector type)
- Trigger to auto-update search_vector on title/description changes
- Index: `CREATE INDEX idx_task_search ON task USING GIN(search_vector)`
- Query: `WHERE search_vector @@ to_tsquery('english', :query)`

**Alternatives Considered**:
| Option | Why Rejected |
|--------|--------------|
| Elasticsearch | Overkill for 10k tasks/user, adds operational complexity |
| Algolia | External dependency, cost at scale |
| Simple LIKE queries | Poor performance, no relevance ranking |

---

### 6. Priority and Sorting Implementation

**Decision**: Enum-based priority with database-level ordering

**Rationale**:
- Simple integer mapping (0=Low, 1=Medium, 2=High, 3=Urgent)
- Efficient database sorting with indexed priority column
- Type-safe with Python enums in SQLModel

**Sorting Implementation**:
- Dynamic ORDER BY based on user selection
- Compound indexes for common sort combinations (e.g., priority + due_date)
- Pagination support for large task lists

---

### 7. Recurring Task Generation

**Decision**: Background scheduler with database-driven recurrence rules

**Rationale**:
- Reliable task generation even during low-traffic periods
- Database-driven ensures no lost recurrences on restart
- Supports complex patterns (weekly on specific days, monthly on specific dates)

**Implementation Approach**:
- Celery or APScheduler for background job processing
- Query for tasks with recurrence rules where due_date <= today
- Generate next occurrence before marking current as complete
- Handle edge cases (Jan 31 → Feb 28, daylight saving time)

**Edge Case Handling**:
- Monthly recurrence on 31st: Use last day of month if day doesn't exist
- Yearly recurrence on Feb 29: Use Feb 28 in non-leap years
- DST transitions: Store datetimes in UTC, convert to user timezone on display

---

### 8. Tag Management Strategy

**Decision**: User-scoped tags with case-insensitive uniqueness

**Rationale**:
- Each user has isolated tag namespace (aligns with user isolation principle)
- Case-insensitive matching prevents duplicates ("Work" = "work")
- Color coding for visual organization
- Soft delete to preserve historical task-tag relationships

**Implementation Approach**:
- Unique constraint: `(user_id, LOWER(name))`
- Tag creation: Check for existing tag (case-insensitive) before creating
- Junction table with foreign keys and cascade delete

---

### 9. Reminder Delivery Mechanism

**Decision**: In-app notifications with email fallback

**Rationale**:
- In-app notifications provide immediate visibility
- Email fallback for users not actively using the app
- Extensible architecture for future channels (SMS, push notifications)

**Implementation Approach**:
- Reminder service queries for reminders where datetime <= now AND is_sent = false
- Create in-app notification record in database
- Send email via SMTP or transactional email service (SendGrid, etc.)
- Mark reminder as sent after successful delivery

---

### 10. Optimistic Locking for Concurrency

**Decision**: Version-based optimistic locking with `updated_at` timestamp

**Rationale**:
- Lightweight compared to pessimistic locking
- Suitable for low-conflict scenarios (users rarely edit same task simultaneously)
- Aligns with stateless architecture (no server-side session state)

**Implementation Approach**:
- Include `updated_at` in all update queries: `WHERE id = :id AND updated_at = :expected_updated_at`
- If 0 rows affected → conflict detected → return 409 Conflict with current state
- Client resolves conflict by merging changes or retrying

---

### 11. Event Schema Design

**Decision**: CloudEvents-compatible JSON schema for all task events

**Rationale**:
- Industry standard for event formatting
- Interoperable with various tools and services
- Includes metadata for tracing and debugging

**Event Schema**:
```json
{
  "specversion": "1.0",
  "type": "com.todo.task.created",
  "source": "/api/tasks",
  "id": "<uuid>",
  "time": "2026-02-18T12:00:00Z",
  "subject": "<task-id>",
  "datacontenttype": "application/json",
  "data": {
    "task_id": "<uuid>",
    "user_id": "<uuid>",
    "action": "created",
    "before": null,
    "after": { /* full task state */ }
  },
  "correlation_id": "<uuid>"
}
```

---

### 12. Performance Optimization Strategy

**Decision**: Multi-layer caching with database indexes

**Rationale**:
- Meets SC-002 (500ms search) and SC-004 (1s response under load)
- Database indexes on frequently queried columns
- Redis cache for hot data (user preferences, frequently accessed tasks)

**Caching Strategy**:
- L1: Application-level cache for computed data (task counts, tag lists)
- L2: Redis for shared cache across instances
- Cache invalidation: On task events (create/update/delete)

**Index Strategy**:
- `task(user_id)` - User isolation queries
- `task(user_id, completed)` - Filter by completion status
- `task(user_id, priority)` - Priority-based sorting
- `task(user_id, due_date)` - Due date sorting and reminders
- `task_tag(task_id, tag_id)` - Tag filtering
- GIN index on `search_vector` - Full-text search

---

## Technology Stack Summary

| Component | Technology | Justification |
|-----------|-----------|---------------|
| Event Bus | Apache Kafka | Durability, scalability, event replay |
| Distributed Runtime | Dapr | State management, pub/sub, observability |
| Database | Neon PostgreSQL | Existing stack, JSONB, full-text search |
| ORM | SQLModel | Consistency with existing codebase |
| Real-Time Sync | FastAPI WebSockets | Bidirectional, low latency |
| Background Jobs | APScheduler | Python-native, database-driven |
| Caching | Redis | Fast access, shared across instances |
| Search | PostgreSQL Full-Text | No new infrastructure, sufficient performance |
| Tracing | OpenTelemetry + Jaeger | Dapr integration, production observability |

---

## Compliance with Constitution

### Technology Stack Compliance

The plan introduces Kafka and Dapr which are **additions** to the constitution's defined stack. However:

1. **Backend remains Python FastAPI** - Constitution compliant
2. **ORM remains SQLModel** - Constitution compliant
3. **Database remains Neon PostgreSQL** - Constitution compliant
4. **Authentication remains JWT-based** - Constitution compliant

**New technologies are infrastructure additions**, not replacements:
- Kafka: Event streaming layer (transparent to API consumers)
- Dapr: Sidecar pattern (doesn't change application code structure)

### Security Requirements Compliance

- All new endpoints require JWT authentication (FR-010, FR-012)
- User isolation enforced on all queries (new entities include user_id)
- Optimistic locking prevents concurrent modification issues (FR-013)
- Input validation prevents injection attacks (FR-014)

### Statelessness Requirements Compliance

- Background scheduler is stateless (database-driven recurrence rules)
- WebSocket connections are stateless (reconstruct from database on reconnect)
- Event processing is stateless (events persisted in Kafka + database)
- No in-memory session storage

### Scalability Requirements Compliance

- Kafka enables horizontal scaling of event processing
- Dapr sidecar pattern supports multiple service instances
- Database indexes maintain query performance at scale
- Caching strategy reduces database load

---

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|------------|
| Kafka operational complexity | High | Use managed Kafka (Confluent Cloud, AWS MSK) or start with single-node for MVP |
| Dapr learning curve | Medium | Leverage Dapr documentation, start with basic state management before advanced features |
| Database migration complexity | Medium | Use Alembic for versioned migrations, test thoroughly in staging |
| Real-time sync conflicts | Medium | Implement robust conflict detection and resolution strategy |
| Performance degradation with full-text search | Low | Use indexed tsvector, monitor query performance, add pagination |

---

## Recommendations for MVP

**Phase 1 (Core Features)**:
1. Database schema extensions (priority, due_date, tags)
2. Search, filter, sort API endpoints
3. Basic recurring tasks (daily/weekly only)
4. In-app reminders (no email initially)

**Phase 2 (Event-Driven Architecture)**:
1. Kafka integration for task events
2. Real-time WebSocket synchronization
3. Audit log with before/after state

**Phase 3 (Dapr Integration)**:
1. Dapr state management for task persistence
2. Dapr pub/sub with Kafka
3. Distributed tracing with OpenTelemetry

This phased approach allows incremental validation and reduces initial complexity.
