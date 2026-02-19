# Event Contracts: Kafka Event Schema

**Feature**: 005-advanced-features-kafka-dapr
**Date**: 2026-02-18
**Purpose**: Define CloudEvents-compatible schema for task events

---

## Overview

All task operations publish events to Kafka topics. Events follow the CloudEvents 1.0 specification for interoperability.

### Kafka Topics

| Topic | Event Types | Partitions | Retention |
|-------|-------------|------------|-----------|
| `task-created` | TASK_CREATED | 3 | 7 days |
| `task-updated` | TASK_UPDATED | 3 | 7 days |
| `task-deleted` | TASK_DELETED | 3 | 7 days |
| `task-completed` | TASK_COMPLETED, TASK_RECURRED | 3 | 7 days |

### Event Partitioning

Events are partitioned by `user_id` to ensure ordering of operations per user.

---

## CloudEvents Schema

### Envelope (All Events)

```json
{
  "specversion": "1.0",
  "type": "com.todo.task.created",
  "source": "/api/tasks",
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "time": "2026-02-18T12:00:00.000Z",
  "subject": "550e8400-e29b-41d4-a716-446655440000",
  "datacontenttype": "application/json",
  "dataschema": "https://todo.app/schemas/task-created-v1.json",
  "data": { /* Event-specific payload */ },
  "correlation_id": "550e8400-e29b-41d4-a716-446655440002",
  "user_id": "550e8400-e29b-41d4-a716-446655440003",
  "traceparent": "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"
}
```

### Envelope Fields

| Field | Type | Description |
|-------|------|-------------|
| `specversion` | string | CloudEvents version (always "1.0") |
| `type` | string | Event type: `com.todo.task.created`, etc. |
| `source` | string | URI identifying the event source |
| `id` | string | Unique event ID (UUID v4) |
| `time` | string | ISO 8601 timestamp of event occurrence |
| `subject` | string | Task ID the event relates to |
| `datacontenttype` | string | Always "application/json" |
| `dataschema` | string | URI to JSON Schema for data payload |
| `data` | object | Event-specific payload (see below) |
| `correlation_id` | string | UUID linking related events |
| `user_id` | string | User who performed the action |
| `traceparent` | string | W3C trace context for distributed tracing |

---

## Event Types

### TASK_CREATED

**Topic**: `task-created`

**Data Payload**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440003",
  "action": "created",
  "before": null,
  "after": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "550e8400-e29b-41d4-a716-446655440003",
    "title": "Buy groceries",
    "description": "Buy milk, eggs, and bread",
    "priority": 2,
    "priority_label": "High",
    "due_date": "2026-02-25T10:00:00.000Z",
    "completed": false,
    "tags": [
      {"id": "tag-uuid", "name": "shopping", "color": "#3B82F6"}
    ],
    "recurrence_rule": {
      "id": "rr-uuid",
      "frequency": "WEEKLY",
      "interval": 1,
      "days_of_week": [1, 3, 5]
    },
    "created_at": "2026-02-18T12:00:00.000Z",
    "updated_at": "2026-02-18T12:00:00.000Z"
  }
}
```

---

### TASK_UPDATED

**Topic**: `task-updated`

**Data Payload**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440003",
  "action": "updated",
  "changed_fields": ["title", "priority", "due_date"],
  "before": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "priority": 2,
    "due_date": "2026-02-25T10:00:00.000Z",
    "updated_at": "2026-02-18T12:00:00.000Z"
  },
  "after": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries and pharmacy items",
    "priority": 3,
    "due_date": "2026-02-26T10:00:00.000Z",
    "updated_at": "2026-02-18T14:00:00.000Z"
  }
}
```

---

### TASK_COMPLETED

**Topic**: `task-completed`

**Data Payload**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440003",
  "action": "completed",
  "before": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "completed": false,
    "updated_at": "2026-02-18T12:00:00.000Z"
  },
  "after": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "completed": true,
    "completed_at": "2026-02-18T15:00:00.000Z",
    "updated_at": "2026-02-18T15:00:00.000Z"
  },
  "recurrence": {
    "is_recurring": true,
    "next_task_id": "550e8400-e29b-41d4-a716-446655440004",
    "next_due_date": "2026-03-04T10:00:00.000Z"
  }
}
```

---

### TASK_DELETED

**Topic**: `task-deleted`

**Data Payload**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440003",
  "action": "deleted",
  "before": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "completed": false,
    "deleted": true
  },
  "after": null
}
```

