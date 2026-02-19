# API Contracts: Advanced Todo Features

**Feature**: 005-advanced-features-kafka-dapr
**Date**: 2026-02-18
**Purpose**: Define RESTful API endpoints for advanced todo features

---

## Overview

This document extends the existing API from Phase I & II with new endpoints for advanced features. All endpoints require JWT authentication.

### Authentication

All requests must include:
```
Authorization: Bearer <jwt_token>
```

### Base URL

```
http://localhost:8000/api
```

### Response Format

**Success**:
```json
{
  "data": { /* response payload */ },
  "message": "Success message"
}
```

**Error**:
```json
{
  "detail": "Error message",
  "error_code": "ERROR_CODE"
}
```

---

## Task Endpoints (Extended)

### Create Task

**Endpoint**: `POST /{user_id}/tasks`

**Request**:
```json
{
  "title": "Buy groceries",
  "description": "Buy milk, eggs, and bread",
  "priority": 2,
  "due_date": "2026-02-25T10:00:00Z",
  "tag_ids": ["tag-uuid-1", "tag-uuid-2"],
  "recurrence": {
    "frequency": "WEEKLY",
    "interval": 1,
    "days_of_week": [1, 3, 5],
    "end_date": "2026-12-31T23:59:59Z"
  },
  "reminder": {
    "datetime": "2026-02-25T09:00:00Z",
    "delivery_method": "in_app",
    "message": "Time to buy groceries!"
  }
}
```

**Response** (201 Created):
```json
{
  "id": "task-uuid",
  "user_id": "user-uuid",
  "title": "Buy groceries",
  "description": "Buy milk, eggs, and bread",
  "priority": 2,
  "priority_label": "High",
  "due_date": "2026-02-25T10:00:00Z",
  "completed": false,
  "tags": [
    {"id": "tag-uuid-1", "name": "shopping", "color": "#3B82F6"},
    {"id": "tag-uuid-2", "name": "personal", "color": "#10B981"}
  ],
  "recurrence_rule": {
    "id": "rr-uuid",
    "frequency": "WEEKLY",
    "interval": 1,
    "days_of_week": [1, 3, 5],
    "end_date": "2026-12-31T23:59:59Z"
  },
  "reminder": {
    "id": "rem-uuid",
    "datetime": "2026-02-25T09:00:00Z",
    "delivery_method": "in_app",
    "is_sent": false
  },
  "created_at": "2026-02-18T12:00:00Z",
  "updated_at": "2026-02-18T12:00:00Z"
}
```

**Errors**:
- `400 Bad Request` - Invalid input data
- `401 Unauthorized` - Missing or invalid JWT token
- `403 Forbidden` - User ID mismatch
- `409 Conflict` - Tag not found or doesn't belong to user

---

### Get Tasks (with Filters and Sort)

**Endpoint**: `GET /{user_id}/tasks`

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `priority` | int | Filter by priority (0-3) |
| `tag_id` | string | Filter by tag UUID |
| `completed` | bool | Filter by completion status |
| `due_date_from` | datetime | Filter tasks due after this date |
| `due_date_to` | datetime | Filter tasks due before this date |
| `search` | string | Full-text search query |
| `sort_by` | string | Sort field: `due_date`, `priority`, `created_at`, `title` |
| `sort_order` | string | Sort order: `asc`, `desc` (default: `desc`) |
| `page` | int | Page number for pagination (default: 1) |
| `page_size` | int | Items per page (default: 20, max: 100) |

**Example Request**:
```
GET /{user_id}/tasks?priority=2&completed=false&sort_by=due_date&sort_order=asc&page=1&page_size=20
```

**Response** (200 OK):
```json
{
  "data": [
    {
      "id": "task-uuid",
      "user_id": "user-uuid",
      "title": "Buy groceries",
      "priority": 2,
      "priority_label": "High",
      "due_date": "2026-02-25T10:00:00Z",
      "completed": false,
      "tags": [{"id": "tag-uuid", "name": "shopping", "color": "#3B82F6"}],
      "created_at": "2026-02-18T12:00:00Z",
      "updated_at": "2026-02-18T12:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 45,
    "total_pages": 3
  }
}
```

---

### Get Task by ID

**Endpoint**: `GET /{user_id}/tasks/{task_id}`

**Response** (200 OK):
```json
{
  "id": "task-uuid",
  "user_id": "user-uuid",
  "title": "Buy groceries",
  "description": "Buy milk, eggs, and bread",
  "priority": 2,
  "priority_label": "High",
  "due_date": "2026-02-25T10:00:00Z",
  "completed": false,
  "tags": [
    {"id": "tag-uuid-1", "name": "shopping", "color": "#3B82F6"}
  ],
  "recurrence_rule": {
    "id": "rr-uuid",
    "frequency": "WEEKLY",
    "interval": 1
  },
  "reminders": [
    {
      "id": "rem-uuid",
      "datetime": "2026-02-25T09:00:00Z",
      "delivery_method": "in_app",
      "is_sent": false
    }
  ],
  "created_at": "2026-02-18T12:00:00Z",
  "updated_at": "2026-02-18T12:00:00Z"
}
```

