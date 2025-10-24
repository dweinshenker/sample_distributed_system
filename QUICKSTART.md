# Quick Start Guide

## Get the System Running in 3 Steps

### Step 1: Start the System
```bash
docker-compose up --build -d
```

This will:
- Build the Gateway and Business Logic services
- Pull and start PostgreSQL database
- Create a Docker network for inter-service communication
- Initialize the database schema

**Wait 10-15 seconds** for all services to fully initialize.

### Step 2: Verify It's Working
```bash
curl http://localhost:8080/health
```

You should see:
```json
{"status": "healthy", "service": "gateway"}
```

### Step 3: Run the Test Suite
```bash
./test_system.sh
```

This runs a comprehensive integration test that validates the entire system.

---

## Manual Testing

### Create a User
```bash
curl -X POST http://localhost:8080/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Johnson", "email": "alice@example.com"}'
```

**Response:**
```json
{
  "id": 1,
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "created_at": "2025-10-23T10:30:00"
}
```

### Get a User
```bash
curl http://localhost:8080/api/users/1
```

**Response:**
```json
{
  "id": 1,
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "created_at": "2025-10-23T10:30:00"
}
```

---

## Viewing Logs

### All Services
```bash
docker-compose logs -f
```

### Specific Service
```bash
docker-compose logs -f gateway
docker-compose logs -f business-logic
docker-compose logs -f database
```

---

## Stopping the System

### Stop (preserves data)
```bash
docker-compose down
```

### Stop and Remove All Data
```bash
docker-compose down -v
```

---

## Troubleshooting

### Services won't start?
```bash
# Clean everything and start fresh
docker-compose down -v
docker-compose up --build
```

### Check service status
```bash
docker-compose ps
```

### Access the database directly
```bash
docker exec -it distributed_system_db psql -U postgres -d users_db
```

Then run SQL:
```sql
SELECT * FROM users;
\q  -- to exit
```

---

## What's Happening Under the Hood

When you create a user with the curl command:

1. **HTTP Request** → Gateway Service (port 8080)
   - Flask receives the JSON payload
   - Validates the request

2. **gRPC Call** → Business Logic Service (port 50051)
   - Gateway converts HTTP to gRPC
   - Sends CreateUser RPC request

3. **Database Operation** → PostgreSQL (port 5432)
   - Business Logic validates data
   - Inserts user into `users` table

4. **Response Chain** ← Back to Client
   - Database returns the new user
   - Business Logic sends gRPC response
   - Gateway converts to HTTP JSON
   - Client receives HTTP 201 Created

---

## Next Steps

See [README.md](README.md) for:
- Full documentation
- Architecture details
- Development instructions
- Learning resources

See [ARCHITECTURE.md](ARCHITECTURE.md) for:
- System design overview
- Component responsibilities
- Communication patterns
- Data flow diagrams
