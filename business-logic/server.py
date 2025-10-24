"""
Business Logic Service - gRPC Server
Handles business logic and database operations
"""

import grpc
import sys
import os
import time
import psycopg2
from psycopg2.extras import RealDictCursor
from concurrent import futures
from datetime import datetime

# Add the proto directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'proto'))
import user_service_pb2
import user_service_pb2_grpc

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'users_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres')
}


def get_db_connection():
    """Create a database connection with retry logic"""
    max_retries = 5
    retry_delay = 2

    for attempt in range(max_retries):
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            return conn
        except psycopg2.OperationalError as e:
            if attempt < max_retries - 1:
                print(f"Database connection failed (attempt {attempt + 1}/{max_retries}). Retrying in {retry_delay}s...")
                time.sleep(retry_delay)
            else:
                raise Exception(f"Failed to connect to database after {max_retries} attempts: {e}")


def init_database():
    """Initialize the database schema"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()
    print("Database initialized successfully")


class UserService(user_service_pb2_grpc.UserServiceServicer):
    """Implementation of the UserService gRPC service"""

    def CreateUser(self, request, context):
        """Create a new user"""
        try:
            # Validate input
            if not request.name or not request.email:
                return user_service_pb2.UserResponse(
                    success=False,
                    error_message="Name and email are required"
                )

            # Validate email format (basic check)
            if '@' not in request.email:
                return user_service_pb2.UserResponse(
                    success=False,
                    error_message="Invalid email format"
                )

            # Insert into database
            conn = get_db_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            cursor.execute(
                """
                INSERT INTO users (name, email)
                VALUES (%s, %s)
                RETURNING id, name, email, created_at
                """,
                (request.name, request.email)
            )

            user = cursor.fetchone()
            conn.commit()
            cursor.close()
            conn.close()

            # Return success response
            return user_service_pb2.UserResponse(
                id=user['id'],
                name=user['name'],
                email=user['email'],
                created_at=user['created_at'].isoformat(),
                success=True
            )

        except psycopg2.IntegrityError as e:
            if 'unique constraint' in str(e).lower():
                return user_service_pb2.UserResponse(
                    success=False,
                    error_message="Email already exists"
                )
            return user_service_pb2.UserResponse(
                success=False,
                error_message="Database integrity error"
            )
        except Exception as e:
            print(f"Error creating user: {e}")
            return user_service_pb2.UserResponse(
                success=False,
                error_message="Internal server error"
            )

    def GetUser(self, request, context):
        """Get user by ID"""
        try:
            # Validate input
            if request.id <= 0:
                return user_service_pb2.UserResponse(
                    success=False,
                    error_message="Invalid user ID"
                )

            # Query database
            conn = get_db_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            cursor.execute(
                "SELECT id, name, email, created_at FROM users WHERE id = %s",
                (request.id,)
            )

            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if not user:
                return user_service_pb2.UserResponse(
                    success=False,
                    error_message="User not found"
                )

            # Return success response
            return user_service_pb2.UserResponse(
                id=user['id'],
                name=user['name'],
                email=user['email'],
                created_at=user['created_at'].isoformat(),
                success=True
            )

        except Exception as e:
            print(f"Error retrieving user: {e}")
            return user_service_pb2.UserResponse(
                success=False,
                error_message="Internal server error"
            )


def serve():
    """Start the gRPC server"""
    # Initialize database
    print("Initializing database...")
    init_database()

    # Create gRPC server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_service_pb2_grpc.add_UserServiceServicer_to_server(UserService(), server)

    # Listen on port 50051
    port = '50051'
    server.add_insecure_port(f'[::]:{port}')

    print(f"Business Logic Service starting on port {port}...")
    server.start()
    print("Business Logic Service is ready to accept requests")

    server.wait_for_termination()


if __name__ == '__main__':
    serve()
