# Local Development Setup

Quick guide to run Kafka, PostgreSQL, and Redis locally for development.

---

## 🚀 Quick Start

### Start All Services

```bash
# Navigate to project root
cd /mnt/c/Users/Shoaib\ Computers/Desktop/Hackathon\ -2/Phase\ -V

# Start services (PostgreSQL, Kafka, Redis)
./start-local.sh
```

### Stop All Services

```bash
./stop-local.sh
```

---

## 📦 What Runs

| Service | Port | Purpose |
|---------|------|---------|
| **PostgreSQL** | 5432 | Database |
| **Kafka** | 9092 | Event streaming |
| **Zookeeper** | 2181 | Required for Kafka |
| **Redis** | 6379 | Caching |

### Optional UI Tools

```bash
# Start with UI tools
docker-compose -f docker-compose.local.yml --profile ui up -d
```

| UI Tool | Port | URL |
|---------|------|-----|
| Kafka UI | 8080 | http://localhost:8080 |
| Redis Commander | 8081 | http://localhost:8081 |

---

## 🔧 Manual Commands

### Start Services

```bash
docker-compose -f docker-compose.local.yml up -d
```

### View Status

```bash
docker-compose -f docker-compose.local.yml ps
```

### View Logs

```bash
# All services
docker-compose -f docker-compose.local.yml logs -f

# Specific service
docker-compose -f docker-compose.local.yml logs -f kafka
```

### Stop Services

```bash
docker-compose -f docker-compose.local.yml down
```

### Reset Everything

```bash
# Stop and remove all containers and volumes
docker-compose -f docker-compose.local.yml down -v
```

---

## ✅ Verify Services

### PostgreSQL

```bash
# Connect to database
docker exec -it todo-postgres psql -U postgres -d todo_db

# Or from host
psql postgresql://postgres:postgres@localhost:5432/todo_db
```

### Kafka

```bash
# List topics
docker exec todo-kafka kafka-topics --bootstrap-server localhost:9092 --list

# Create topics (auto-created if not exist)
docker exec todo-kafka kafka-topics --create --bootstrap-server localhost:9092 \
  --topic task-created --partitions 1 --replication-factor 1

# View messages
docker exec todo-kafka kafka-console-consumer --bootstrap-server localhost:9092 \
  --topic task-created --from-beginning
```

### Redis

```bash
# Connect to Redis
docker exec -it todo-redis redis-cli

# Or from host
redis-cli -h localhost -p 6379

# Test connection
docker exec todo-redis redis-cli ping
```

---

## 🔗 Connection Strings

### Backend .env

```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/todo_db

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092

# Redis
REDIS_URL=redis://localhost:6379

# Dapr (Optional)
DAPR_HTTP_PORT=3500
DAPR_GRPC_PORT=50001
```

### Frontend .env.local

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

---

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Check what's using the port
lsof -i :5432
lsof -i :9092
lsof -i :6379

# Kill the process
kill -9 <PID>

# Or change ports in docker-compose.local.yml
```

### Services Won't Start

```bash
# Check Docker is running
docker info

# View service logs
docker-compose -f docker-compose.local.yml logs postgres
docker-compose -f docker-compose.local.yml logs kafka

# Restart specific service
docker-compose -f docker-compose.local.yml restart kafka
```

### Kafka Topics Not Created

```bash
# Topics are auto-created when first message is published
# Manually create if needed:
docker exec todo-kafka kafka-topics --create --bootstrap-server localhost:9092 \
  --topic task-created --partitions 1 --replication-factor 1

docker exec todo-kafka kafka-topics --create --bootstrap-server localhost:9092 \
  --topic task-updated --partitions 1 --replication-factor 1

docker exec todo-kafka kafka-topics --create --bootstrap-server localhost:9092 \
  --topic task-deleted --partitions 1 --replication-factor 1

docker exec todo-kafka kafka-topics --create --bootstrap-server localhost:9092 \
  --topic task-completed --partitions 1 --replication-factor 1
```

---

## 📝 Next Steps

After services are running:

1. **Initialize Database**
   ```bash
   cd backend
   python init_db.py
   ```

2. **Start Backend**
   ```bash
   cd backend
   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Start Frontend**
   ```bash
   cd frontend
   npm run dev
   ```

4. **Access Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

---

## 🎯 Tips

- **Kafka UI**: Use http://localhost:8080 to view topics and messages
- **Redis UI**: Use http://localhost:8081 to view cached data
- **Logs**: Tail all logs with `./start-local.sh logs -f`
- **Reset**: Use `docker-compose down -v` to completely reset data

---

**That's it! You're ready to develop locally.** 🚀
