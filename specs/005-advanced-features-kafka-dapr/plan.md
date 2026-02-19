# Implementation Plan: Advanced Todo Features with Event-Driven Architecture

**Branch**: `005-advanced-features-kafka-dapr` | **Date**: 2026-02-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-advanced-features-kafka-dapr/spec.md`

## Summary

Extend the existing todo application with advanced task management features (due dates, priorities, recurring tasks, tags, reminders, search/filter/sort) and implement an event-driven architecture using Apache Kafka and Dapr for scalable, real-time task synchronization across devices.

## Technical Context

**Language/Version**: Python 3.11 (Backend), TypeScript 5 (Frontend)
**Primary Dependencies**: FastAPI, SQLModel, Kafka-python, Dapr SDK, APScheduler, Next.js 16+, WebSocket
**Storage**: Neon Serverless PostgreSQL (primary), Redis (caching), Kafka (event streaming)
**Testing**: pytest (backend), Jest + React Testing Library (frontend)
**Target Platform**: Web application (Linux server deployment)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: 
- Search results under 500ms (SC-002)
- Real-time sync within 2 seconds (SC-003)
- Support 1,000 concurrent users (SC-004)
- 99.99% event processing reliability (SC-006)
**Constraints**: 
- JWT authentication required for all endpoints
- User isolation enforced on all queries
- Stateless backend architecture
- Event-driven for scalability
**Scale/Scope**: 
- 6 new database entities
- 15+ new API endpoints
- 4 Kafka topics
- WebSocket real-time sync
- 3-phase implementation (Core → Event-Driven → Dapr)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Constitution Principle | Compliance Status | Notes |
|------------------------|-------------------|-------|
| **I. Strict Spec-Driven Development** | ✅ PASS | Following workflow: Spec → Plan → Tasks → Implement |
| **II. Statelessness with Persistent State** | ✅ PASS | Event-driven architecture is stateless; state persisted in DB/Kafka |
| **III. Security-First Design** | ✅ PASS | JWT required on all endpoints; user isolation enforced |
| **IV. Deterministic AI Behavior** | ✅ PASS | MCP tools remain stateless; events logged for traceability |
| **V. Scalability and Production Readiness** | ✅ PASS | Kafka + Dapr enable horizontal scaling; RESTful APIs |
| **VI. Clarity and Traceability** | ✅ PASS | All artifacts documented; events provide audit trail |
| **Technology Stack Compliance** | ⚠️ PARTIAL | Adding Kafka + Dapr (infrastructure additions, not replacements) |
| **Functional Requirements** | ✅ PASS | Extends existing requirements; doesn't replace |
| **Security Requirements** | ✅ PASS | All new endpoints require JWT; user ownership enforced |
| **Development Workflow** | ✅ PASS | Following Spec → Plan → Tasks → Implement |
| **Quality Standards** | ✅ PASS | RESTful conventions; stateless services; authentication enforced |

**Overall Assessment**: ✅ PASS with one partial compliance (technology stack)

**Technology Stack Partial Compliance Justification**:
- Kafka and Dapr are **infrastructure additions**, not replacements
- Core stack remains: FastAPI + SQLModel + PostgreSQL + JWT
- Kafka operates at infrastructure layer (transparent to API consumers)
- Dapr uses sidecar pattern (doesn't change application code structure)
- These additions enable scalability requirements from constitution (V. Scalability)

## Project Structure

### Documentation (this feature)

```text
specs/005-advanced-features-kafka-dapr/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: Technical decisions
├── data-model.md        # Phase 1: Database entities
├── quickstart.md        # Phase 1: Development setup
├── contracts/
│   ├── api-contracts.md     # REST API endpoints
│   └── event-contracts.md   # Kafka event schemas
└── tasks.md             # Phase 2: Implementation tasks (future)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── user.py          # Existing
│   │   ├── todo.py          # Extended: priority, due_date, search_vector
│   │   ├── tag.py           # NEW
│   │   ├── recurrence.py    # NEW
│   │   ├── reminder.py      # NEW
│   │   └── event.py         # NEW (TaskEvent)
│   ├── api/
│   │   ├── auth.py          # Existing
│   │   ├── todos.py         # Extended: filters, search, sort
│   │   ├── tags.py          # NEW
│   │   ├── reminders.py     # NEW
│   │   ├── events.py        # NEW (audit log)
│   │   └── websocket.py     # NEW (real-time sync)
│   ├── services/
│   │   ├── todo_service.py      # Extended
│   │   ├── tag_service.py       # NEW
│   │   ├── recurrence_service.py # NEW
│   │   ├── reminder_service.py  # NEW
│   │   ├── event_service.py     # NEW
│   │   └── search_service.py    # NEW
│   ├── events/
│   │   ├── kafka_producer.py    # NEW
│   │   ├── kafka_consumer.py    # NEW
│   │   └── event_schema.py      # NEW (CloudEvents)
│   ├── scheduler/
│   │   ├── recurrence_job.py    # NEW
│   │   └── reminder_job.py      # NEW
│   └── utils/
│       ├── jwt.py           # Existing
│       ├── auth.py          # Existing
│       └── search.py        # NEW (full-text search)
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/
├── migrations/              # NEW (Alembic migrations)
│   └── versions/
│       ├── 001_add_priority_to_task.py
│       ├── 002_add_due_date_to_task.py
│       ├── 003_create_tag_table.py
│       ├── 004_create_task_tag_table.py
│       ├── 005_create_recurrence_rule_table.py
│       ├── 006_create_reminder_table.py
│       └── 007_create_task_event_table.py
├── requirements.txt         # Extended with kafka-python, dapr-sdk, redis, apscheduler
└── .env