**Errors**:
- `404 Not Found` - Task not found or user doesn't have access

---

### Update Task

**Endpoint**: `PUT /{user_id}/tasks/{task_id}`

**Request**:
```json
{
  "title": "Buy groceries and pharmacy items",
  "description": "Buy milk, eggs, bread, and visit pharmacy",
  "priority": 3,
  "due_date": "2026-02-26T10:00:00Z",
  "tag_ids": ["tag-uuid-1", "tag-uuid-3"]
}
```

**Response** (200 OK):
```json
{
  "id": "task-uuid",
  "user_id": "user-uuid",
  "title": "Buy groceries and pharmacy items",
  "priority": 3,
  "priority_label": "Urgent",
  "due_date": "2026-02-26T10:00:00Z",
  "tags": [
    {"id": "tag-uuid-1", "name": "shopping", "color": "#3B82F6"},
    {"id": "tag-uuid-3", "name": "health", "color": "#EF4444"}
  ],
  "updated_at": "2026-02-18T14:00:00Z"
}
```

**Errors**:
- `404 Not Found` - Task not found
- `409 Conflict` - Concurrent modification detected (optimistic locking)
- `400 Bad Request` - Invalid input data

---

### Toggle Task Completion

**Endpoint**: `PATCH /{user_id}/tasks/{task_id}/complete`

**Response** (200 OK):
```json
{
  "id": "task-uuid",
  "completed": true,
  "updated_at": "2026-02-18T15:00:00Z"
}
```

**Note**: For recurring tasks, this creates a new instance with the next occurrence date.

---

### Delete Task

**Endpoint**: `DELETE /{user_id}/tasks/{task_id}`

**Response** (204 No Content)

**Errors**:
- `404 Not Found` - Task not found

---

## Tag Endpoints (New)

### Create Tag

**Endpoint**: `POST /{user_id}/tags`

**Request**:
```json
{
  "name": "shopping",
  "color": "#3B82F6"
}
```

**Response** (201 Created):
```json
{
  "id": "tag-uuid",
  "user_id": "user-uuid",
  "name": "shopping",
  "color": "#3B82F6",
  "created_at": "2026-02-18T12:00:00Z"
}
```

**Errors**:
- `409 Conflict` - Tag with same name already exists (case-insensitive)

---

### Get Tags

**Endpoint**: `GET /{user_id}/tags`

**Response** (200 OK):
```json
{
  "data": [
    {
      "id": "tag-uuid",
      "user_id": "user-uuid",
      "name": "shopping",
      "color": "#3B82F6",
      "task_count": 5,
      "created_at": "2026-02-18T12:00:00Z"
    }
  ]
}
```

---

### Update Tag

**Endpoint**: `PUT /{user_id}/tags/{tag_id}`

**Request**:
```json
{
  "name": "groceries",
  "color": "#10B981"
}
```

**Response** (200 OK)

**Errors**:
- `409 Conflict` - New name conflicts with existing tag

---

### Delete Tag

**Endpoint**: `DELETE /{user_id}/tags/{tag_id}`

**Response** (204 No Content)

**Note**: This removes the tag from all associated tasks (cascade delete).

---

## Search Endpoint (New)

### Advanced Search

**Endpoint**: `GET /{user_id}/tasks/search`

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | string | Search query (required) |
| `priority` | int | Filter by priority |
| `tag_id` | string | Filter by tag |
| `completed` | bool | Filter by status |
| `due_date_from` | datetime | Filter by due date range |
| `due_date_to` | datetime | Filter by due date range |

**Example Request**:
```
GET /{user_id}/tasks/search?q=groceries&priority=2&tag_id=tag-uuid&completed=false
```

**Response** (200 OK):
```json
{
  "data": [
    {
      "id": "task-uuid",
      "title": "Buy groceries",
      "description": "Buy milk, eggs, and bread",
      "priority": 2,
      "priority_label": "High",
      "due_date": "2026-02-25T10:00:00Z",
      "tags": [{"id": "tag-uuid", "name": "shopping", "color": "#3B82F6"}],
      "search_rank": 0.95
    }
  ],
  "query": "groceries",
  "total_results": 3
}
```

---

## Reminder Endpoints (New)

### Create Reminder

**Endpoint**: `POST /{user_id}/tasks/{task_id}/reminders`

**Request**:
```json
{
  "datetime": "2026-02-25T09:00:00Z",
  "delivery_method": "email",
  "message": "Don't forget to buy groceries!"
}
```

**Response** (201 Created):
```json
{
  "id": "rem-uuid",
  "task_id": "task-uuid",
  "user_id": "user-uuid",
  "datetime": "2026-02-25T09:00:00Z",
  "delivery_method": "email",
  "is_sent": false,
  "message": "Don't forget to buy groceries!",
  "created_at": "2026-02-18T12:00:00Z"
}
```

