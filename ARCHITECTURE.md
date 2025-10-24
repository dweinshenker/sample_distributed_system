# Distributed System Architecture

## Overview

This is a sample distributed system demonstrating microservices architecture with the following components:

1. **HTTP Gateway Service** - REST API endpoint for client requests
2. **Business Logic Service** - RPC-based service handling core business operations
3. **PostgreSQL Database** - Persistent data storage

## Architecture Diagram

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────────────┐
│  Gateway Service    │
│   (Port 8080)       │
│   - HTTP API        │
│   - Request routing │
└──────┬──────────────┘
       │ gRPC
       ▼
┌─────────────────────┐
│ Business Logic      │
│   Service           │
│   (Port 50051)      │
│   - gRPC Server     │
│   - Business rules  │
└──────┬──────────────┘
       │ SQL
       ▼
┌─────────────────────┐
│  PostgreSQL DB      │
│   (Port 5432)       │
│   - Data storage    │
└─────────────────────┘
```

## Component Details

### 1. Gateway Service (HTTP API)
- **Technology**: Python + Flask
- **Port**: 8080
- **Responsibilities**:
  - Exposes REST endpoints to clients
  - Validates incoming HTTP requests
  - Routes requests to Business Logic Service via gRPC
  - Returns HTTP responses to clients

**Endpoints**:
- `POST /api/users` - Create a new user
- `GET /api/users/{id}` - Retrieve user by ID
- `GET /health` - Health check endpoint

### 2. Business Logic Service (RPC)
- **Technology**: Python + gRPC
- **Port**: 50051
- **Responsibilities**:
  - Implements core business logic
  - Handles data validation and processing
  - Communicates with the database
  - Exposes gRPC interface for inter-service communication

**RPC Methods**:
- `CreateUser(UserRequest) -> UserResponse`
- `GetUser(GetUserRequest) -> UserResponse`

### 3. Database
- **Technology**: PostgreSQL 15
- **Port**: 5432
- **Schema**:
  - `users` table with fields: id, name, email, created_at

## Communication Patterns

### HTTP Gateway → Business Logic
- Protocol: gRPC (HTTP/2)
- Serialization: Protocol Buffers
- Benefits: Type safety, efficient binary protocol, streaming support

### Business Logic → Database
- Protocol: PostgreSQL wire protocol
- Library: psycopg2
- Connection pooling for performance

## Data Flow Example

1. Client sends `POST /api/users` with JSON payload
2. Gateway service receives HTTP request
3. Gateway validates request and creates gRPC call to Business Logic service
4. Business Logic service processes request and inserts data into PostgreSQL
5. Business Logic returns gRPC response
6. Gateway converts gRPC response to HTTP JSON response
7. Client receives HTTP 201 Created response

## Deployment

All services run in Docker containers orchestrated by Docker Compose:
- Isolated networking
- Service discovery via container names
- Health checks for reliability
- Volume persistence for database

## Benefits of This Architecture

1. **Separation of Concerns**: Each service has a single responsibility
2. **Technology Flexibility**: Services can use different tech stacks
3. **Scalability**: Services can be scaled independently
4. **Resilience**: Failure in one service doesn't crash the entire system
5. **Development Velocity**: Teams can work on services independently
6. **Testing**: Each component can be tested in isolation

## Local Development Setup

See [README.md](README.md) for setup instructions.