frontend/
├── src/
│   ├── app/
│   │   ├── dashboard/       # Extended: filters, sort, tags
│   │   ├── chat/            # Existing
│   │   └── login/           # Existing
│   ├── components/
│   │   ├── tasks/
│   │   │   ├── TaskList.tsx      # Extended: priority badges, due dates
│   │   │   ├── TaskItem.tsx      # Extended: tags, completion
│   │   │   ├── CreateTaskForm.tsx # Extended: priority, due date, recurrence
│   │   │   ├── TaskFilters.tsx   # NEW
│   │   │   ├── TaskSort.tsx      # NEW
│   │   │   └── TagManager.tsx    # NEW
│   │   └── ui/
│   ├── hooks/
│   │   ├── useTasks.ts       # Extended
│   │   ├── useTags.ts        # NEW
│   │   ├── useWebSocket.ts   # NEW
│   │   └── useRealtimeSync.ts # NEW
│   ├── services/
│   │   ├── api.ts            # Extended: new endpoints
│   │   ├── websocket.ts      # NEW
│   │   └── tasks.ts          # Extended
│   └── types/
│       └── index.ts          # Extended: Task, Tag, Reminder types
├── package.json
└── .env.local

dapr/
├── components/
│   ├── statestore.yaml       # PostgreSQL state store
│   └── pubsub.yaml           # Kafka pub/sub
└── configuration/
    └── config.yaml           # Dapr configuration

