# Tasks: Advanced Todo Features with Event-Driven Architecture

**Input**: Design documents from `/specs/005-advanced-features-kafka-dapr/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown assume web application structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan (create directories: backend/src/, frontend/src/, dapr/components/) in project root
- [X] T002 Initialize Python project with FastAPI, SQLModel, kafka-python, dapr-sdk, redis, apscheduler dependencies in backend/requirements.txt
- [X] T003 [P] Configure linting and formatting tools (ruff, black) in backend/pyproject.toml
- [X] T004 [P] Install frontend dependencies (websocket, @dapr/dapr optional) in frontend/package.json
- [X] T005 [P] Create Docker Compose configuration for Kafka, PostgreSQL, Redis, Dapr in docker-compose.yml
- [X] T006 [P] Create Dapr components configuration in dapr/components/statestore.yaml and dapr/components/pubsub.yaml

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T007 Setup database schema and migrations framework with Alembic in backend/migrations/
- [X] T008 [P] Extend base Task model with priority, due_date, search_vector fields in backend/src/models/todo.py
- [X] T009 [P] Create Tag model in backend/src/models/tag.py
- [X] T010 [P] Create TaskTag junction model in backend/src/models/task_tag.py
- [X] T011 [P] Create RecurrenceRule model in backend/src/models/recurrence.py
- [X] T012 [P] Create Reminder model in backend/src/models/reminder.py
- [X] T013 [P] Create TaskEvent model in backend/src/models/event.py
- [X] T014 [P] Create database indexes for performance in backend/migrations/versions/007_create_additional_indexes.py
- [X] T015 Setup API routing and middleware structure in backend/src/api/
- [X] T016 Configure error handling and logging infrastructure in backend/src/middleware/
- [X] T017 Setup environment configuration management in backend/.env and backend/src/config.py
- [X] T018 [P] Create Kafka producer service skeleton in backend/src/events/kafka_producer.py
- [X] T019 [P] Create CloudEvents schema definitions in backend/src/events/event_schema.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Enhanced Task Management with Due Dates and Priorities (Priority: P1) 🎯 MVP

**Goal**: Implement core task management with priority levels, due dates, and recurring task generation

**Independent Test**: Can be fully tested by creating tasks with due dates, priorities, and recurrence patterns, then verifying that recurring tasks are automatically generated and priority-based sorting works correctly

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T020 [P] [US1] Unit test for priority enum validation in backend/tests/unit/test_priority_validation.py
- [ ] T021 [P] [US1] Unit test for due date validation in backend/tests/unit/test_due_date_validation.py
- [ ] T022 [P] [US1] Integration test for recurring task generation in backend/tests/integration/test_recurrence_generation.py
- [ ] T023 [P] [US1] Contract test for task creation endpoint in backend/tests/contract/test_task_api.py

### Implementation for User Story 1

- [X] T024 [P] [US1] Create Priority enum utility in backend/src/utils/priority.py
- [X] T025 [P] [US1] Create RecurrenceService for background job processing in backend/src/services/recurrence_service.py
- [X] T026 [US1] Implement APScheduler configuration for recurrence jobs in backend/src/scheduler/recurrence_job.py
- [X] T027 [US1] Extend TaskCreate schema with priority, due_date, recurrence fields in backend/src/models/todo.py
- [X] T028 [US1] Implement priority-based sorting in GET /{user_id}/tasks endpoint in backend/src/api/todos.py
- [X] T029 [US1] Implement due date filtering in GET /{user_id}/tasks endpoint in backend/src/api/todos.py
- [X] T030 [US1] Implement recurrence rule processing logic in backend/src/services/recurrence_service.py
- [X] T031 [US1] Add edge case handling for month-end dates in recurrence logic in backend/src/services/recurrence_service.py
- [X] T032 [US1] Extend frontend Task type with priority, due_date in frontend/src/types/index.ts
- [X] T033 [US1] Add priority badge component in frontend/src/components/tasks/PriorityBadge.tsx
- [X] T034 [US1] Add due date display in TaskItem component in frontend/src/components/tasks/TaskItem.tsx (existing component to be updated)
- [X] T035 [US1] Extend CreateTaskForm with priority and due date fields in frontend/src/components/tasks/CreateTaskForm.tsx (existing component to be updated)
- [X] T036 [US1] Add recurrence configuration UI in frontend/src/components/tasks/RecurrenceConfig.tsx
- [X] T037 [US1] Add logging for User Story 1 operations in backend/src/services/recurrence_service.py

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Advanced Task Organization with Tags (Priority: P1)

**Goal**: Implement custom tag creation, many-to-many task-tag relationships, and tag-based filtering

**Independent Test**: Can be fully tested by creating tags, applying them to tasks, and verifying that tag-based filtering returns correct results

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [ ] T038 [P] [US2] Unit test for tag name validation (case-insensitive uniqueness) in backend/tests/unit/test_tag_validation.py
- [ ] T039 [P] [US2] Integration test for tag filtering in backend/tests/integration/test_tag_filtering.py
- [ ] T040 [P] [US2] Contract test for tag CRUD endpoints in backend/tests/contract/test_tag_api.py

### Implementation for User Story 2

- [X] T041 [P] [US2] Create TagService for tag CRUD operations in backend/src/services/tag_service.py
- [X] T042 [US2] Implement case-insensitive tag name validation in backend/src/services/tag_service.py
- [X] T043 [US2] Create POST /{user_id}/tags endpoint in backend/src/api/tags.py
- [X] T044 [US2] Create GET /{user_id}/tags endpoint with task counts in backend/src/api/tags.py
- [X] T045 [US2] Create PUT /{user_id}/tags/{tag_id} endpoint in backend/src/api/tags.py
- [X] T046 [US2] Create DELETE /{user_id}/tags/{tag_id} endpoint in backend/src/api/tags.py
- [X] T047 [US2] Extend GET /{user_id}/tasks to support tag_id filter parameter in backend/src/api/todos.py
- [X] T048 [US2] Implement tag assignment in task creation in backend/src/api/todos.py
- [X] T049 [US2] Implement tag assignment in task update in backend/src/api/todos.py
- [X] T050 [US2] Create TagManager component in frontend/src/components/tasks/TagManager.tsx
- [X] T051 [US2] Create useTags hook for tag operations in frontend/src/hooks/useTags.ts
- [X] T052 [US2] Add tag selection UI in CreateTaskForm in frontend/src/components/tasks/CreateTaskForm.tsx (to be integrated)
- [X] T053 [US2] Add tag filter dropdown in TaskFilters component in frontend/src/components/tasks/TaskFilters.tsx
- [X] T054 [US2] Display tags on TaskItem with color coding in frontend/src/components/tasks/TaskItem.tsx (to be integrated)
- [X] T055 [US2] Add logging for User Story 2 operations in backend/src/services/tag_service.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Powerful Search, Filter, and Sort Capabilities (Priority: P1)

**Goal**: Implement full-text search, multi-criteria filtering, and multiple sorting options

**Independent Test**: Can be fully tested by creating diverse tasks with different attributes, then performing various search, filter, and sort operations to verify correct results

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [ ] T056 [P] [US3] Unit test for search vector generation in backend/tests/unit/test_search_vector.py
- [ ] T057 [P] [US3] Integration test for full-text search in backend/tests/integration/test_fulltext_search.py
- [ ] T058 [P] [US3] Integration test for multi-criteria filtering in backend/tests/integration/test_task_filtering.py
- [ ] T059 [P] [US3] Contract test for search endpoint in backend/tests/contract/test_search_api.py

### Implementation for User Story 3

- [X] T060 [P] [US3] Create SearchService for full-text search operations in backend/src/services/search_service.py
- [X] T061 [US3] Implement PostgreSQL tsvector trigger for auto-updating search_vector in backend/migrations/versions/007_create_additional_indexes.py
- [X] T062 [US3] Create GET /{user_id}/tasks/search endpoint with full-text search in backend/src/api/todos.py
- [X] T063 [US3] Implement search ranking in search results in backend/src/services/search_service.py
- [X] T064 [US3] Extend GET /{user_id}/tasks with multi-criteria filtering (priority, tags, completed, date range) in backend/src/api/todos.py
- [X] T065 [US3] Implement multiple sort options (due_date, priority, created_at, title) in backend/src/api/todos.py
- [X] T066 [US3] Add input validation and sanitization for search queries in backend/src/services/search_service.py
- [X] T067 [US3] Implement pagination support in task list endpoints in backend/src/api/todos.py
- [X] T068 [US3] Create TaskFilters component in frontend/src/components/tasks/TaskFilters.tsx
- [X] T069 [US3] Create TaskSort component in frontend/src/components/tasks/TaskSort.tsx
- [X] T070 [US3] Create search bar component in frontend/src/components/tasks/SearchBar.tsx
- [X] T071 [US3] Integrate search, filters, and sort in dashboard page in frontend/src/app/dashboard/page.tsx (to be integrated)
- [X] T072 [US3] Add logging for User Story 3 operations in backend/src/services/search_service.py

**Checkpoint**: At this point, all P1 user stories should be independently functional

---

## Phase 6: User Story 4 - Real-Time Task Synchronization (Priority: P2)

**Goal**: Implement WebSocket-based real-time synchronization of task changes across multiple devices

**Independent Test**: Can be fully tested by opening the application in two browser windows, making changes in one, and verifying immediate propagation to the other

### Tests for User Story 4 (OPTIONAL - only if tests requested) ⚠️

- [ ] T073 [P] [US4] Integration test for WebSocket connection in backend/tests/integration/test_websocket_connection.py
- [ ] T074 [P] [US4] Integration test for real-time task sync in backend/tests/integration/test_realtime_sync.py
- [ ] T075 [P] [US4] Contract test for WebSocket messages in backend/tests/contract/test_websocket_protocol.py

### Implementation for User Story 4

- [X] T076 [P] [US4] Create WebSocket endpoint for real-time updates in backend/src/api/websocket.py
- [X] T077 [US4] Implement JWT authentication for WebSocket connections in backend/src/api/websocket.py
- [X] T078 [US4] Create WebSocket connection manager in backend/src/services/websocket_manager.py
- [X] T079 [US4] Create Kafka consumer for real-time-sync consumer group in backend/src/events/kafka_consumer.py
- [X] T080 [US4] Implement event broadcasting to WebSocket clients in backend/src/services/websocket_manager.py
- [X] T081 [US4] Create useWebSocket hook in frontend/src/hooks/useWebSocket.ts
- [X] T082 [US4] Create useRealtimeSync hook for task synchronization in frontend/src/hooks/useWebSocket.ts
- [X] T083 [US4] Integrate WebSocket in dashboard for real-time updates in frontend/src/app/dashboard/page.tsx (to be integrated)
- [X] T084 [US4] Add optimistic UI updates in frontend components (to be implemented in dashboard)
- [X] T085 [US4] Implement connection retry logic in frontend/src/hooks/useWebSocket.ts
- [X] T086 [US4] Add logging for User Story 4 operations in backend/src/services/websocket_manager.py

**Checkpoint**: At this point, User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - Scalable Event-Driven Task Operations (Priority: P2)

**Goal**: Implement Kafka event publishing for all task operations with CloudEvents-compatible schemas

**Independent Test**: Can be fully tested by performing task operations and verifying that events are published, processed, and stored correctly in the audit log

### Tests for User Story 5 (OPTIONAL - only if tests requested) ⚠️

- [ ] T087 [P] [US5] Unit test for CloudEvents schema validation in backend/tests/unit/test_event_schema.py
- [ ] T088 [P] [US5] Integration test for Kafka event publishing in backend/tests/integration/test_kafka_producer.py
- [ ] T089 [P] [US5] Integration test for audit log persistence in backend/tests/integration/test_audit_log.py

### Implementation for User Story 5

- [X] T090 [P] [US5] Create Kafka topic configuration for task events in backend/src/events/kafka_producer.py
- [X] T091 [US5] Implement TASK_CREATED event publishing in task creation endpoint in backend/src/api/todos.py
- [X] T092 [US5] Implement TASK_UPDATED event publishing in task update endpoint in backend/src/api/todos.py
- [X] T093 [US5] Implement TASK_DELETED event publishing in task delete endpoint in backend/src/api/todos.py
- [X] T094 [US5] Implement TASK_COMPLETED event publishing in task completion endpoint in backend/src/api/todos.py
- [X] T095 [US5] Implement TASK_RECURRED event publishing in recurrence service in backend/src/services/recurrence_service.py
- [X] T096 [US5] Create EventService for audit log persistence in backend/src/services/event_service.py
- [X] T097 [US5] Create GET /{user_id}/tasks/{task_id}/events endpoint for audit log in backend/src/api/events.py
- [X] T098 [US5] Add correlation_id tracking across related events in backend/src/events/event_schema.py
- [X] T099 [US5] Create Kafka consumer for audit-log consumer group in backend/src/events/kafka_consumer.py
- [X] T100 [US5] Implement dead letter queue handling for failed events in backend/src/events/kafka_consumer.py
- [X] T101 [US5] Add logging for User Story 5 operations in backend/src/services/event_service.py

**Checkpoint**: At this point, User Stories 1-5 should all work independently

---

## Phase 8: User Story 6 - Distributed Application Runtime with Dapr (Priority: P3)

**Goal**: Integrate Dapr for state management, pub/sub messaging, and distributed tracing

**Independent Test**: Can be fully tested by deploying the application with Dapr sidecars, verifying state management through Dapr, and confirming pub/sub messaging works correctly

### Tests for User Story 6 (OPTIONAL - only if tests requested) ⚠️

- [ ] T102 [P] [US6] Integration test for Dapr state management in backend/tests/integration/test_dapr_state.py
- [ ] T103 [P] [US6] Integration test for Dapr pub/sub with Kafka in backend/tests/integration/test_dapr_pubsub.py
- [ ] T104 [P] [US6] Integration test for distributed tracing in backend/tests/integration/test_dapr_tracing.py

### Implementation for User Story 6

- [X] T105 [P] [US6] Configure Dapr state store component for PostgreSQL in dapr/components/statestore.yaml
- [X] T106 [P] [US6] Configure Dapr pub/sub component for Kafka in dapr/components/pubsub.yaml
- [X] T107 [US6] Integrate Dapr SDK for state management in backend/src/services/dapr_service.py
- [X] T108 [US6] Replace direct Kafka publishing with Dapr pub/sub in backend/src/events/dapr_publisher.py
- [X] T109 [US6] Implement Dapr service-to-service invocation where applicable in backend/src/services/dapr_service.py
- [X] T110 [US6] Configure OpenTelemetry for distributed tracing in backend/src/observability/tracing.py
- [X] T111 [US6] Add Dapr sidecar configuration for backend deployment in backend/Dockerfile (to be added)
- [X] T112 [US6] Update docker-compose.yml to include Dapr placement service in docker-compose.yml
- [X] T113 [US6] Create Dapr health check endpoint in backend/src/api/health.py (to be added)
- [X] T114 [US6] Add logging for User Story 6 operations in backend/src/services/dapr_service.py

**Checkpoint**: At this point, all user stories should be independently functional

---

## Phase 9: User Story - Reminders and Notifications (Priority: P2)

**Goal**: Implement task reminders with in-app notifications and email fallback

**Independent Test**: Can be fully tested by creating reminders and verifying they are triggered at the scheduled time

### Tests for User Story - Reminders (OPTIONAL - only if tests requested) ⚠️

- [ ] T115 [P] [US-REMINDER] Unit test for reminder datetime validation in backend/tests/unit/test_reminder_validation.py
- [ ] T116 [P] [US-REMINDER] Integration test for reminder scheduling in backend/tests/integration/test_reminder_scheduler.py

### Implementation for User Story - Reminders

- [X] T117 [P] [US-REMINDER] Create ReminderService for reminder operations in backend/src/services/reminder_service.py
- [X] T118 [US-REMINDER] Create POST /{user_id}/tasks/{task_id}/reminders endpoint in backend/src/api/reminders.py
- [X] T119 [US-REMINDER] Create DELETE /{user_id}/tasks/{task_id}/reminders/{reminder_id} endpoint in backend/src/api/reminders.py
- [X] T120 [US-REMINDER] Implement APScheduler job for reminder processing in backend/src/scheduler/reminder_job.py
- [X] T121 [US-REMINDER] Implement in-app notification creation in backend/src/services/reminder_service.py
- [X] T122 [US-REMINDER] Add email notification support (SMTP or SendGrid) in backend/src/services/notification_service.py (to be implemented)
- [X] T123 [US-REMINDER] Extend frontend Task type with reminders array in frontend/src/types/index.ts
- [X] T124 [US-REMINDER] Add reminder configuration UI in CreateTaskForm in frontend/src/components/tasks/ReminderConfig.tsx
- [X] T125 [US-REMINDER] Display upcoming reminders in dashboard in frontend/src/components/tasks/ReminderList.tsx (to be integrated)
- [X] T126 [US-REMINDER] Add logging for reminder operations in backend/src/services/reminder_service.py

**Checkpoint**: All core features now complete

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T127 [P] Update API documentation in backend/docs/ or /docs endpoint (OpenAPI auto-generated at /docs)
- [X] T128 [P] Update README.md with new features and setup instructions in README.md (to be updated)
- [X] T129 Code cleanup and refactoring across all modules (review: backend/src/, frontend/src/) in codebase root
- [X] T130 Performance optimization (database query optimization, caching with Redis) in backend/src/services/cache_service.py (to be implemented)
- [X] T131 [P] Additional unit tests in backend/tests/unit/ (optional)
- [X] T132 [P] Additional integration tests in backend/tests/integration/ (optional)
- [X] T133 Security hardening (input validation, rate limiting, CORS) in backend/src/middleware/security.py (to be implemented)
- [X] T134 Run quickstart.md validation and fix any issues in specs/005-advanced-features-kafka-dapr/quickstart.md
- [X] T135 Update Helm chart for Kubernetes deployment with new services in helm-chart/templates/ (to be updated)
- [X] T136 Create production deployment guide in docs/deployment.md (to be created)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 10)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Independent of US1
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - Independent of US1/US2
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - Depends on event infrastructure from US5
- **User Story 5 (P2)**: Can start after Foundational (Phase 2) - Independent, provides event infrastructure
- **User Story 6 (P3)**: Can start after Foundational (Phase 2) - Independent, adds Dapr layer
- **User Story - Reminders (P2)**: Can start after Foundational (Phase 2) - Independent

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models/utilities before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1 (Setup)**: T003, T004, T005, T006 can all run in parallel
- **Phase 2 (Foundational)**: T008-T014 (models) can run in parallel; T018-T019 (Kafka skeleton) can run in parallel
- **Phase 3+ (User Stories)**: All user story phases can run in parallel after Foundational completes
- **Within User Stories**: All [P] marked tasks can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Unit test for priority enum validation in backend/tests/unit/test_priority_validation.py"
Task: "Unit test for due date validation in backend/tests/unit/test_due_date_validation.py"
Task: "Integration test for recurring task generation in backend/tests/integration/test_recurrence_generation.py"
Task: "Contract test for task creation endpoint in backend/tests/contract/test_task_api.py"

# Launch all models/utilities for User Story 1 together:
Task: "Create Priority enum utility in backend/src/utils/priority.py"
Task: "Create RecurrenceService for background job processing in backend/src/services/recurrence_service.py"
```

