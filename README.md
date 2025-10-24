# Sample Distributed System

A complete example of a microservices-based distributed system demonstrating modern architectural patterns for learning and testing purposes.

## Overview

This project demonstrates a production-like distributed system with:

- **Gateway Service**: HTTP REST API (Python + Flask)
- **Business Logic Service**: gRPC server (Python + gRPC)
- **Database**: PostgreSQL 15

The system implements a simple user management API to demonstrate communication patterns between services.

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture documentation.

```
Client → Gateway (HTTP) → Business Logic (gRPC) → Database (PostgreSQL)
```

## Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- curl (for testing)
- Bash shell (for running test scripts)

## Quick Start

### 1. Clone or navigate to the project directory

```bash
cd sample_distributed_system
```

### 2. Start the system

```bash
docker-compose up --build
```

This command will:
- Build Docker images for Gateway and Business Logic services
- Pull PostgreSQL image
- Start all three services
- Create the necessary database schema

**Expected output:**
```
distributed_system_db              | database system is ready to accept connections
distributed_system_business_logic  | Business Logic Service is ready to accept requests
distributed_system_gateway         | Running on http://0.0.0.0:8080
```

### 3. Verify the system is running

In a new terminal window:

```bash
curl http://localhost:8080/health
```

**Expected response:**
```json
{"status": "healthy", "service": "gateway"}
```

### 4. Run the integration tests

```bash
./test_system.sh
```

This will run a comprehensive test suite that validates the entire system.

## Usage Examples

### Create a User

```bash
curl -X POST http://localhost:8080/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Johnson", "email": "alice@example.com"}'
```

**Response (HTTP 201):**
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

**Response (HTTP 200):**
```json
{
  "id": 1,
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "created_at": "2025-10-23T10:30:00"
}
```

### Error Handling Examples

**Non-existent user:**
```bash
curl http://localhost:8080/api/users/99999
```

**Response (HTTP 404):**
```json
{"error": "User not found"}
```

**Duplicate email:**
```bash
curl -X POST http://localhost:8080/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Bob", "email": "alice@example.com"}'
```

**Response (HTTP 400):**
```json
{"error": "Email already exists"}
```

## Project Structure

```
sample_distributed_system/
├── ARCHITECTURE.md           # Detailed architecture documentation
├── README.md                 # This file
├── docker-compose.yml        # Container orchestration
├── test_system.sh           # Integration test script
├── proto/
│   └── user_service.proto   # gRPC service definition
├── gateway/
│   ├── Dockerfile           # Gateway container definition
│   ├── requirements.txt     # Python dependencies
│   └── app.py              # Flask HTTP API server
└── business-logic/
    ├── Dockerfile           # Business logic container definition
    ├── requirements.txt     # Python dependencies
    └── server.py           # gRPC server implementation
```

## Service Details

### Gateway Service (HTTP API)

- **Port**: 8080
- **Framework**: Flask
- **Endpoints**:
  - `GET /health` - Health check
  - `POST /api/users` - Create user
  - `GET /api/users/{id}` - Get user

### Business Logic Service (gRPC)

- **Port**: 50051
- **Framework**: gRPC
- **Methods**:
  - `CreateUser` - Create new user
  - `GetUser` - Retrieve user by ID

### Database

- **Port**: 5432
- **Type**: PostgreSQL 15
- **Database**: users_db
- **Credentials**: postgres/postgres (for local development only)

## Development

### Viewing Logs

**All services:**
```bash
docker-compose logs -f
```

**Specific service:**
```bash
docker-compose logs -f gateway
docker-compose logs -f business-logic
docker-compose logs -f database
```

### Stopping the System

```bash
docker-compose down
```

### Stopping and Removing Data

```bash
docker-compose down -v
```

This removes all containers, networks, and volumes (including the database data).

### Rebuilding After Changes

```bash
docker-compose up --build
```

### Accessing the Database Directly

```bash
docker exec -it distributed_system_db psql -U postgres -d users_db
```

**Example queries:**
```sql
-- View all users
SELECT * FROM users;

-- Count users
SELECT COUNT(*) FROM users;

-- Exit
\q
```

## Testing

### Automated Tests

Run the full integration test suite:

```bash
./test_system.sh
```

The test script validates:
- Service health
- User creation
- User retrieval
- Error handling
- Database constraints

### Manual Testing

You can also use tools like:
- **curl** (command line)
- **Postman** (GUI)
- **HTTPie** (command line)
- **Insomnia** (GUI)

## Troubleshooting

### Services Not Starting

**Check if ports are already in use:**
```bash
lsof -i :8080  # Gateway
lsof -i :50051 # Business Logic
lsof -i :5432  # Database
```

**View service logs:**
```bash
docker-compose logs
```

### Database Connection Issues

The Business Logic service has retry logic built-in. If you see connection errors, wait a few seconds for the database to fully initialize.

### Rebuilding from Scratch

```bash
docker-compose down -v
docker-compose up --build
```

## Learning Points

This project demonstrates several key distributed systems concepts:

1. **Service Separation**: Different services with different responsibilities
2. **Inter-Service Communication**: HTTP and gRPC protocols
3. **Data Persistence**: Database integration
4. **Containerization**: Docker and Docker Compose
5. **Service Discovery**: Container networking
6. **Health Checks**: Service monitoring
7. **Error Handling**: Graceful failure handling
8. **API Design**: REST and RPC patterns

## Next Steps for Learning

Consider extending this system to explore:

1. **Service Mesh**: Add Istio or Linkerd
2. **Observability**: Add logging (ELK), metrics (Prometheus), tracing (Jaeger)
3. **Authentication**: Add JWT or OAuth
4. **Caching**: Add Redis layer
5. **Message Queue**: Add RabbitMQ or Kafka for async communication
6. **Load Balancing**: Add multiple instances with nginx
7. **CI/CD**: Add GitHub Actions or Jenkins pipeline
8. **Kubernetes**: Deploy to a k8s cluster
9. **API Gateway**: Add Kong or API Gateway pattern
10. **Testing**: Add unit tests, integration tests, load tests

## Resources

- [Docker Documentation](https://docs.docker.com/)
- [gRPC Documentation](https://grpc.io/docs/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Microservices Patterns](https://microservices.io/)

## License

This is a sample project for educational purposes. Feel free to use and modify as needed.

## Support

This project is designed for learning. For questions or issues, review the logs and architecture documentation.