docker-compose.yml            # Extended: Kafka, Redis, Dapr services
```

**Structure Decision**: Option 2 (Web application) - Existing frontend/backend structure maintained with new modules for events, scheduler, and real-time sync.

## Phase 0: Research Summary

Completed research documented in `research.md` with the following key decisions:

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Event Bus | Apache Kafka | Durability, scalability, event replay |
| Distributed Runtime | Dapr | State management, pub/sub, observability |
| Search | PostgreSQL Full-Text | No new infrastructure, sufficient performance |
| Real-Time Sync | FastAPI WebSockets | Bidirectional, low latency |
| Background Jobs | APScheduler | Python-native, database-driven |
| Concurrency Control | Optimistic Locking | Stateless, suitable for low-conflict scenarios |

All NEEDS CLARIFICATION items resolved. See `research.md` for full details.

## Phase 1: Design Summary

### Data Model

Extended existing `Task` entity with:
- `priority` (int 0-3)
- `due_date` (datetime)
- `recurrence_rule_id` (FK)
- `search_vector` (tsvector)

New entities:
- `Tag`: User-defined categorization
- `TaskTag`: Many-to-many relationship
- `RecurrenceRule`: Recurrence patterns
- `Reminder`: Notification configurations
- `TaskEvent`: Audit log and event sourcing

See `data-model.md` for complete entity definitions.

### API Contracts

New/Extended endpoints:
- `POST /{user_id}/tasks` - Create with priority, due date, tags, recurrence
- `GET /{user_id}/tasks` - Filter, sort, search, pagination
- `POST /{user_id}/tags` - Create tag
- `GET /{user_id}/tags` - List tags with task counts
- `GET /{user_id}/tasks/search` - Full-text search
- `WS /{user_id}/ws/tasks` - WebSocket for real-time updates
- `GET /{user_id}/tasks/{task_id}/events` - Audit log

See `contracts/api-contracts.md` for complete API specification.

### Event Contracts

CloudEvents 1.0 compatible schemas for:
- `TASK_CREATED`
- `TASK_UPDATED`
- `TASK_DELETED`
- `TASK_COMPLETED`
- `TASK_RECURRED`

Kafka topics:
- `task-created`
- `task-updated`
- `task-deleted`
- `task-completed`

Consumer groups:
- `real-time-sync` - WebSocket broadcast
- `audit-log` - Database persistence
- `notification-service` - Reminder delivery

See `contracts/event-contracts.md` for complete event schemas.

## Phase 2: Implementation Planning (Preview)

Implementation will be broken into the following task groups:

### Group 1: Database Schema Extensions
1. Add priority and due_date columns to Task
2. Create Tag table
3. Create TaskTag junction table
4. Create RecurrenceRule table
5. Create Reminder table
6. Create TaskEvent table
7. Create indexes and triggers

### Group 2: Backend Services
1. Extend TodoService with priority/due date support
2. Create TagService
3. Create RecurrenceService (background job)
4. Create ReminderService (background job)
5. Create SearchService (full-text search)
6. Create EventService (Kafka producer)

### Group 3: API Endpoints
1. Extend task CRUD endpoints
2. Create tag management endpoints
3. Create search endpoint
4. Create event/audit endpoint
5. Create WebSocket endpoint

### Group 4: Kafka Integration
1. Set up Kafka topics
2. Implement CloudEvents schema
3. Create Kafka producer service
4. Create consumer groups (real-time-sync, audit-log, notifications)

### Group 5: Dapr Integration
1. Configure Dapr state store (PostgreSQL)
2. Configure Dapr pub/sub (Kafka)
3. Integrate Dapr SDK with backend services
4. Set up distributed tracing

### Group 6: Frontend Components
1. Extend task form with priority/due date/recurrence
2. Create tag manager component
3. Create filter/sort components
4. Implement WebSocket hook
5. Add real-time sync logic

### Group 7: Testing
1. Unit tests for new services
2. Integration tests for API endpoints
3. Contract tests for Kafka events
4. E2E tests for user workflows

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Kafka introduction | Event-driven architecture for real-time sync and audit trail | PostgreSQL LISTEN/NOTIFY lacks durability and replay capability needed for SC-006 (99.99% reliability) |
| Dapr sidecar | Production-ready distributed system primitives | Custom implementation would require more code and lack battle-tested reliability |
| WebSocket real-time sync | Sub-2-second synchronization (SC-003) | Polling would have higher latency and resource usage |

## Constitution Re-Check (Post Phase 1 Design)

| Principle | Status After Design | Notes |
|-----------|---------------------|-------|
| Statelessness | ✅ PASS | All services stateless; events persisted in Kafka/DB |
| Security | ✅ PASS | JWT on all endpoints; user isolation in all queries |
| Scalability | ✅ PASS | Kafka enables horizontal scaling; Dapr sidecar pattern |
| Traceability | ✅ PASS | CloudEvents provide audit trail; correlation IDs |

**Assessment**: ✅ PASS - Design complies with all constitution principles

## Next Steps

1. Run `/sp.tasks` to break implementation into atomic, testable tasks
2. Create implementation checklist in `checklists/implementation.md`
3. Begin Phase 2: Implementation with `/sp.implement`

---

**Artifacts Generated**:
- ✅ `research.md` - Technical decisions and rationale
- ✅ `data-model.md` - Database entities and relationships
- ✅ `contracts/api-contracts.md` - REST API specification
- ✅ `contracts/event-contracts.md` - Kafka event schemas
- ✅ `quickstart.md` - Development setup guide

**Ready for**: `/sp.tasks` command
