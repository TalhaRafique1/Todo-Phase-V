# Quickstart: Advanced Todo Features

**Feature**: 005-advanced-features-kafka-dapr
**Date**: 2026-02-18
**Purpose**: Get started with advanced todo features development

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Apache Kafka (or Docker for local development)
- Dapr CLI (for local development)

---

## Local Development Setup

### 1. Clone and Navigate

```bash
cd /mnt/c/Users/Shoaib\ Computers/Desktop/Hackathon\ -2/Phase\ -V
git checkout 005-advanced-features-kafka-dapr
```

### 2. Start Infrastructure Services

```bash
# Start Kafka, PostgreSQL, Redis, and Dapr with Docker Compose
docker-compose up -d kafka postgres redis dapr
```

**Services Available**:
| Service | Port | Purpose |
|---------|------|---------|
| PostgreSQL | 5432 | Database |
| Kafka | 9092 | Event streaming |
| Kafka UI | 8080 | Kafka management UI |
| Redis | 6379 | Caching |
| Dapr Placement | 50005 | Dapr actor placement |

### 3. Initialize Dapr

```bash
# Initialize Dapr locally
dapr init

# Verify Dapr is running
dapr status -k
```

### 4. Configure Environment Variables

**Backend `.env`**:
```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/todo_db

# JWT Authentication
JWT_SECRET=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRY_HOURS=24

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
KAFKA_TOPIC_PREFIX=todo-

# Redis
REDIS_URL=redis://localhost:6379

# Dapr
DAPR_HTTP_PORT=3500
DAPR_GRPC_PORT=50001

# OpenAI (for AI chatbot)
OPENAI_API_KEY=your-openai-api-key
```

**Frontend `.env.local`**:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

### 5. Install Dependencies

**Backend**:
```bash
cd backend
pip install -r requirements.txt
# New dependencies for advanced features:
# - kafka-python
# - dapr-sdk
# - redis
# - apscheduler
```

**Frontend**:
```bash
cd frontend
npm install
# New dependencies for real-time sync:
# - websocket
# - @dapr/dapr (optional)
```

### 6. Run Database Migrations

```bash
# From project root
cd backend
python -m alembic upgrade head

# Or initialize fresh database
python init_db.py
```

### 7. Start Backend with Dapr

```bash
# From backend directory
dapr run --app-id todo-backend \
  --app-port 8000 \
  --dapr-http-port 3500 \
  --components-path ../dapr/components \
  -- uvicorn src.main:app --reload
```

### 8. Start Frontend

```bash
# From frontend directory
npm run dev
```

**Applications Running**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Dapr Dashboard: http://localhost:8080 (if installed)

---

## Testing the Features

### 1. Create a Task with Priority and Due Date

```bash
curl -X POST http://localhost:8000/api/{user_id}/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project proposal",
    "description": "Write and submit the project proposal document",
    "priority": 3,
    "due_date": "2026-02-25T17:00:00Z",
    "tag_ids": ["tag-uuid-1"]
  }'
```

### 2. Create a Tag

```bash
curl -X POST http://localhost:8000/api/{user_id}/tags \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "work",
    "color": "#3B82F6"
  }'
```

### 3. Search Tasks

```bash
curl -X GET "http://localhost:8000/api/{user_id}/tasks/search?q=project&priority=3" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4. Get Tasks with Filters

```bash
curl -X GET "http://localhost:8000/api/{user_id}/tasks?priority=2&completed=false&sort_by=due_date&sort_order=asc" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 5. Create a Recurring Task

```bash
curl -X POST http://localhost:8000/api/{user_id}/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Weekly team meeting",
    "priority": 2,
    "due_date": "2026-02-20T10:00:00Z",
    "recurrence": {
      "frequency": "WEEKLY",
      "interval": 1,
      "days_of_week": [4],
      "end_date": "2026-12-31T23:59:59Z"
    }
  }'
```

### 6. Set a Reminder

