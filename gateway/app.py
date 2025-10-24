"""
Gateway Service - HTTP API Layer
Receives HTTP requests and forwards them to the Business Logic Service via gRPC
"""

import grpc
import sys
import os
from flask import Flask, request, jsonify

# Add the proto directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'proto'))
import user_service_pb2
import user_service_pb2_grpc

app = Flask(__name__)

# Configuration
BUSINESS_LOGIC_HOST = os.getenv('BUSINESS_LOGIC_HOST', 'localhost')
BUSINESS_LOGIC_PORT = os.getenv('BUSINESS_LOGIC_PORT', '50051')


def get_grpc_channel():
    """Create a gRPC channel to the Business Logic Service"""
    target = f'{BUSINESS_LOGIC_HOST}:{BUSINESS_LOGIC_PORT}'
    return grpc.insecure_channel(target)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'gateway'}), 200


@app.route('/api/users', methods=['POST'])
def create_user():
    """
    Create a new user
    Request body: {"name": "John Doe", "email": "john@example.com"}
    """
    try:
        data = request.get_json()

        # Validate input
        if not data or 'name' not in data or 'email' not in data:
            return jsonify({'error': 'Missing required fields: name, email'}), 400

        # Create gRPC request
        with get_grpc_channel() as channel:
            stub = user_service_pb2_grpc.UserServiceStub(channel)
            grpc_request = user_service_pb2.CreateUserRequest(
                name=data['name'],
                email=data['email']
            )

            # Call Business Logic Service
            response = stub.CreateUser(grpc_request)

            if not response.success:
                return jsonify({'error': response.error_message}), 400

            # Convert gRPC response to HTTP JSON response
            return jsonify({
                'id': response.id,
                'name': response.name,
                'email': response.email,
                'created_at': response.created_at
            }), 201

    except grpc.RpcError as e:
        app.logger.error(f"gRPC error: {e}")
        return jsonify({'error': 'Service unavailable'}), 503
    except Exception as e:
        app.logger.error(f"Error creating user: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """
    Get user by ID
    """
    try:
        # Create gRPC request
        with get_grpc_channel() as channel:
            stub = user_service_pb2_grpc.UserServiceStub(channel)
            grpc_request = user_service_pb2.GetUserRequest(id=user_id)

            # Call Business Logic Service
            response = stub.GetUser(grpc_request)

            if not response.success:
                return jsonify({'error': response.error_message}), 404

            # Convert gRPC response to HTTP JSON response
            return jsonify({
                'id': response.id,
                'name': response.name,
                'email': response.email,
                'created_at': response.created_at
            }), 200

    except grpc.RpcError as e:
        app.logger.error(f"gRPC error: {e}")
        return jsonify({'error': 'Service unavailable'}), 503
    except Exception as e:
        app.logger.error(f"Error retrieving user: {e}")
        return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