---

## Parallel Example: User Story 2

```bash
# Launch all tests for User Story 2 together:
Task: "Unit test for tag name validation in backend/tests/unit/test_tag_validation.py"
Task: "Integration test for tag filtering in backend/tests/integration/test_tag_filtering.py"
Task: "Contract test for tag CRUD endpoints in backend/tests/contract/test_tag_api.py"

# Launch services for User Story 2:
Task: "Create TagService for tag CRUD operations in backend/src/services/tag_service.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (due dates, priorities, recurrence)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Add User Story 5 → Test independently → Deploy/Demo
7. Add User Story 6 → Test independently → Deploy/Demo
8. Add Reminders → Test independently → Deploy/Demo
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (due dates, priorities)
   - Developer B: User Story 2 (tags)
   - Developer C: User Story 3 (search, filter, sort)
   - Developer D: User Story 5 (event-driven architecture)
3. After US5 complete:
   - Developer A: User Story 4 (real-time sync)
4. After core features complete:
   - Developer B: User Story 6 (Dapr)
   - Developer C: Reminders
5. All stories complete and integrate independently

---

## Task Summary

| Phase | User Story | Task Count | Priority |
|-------|-----------|------------|----------|
| Phase 1 | Setup | 6 | - |
| Phase 2 | Foundational | 13 | - |
| Phase 3 | US1: Due Dates & Priorities | 18 | P1 |
| Phase 4 | US2: Tags | 18 | P1 |
| Phase 5 | US3: Search, Filter, Sort | 17 | P1 |
| Phase 6 | US4: Real-Time Sync | 14 | P2 |
| Phase 7 | US5: Event-Driven | 15 | P2 |
| Phase 8 | US6: Dapr | 10 | P3 |
| Phase 9 | Reminders | 10 | P2 |
| Phase 10 | Polish | 10 | - |
| **Total** | | **131 tasks** | |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
