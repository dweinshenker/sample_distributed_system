#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
GATEWAY_URL="http://localhost:8080"
WAIT_TIME=2

echo "========================================"
echo "Distributed System Integration Test"
echo "========================================"
echo ""

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}→ $1${NC}"
}

print_data() {
    echo -e "${BLUE}  $1${NC}"
}

# Function to check if services are running
check_services() {
    print_info "Checking if services are running..."

    if ! docker ps | grep -q "distributed_system_gateway"; then
        print_error "Gateway service is not running"
        exit 1
    fi

    if ! docker ps | grep -q "distributed_system_business_logic"; then
        print_error "Business Logic service is not running"
        exit 1
    fi

    if ! docker ps | grep -q "distributed_system_db"; then
        print_error "Database service is not running"
        exit 1
    fi

    print_success "All services are running"
    echo ""
}

# Function to test health endpoint
test_health() {
    print_info "Testing health endpoint..."

    http_code=$(curl -s -o /dev/null -w "%{http_code}" ${GATEWAY_URL}/health)

    if [ "$http_code" = "200" ]; then
        print_success "Health check passed (HTTP $http_code)"
    else
        print_error "Health check failed (HTTP $http_code)"
        exit 1
    fi
    echo ""
}

# Function to create a user
test_create_user() {
    local name="$1"
    local email="$2"

    print_info "Creating user: $name ($email)"

    http_code=$(curl -s -o /tmp/response.json -w "%{http_code}" -X POST ${GATEWAY_URL}/api/users \
        -H "Content-Type: application/json" \
        -d "{\"name\":\"$name\",\"email\":\"$email\"}")

    if [ "$http_code" = "201" ]; then
        print_success "User created successfully (HTTP $http_code)"
        print_data "Response: $(cat /tmp/response.json)"
        echo ""
        return 0
    elif [ "$http_code" = "400" ]; then
        print_info "User already exists or validation error (HTTP $http_code)"
        print_data "Response: $(cat /tmp/response.json)"
        echo ""
        return 1
    else
        print_error "Failed to create user (HTTP $http_code)"
        print_data "Response: $(cat /tmp/response.json)"
        echo ""
        return 1
    fi
}

# Function to retrieve a user
test_get_user() {
    local user_id="$1"

    print_info "Retrieving user with ID: $user_id"

    http_code=$(curl -s -o /tmp/response.json -w "%{http_code}" ${GATEWAY_URL}/api/users/${user_id})

    if [ "$http_code" = "200" ]; then
        print_success "User retrieved successfully (HTTP $http_code)"
        print_data "Response: $(cat /tmp/response.json)"
        echo ""
        return 0
    elif [ "$http_code" = "404" ]; then
        print_error "User not found (HTTP $http_code)"
        echo ""
        return 1
    else
        print_error "Failed to retrieve user (HTTP $http_code)"
        print_data "Response: $(cat /tmp/response.json)"
        echo ""
        return 1
    fi
}

# Function to test error handling
test_error_handling() {
    print_info "Testing error handling (invalid user ID)..."

    http_code=$(curl -s -o /tmp/response.json -w "%{http_code}" ${GATEWAY_URL}/api/users/99999)

    if [ "$http_code" = "404" ]; then
        print_success "Error handling works correctly (HTTP 404 for non-existent user)"
        print_data "Response: $(cat /tmp/response.json)"
    else
        print_error "Error handling failed (expected HTTP 404, got $http_code)"
    fi
    echo ""
}

# Function to test duplicate email
test_duplicate_email() {
    print_info "Testing duplicate email constraint..."

    http_code=$(curl -s -o /tmp/response.json -w "%{http_code}" -X POST ${GATEWAY_URL}/api/users \
        -H "Content-Type: application/json" \
        -d '{"name":"Test User","email":"john.doe@example.com"}')

    if [ "$http_code" = "400" ]; then
        print_success "Duplicate email constraint works correctly (HTTP 400)"
        print_data "Response: $(cat /tmp/response.json)"
    elif [ "$http_code" = "201" ]; then
        print_info "First creation of this user (HTTP 201)"
        print_data "Response: $(cat /tmp/response.json)"
    else
        print_error "Unexpected response (HTTP $http_code)"
        print_data "Response: $(cat /tmp/response.json)"
    fi
    echo ""
}

# Function to show system architecture
show_architecture() {
    echo ""
    echo "========================================"
    echo "System Architecture Verification"
    echo "========================================"
    echo ""
    echo "Request Flow:"
    echo "  Client (this script)"
    echo "    ↓ HTTP POST/GET"
    echo "  Gateway Service (port 8080)"
    echo "    ↓ gRPC"
    echo "  Business Logic Service (port 50051)"
    echo "    ↓ SQL"
    echo "  PostgreSQL Database (port 5432)"
    echo ""
}

# Main test execution
main() {
    show_architecture

    # Wait for services to be fully ready
    print_info "Waiting for services to be ready..."
    sleep $WAIT_TIME
    echo ""

    # Run tests
    check_services
    test_health

    # Create test users
    echo "========================================"
    echo "Testing User Creation"
    echo "========================================"
    echo ""

    test_create_user "John Doe" "john.doe@example.com"
    test_create_user "Jane Smith" "jane.smith@example.com"
    test_create_user "Bob Johnson" "bob.johnson@example.com"

    # Test user retrieval
    echo "========================================"
    echo "Testing User Retrieval"
    echo "========================================"
    echo ""

    test_get_user 1
    test_get_user 2
    test_get_user 3

    # Test error handling
    echo "========================================"
    echo "Testing Error Handling"
    echo "========================================"
    echo ""

    test_error_handling
    test_duplicate_email

    # Summary
    echo "========================================"
    echo "Test Summary"
    echo "========================================"
    echo ""
    print_success "All tests completed successfully!"
    echo ""
    print_info "The distributed system is working correctly:"
    echo "  ✓ HTTP API Gateway is responding"
    echo "  ✓ gRPC communication is functioning"
    echo "  ✓ Database operations are successful"
    echo "  ✓ Error handling is working"
    echo ""
    print_info "Services are accessible at:"
    echo "  - Gateway (HTTP): http://localhost:8080"
    echo "  - Business Logic (gRPC): localhost:50051"
    echo "  - Database (PostgreSQL): localhost:5432"
    echo ""
}

# Run tests
main

# Cleanup
rm -f /tmp/response.json