```bash
curl -X POST http://localhost:8000/api/{user_id}/tasks/{task_id}/reminders \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "datetime": "2026-02-25T09:00:00Z",
    "delivery_method": "in_app",
    "message": "Time to submit the project proposal!"
  }'
```

### 7. Connect to WebSocket for Real-Time Updates

```javascript
// In browser console or WebSocket client
const ws = new WebSocket('ws://localhost:8000/api/{user_id}/ws/tasks?token=YOUR_JWT_TOKEN');

ws.onmessage = (event) => {
  console.log('Real-time update:', JSON.parse(event.data));
};

// Subscribe to all task updates
ws.send(JSON.stringify({ type: 'subscribe_all' }));
```

---

## Kafka Topics Verification

```bash
# List Kafka topics
docker exec kafka-kafka-1 kafka-topics --bootstrap-server localhost:9092 --list

# Describe a topic
docker exec kafka-kafka-1 kafka-topics --bootstrap-server localhost:9092 --describe --topic task-created

# Consume messages from a topic
docker exec kafka-kafka-1 kafka-console-consumer --bootstrap-server localhost:9092 --topic task-created --from-beginning
```

**Expected Topics**:
- `task-created`
- `task-updated`
- `task-deleted`
- `task-completed`

---

## Dapr Components

### State Store Configuration

**File**: `dapr/components/statestore.yaml`
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
spec:
  type: state.postgresql
  version: v1
  metadata:
  - name: connectionString
    value: "postgresql://postgres:postgres@localhost:5432/todo_db?sslmode=disable"
```

### Pub/Sub Configuration

**File**: `dapr/components/pubsub.yaml`
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "localhost:9092"
```

---

## Common Development Tasks

### Run Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### View Logs

```bash
# Backend logs with Dapr
dapr logs --app-id todo-backend

# Docker logs
docker-compose logs -f postgres
docker-compose logs -f kafka
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it postgres psql -U postgres -d todo_db

# View tables
\dt

# Query tasks
SELECT * FROM task WHERE user_id = 'your-user-id';
```

### Reset Local Environment

```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Restart
docker-compose up -d
```

---

## Troubleshooting

### Issue: Kafka Connection Refused

**Solution**: Ensure Kafka is running and accessible:
```bash
docker-compose ps kafka
docker-compose logs kafka
```

### Issue: Dapr Sidecar Not Starting

**Solution**: Reinitialize Dapr:
```bash
dapr uninstall
dapr init
```

### Issue: Database Migration Fails

**Solution**: Check database is running and connection string is correct:
```bash
docker-compose ps postgres
psql $DATABASE_URL -c "SELECT 1"
```

### Issue: WebSocket Connection Fails

**Solution**: Verify JWT token is valid and not expired:
```bash
# Decode JWT token (use jwt.io or similar tool)
# Check 'exp' claim for expiration time
```

### Issue: Events Not Published to Kafka

**Solution**: Check Kafka topic exists and backend has correct configuration:
```bash
docker exec kafka-kafka-1 kafka-topics --bootstrap-server localhost:9092 --list
docker-compose logs backend | grep kafka
```

---

## Next Steps

1. **Review API Documentation**: http://localhost:8000/docs
2. **Read Full Specifications**: See `spec.md` in this directory
3. **Review Data Model**: See `data-model.md` for entity details
4. **Check Event Contracts**: See `contracts/event-contracts.md` for Kafka schemas
5. **Start Implementing**: Run `/sp.tasks` to break down implementation tasks

---

## Production Deployment

For production deployment, see the Helm chart in `helm-chart/` directory:

```bash
# Deploy to Kubernetes
helm install todo-app ./helm-chart -f values-production.yaml
```

**Production Considerations**:
- Use managed Kafka (Confluent Cloud, AWS MSK)
- Use managed PostgreSQL (Neon, AWS RDS)
- Configure Dapr for Kubernetes (not local mode)
- Set up monitoring and alerting (Prometheus, Grafana)
- Configure horizontal pod autoscaling
- Enable TLS for all communications