**Errors**:
- `400 Bad Request` - Invalid datetime (must be in future)

---

### Delete Reminder

**Endpoint**: `DELETE /{user_id}/tasks/{task_id}/reminders/{reminder_id}`

**Response** (204 No Content)

---

## Event Endpoints (New)

### Get Task Events (Audit Log)

**Endpoint**: `GET /{user_id}/tasks/{task_id}/events`

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `event_type` | string | Filter by event type |
| `from_date` | datetime | Filter events after this date |
| `to_date` | datetime | Filter events before this date |

**Response** (200 OK):
```json
{
  "data": [
    {
      "id": "event-uuid",
      "task_id": "task-uuid",
      "user_id": "user-uuid",
      "event_type": "TASK_CREATED",
      "correlation_id": "corr-uuid",
      "before_state": null,
      "after_state": {
        "id": "task-uuid",
        "title": "Buy groceries",
        "priority": 2,
        "due_date": "2026-02-25T10:00:00Z"
      },
      "occurred_at": "2026-02-18T12:00:00Z"
    },
    {
      "id": "event-uuid-2",
      "task_id": "task-uuid",
      "user_id": "user-uuid",
      "event_type": "TASK_UPDATED",
      "correlation_id": "corr-uuid-2",
      "before_state": {
        "priority": 2,
        "title": "Buy groceries"
      },
      "after_state": {
        "priority": 3,
        "title": "Buy groceries urgently"
      },
      "occurred_at": "2026-02-18T14:00:00Z"
    }
  ]
}
```

---

## WebSocket Endpoint (New)

### Real-Time Task Updates

**Endpoint**: `WS /{user_id}/ws/tasks`

**Authentication**: JWT token via query parameter or subprotocol
```
WS /{user_id}/ws/tasks?token=<jwt_token>
```

**Client → Server Messages**:

1. **Subscribe**:
   ```json
   {
     "type": "subscribe",
     "task_ids": ["task-uuid-1", "task-uuid-2"]
   }
   ```

2. **Subscribe to all**:
   ```json
   {
     "type": "subscribe_all"
   }
   ```

3. **Unsubscribe**:
   ```json
   {
     "type": "unsubscribe",
     "task_ids": ["task-uuid-1"]
   }
   ```

4. **Ping** (keep-alive):
   ```json
   {
     "type": "ping"
   }
   ```

**Server → Client Messages**:

1. **Task Created**:
   ```json
   {
     "type": "task_created",
     "data": { /* full task object */ },
     "timestamp": "2026-02-18T12:00:00Z"
   }
   ```

2. **Task Updated**:
   ```json
   {
     "type": "task_updated",
     "data": { /* full task object */ },
     "timestamp": "2026-02-18T12:00:00Z"
   }
   ```

3. **Task Deleted**:
   ```json
   {
     "type": "task_deleted",
     "task_id": "task-uuid",
     "timestamp": "2026-02-18T12:00:00Z"
   }
   ```

4. **Pong** (keep-alive response):
   ```json
   {
     "type": "pong"
   }
   ```

**Errors**:
- `401 Unauthorized` - Invalid or missing JWT token
- `403 Forbidden` - User ID mismatch

---

## Error Codes

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `INVALID_INPUT` | 400 | Request body validation failed |
| `INVALID_TOKEN` | 401 | JWT token is invalid or expired |
| `USER_MISMATCH` | 403 | Authenticated user doesn't match URL user_id |
| `NOT_FOUND` | 404 | Resource not found |
| `TAG_NOT_FOUND` | 404 | Tag doesn't exist |
| `TASK_NOT_FOUND` | 404 | Task doesn't exist |
| `TAG_CONFLICT` | 409 | Tag name already exists |
| `CONCURRENT_MODIFICATION` | 409 | Task was modified by another request |
| `INTERNAL_ERROR` | 500 | Internal server error |

---

## Rate Limiting

| Endpoint | Limit | Window |
|----------|-------|--------|
| `POST /tasks` | 100 requests | 1 minute |
| `GET /tasks` | 200 requests | 1 minute |
| `GET /tasks/search` | 60 requests | 1 minute |
| `WS /ws/tasks` | 1000 messages | 1 minute |

**Rate Limit Headers**:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1645200000
```

**Response on Rate Limit Exceeded** (429 Too Many Requests):
```json
{
  "detail": "Rate limit exceeded",
  "retry_after": 60
}
```

---

## Versioning

API version is included in the response header:
```
X-API-Version: 2.0.0
```

Breaking changes will increment the major version. The API supports versioning via URL path:
```
/api/v2/{user_id}/tasks
```

---

## OpenAPI Specification

The full OpenAPI 3.0 specification is available at:
```
GET /docs
GET /openapi.json
```