---

### TASK_RECURRED

**Topic**: `task-completed` (same as TASK_COMPLETED)

**Data Payload**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440003",
  "action": "recurred",
  "before": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "completed": true,
    "recurrence_rule_id": "rr-uuid"
  },
  "after": null,
  "recurrence": {
    "is_recurring": true,
    "original_task_id": "550e8400-e29b-41d4-a716-446655440000",
    "new_task_id": "550e8400-e29b-41d4-a716-446655440004",
    "new_task": {
      "id": "550e8400-e29b-41d4-a716-446655440004",
      "user_id": "550e8400-e29b-41d4-a716-446655440003",
      "title": "Buy groceries",
      "priority": 2,
      "due_date": "2026-03-04T10:00:00.000Z",
      "completed": false,
      "recurrence_rule_id": "rr-uuid",
      "created_at": "2026-02-18T15:00:00.000Z"
    }
  }
}
```

---

## Consumer Groups

### real-time-sync

**Purpose**: Broadcast task changes to connected WebSocket clients

**Subscribed Topics**: All task topics

**Processing**:
1. Consume event from Kafka
2. Extract task_id and user_id
3. Find all WebSocket connections for user_id
4. Broadcast event to connected clients
5. Acknowledge event

**Offset Strategy**: Commit after successful broadcast

---

### audit-log

**Purpose**: Persist events to database for audit trail

**Subscribed Topics**: All task topics

**Processing**:
1. Consume event from Kafka
2. Transform CloudEvents envelope to TaskEvent entity
3. Insert into `task_event` table
4. Acknowledge event

**Offset Strategy**: Commit after database insert

---

### notification-service

**Purpose**: Send reminders and notifications

**Subscribed Topics**: `task-created`, `task-completed`

**Processing**:
1. Consume event from Kafka
2. Check if event triggers notifications
3. Send email/push notifications
4. Update reminder `is_sent` flag
5. Acknowledge event

**Offset Strategy**: Commit after notification sent

---

## Error Handling

### Dead Letter Queue

Events that fail processing after 3 retries are sent to DLQ:
```
task-events-dlq
```

**DLQ Event Schema**:
```json
{
  "original_event": { /* full CloudEvents envelope */ },
  "error": {
    "message": "Failed to process event",
    "stack_trace": "...",
    "retry_count": 3
  },
  "failed_at": "2026-02-18T12:00:00.000Z",
  "topic": "task-created",
  "partition": 1,
  "offset": 12345
}
```

### Retry Strategy

| Attempt | Delay | Backoff |
|---------|-------|---------|
| 1 | Immediate | - |
| 2 | 5 seconds | Linear |
| 3 | 30 seconds | Linear |
| DLQ | - | - |

---

## Schema Evolution

### Versioning Strategy

Schemas are versioned via `dataschema` URI:
```
https://todo.app/schemas/task-created-v1.json
https://todo.app/schemas/task-created-v2.json
```

### Backward Compatibility Rules

1. **Adding fields**: Always optional with default values
2. **Removing fields**: Deprecated first, removed in next major version
3. **Changing types**: Not allowed; create new field with different name
4. **Enum values**: Additive only; never remove or rename

### Schema Registry

Schemas are registered in Kafka Schema Registry:
```bash
# Register schema
curl -X POST http://schema-registry:8081/subjects/task-created-value/versions \
  -H "Content-Type: application/json" \
  -d @task-created-schema.json
```

---

## Monitoring

### Metrics to Track

| Metric | Type | Description |
|--------|------|-------------|
| `kafka_events_published_total` | Counter | Total events published by type |
| `kafka_events_consumed_total` | Counter | Total events consumed by consumer group |
| `kafka_events_dlq_total` | Counter | Events sent to DLQ |
| `kafka_consumer_lag` | Gauge | Consumer lag per partition |
| `kafka_event_processing_duration_seconds` | Histogram | Event processing time |

### Alerting Thresholds

| Alert | Condition | Severity |
|-------|-----------|----------|
| High DLQ rate | DLQ events > 10/minute | Warning |
| Consumer lag | Lag > 1000 messages | Warning |
| Processing latency | p99 > 5 seconds | Critical |
| No events | 0 events in 5 minutes | Warning |
