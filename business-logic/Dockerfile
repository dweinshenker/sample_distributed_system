FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY business-logic/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate gRPC code
COPY proto ./proto
RUN python -m grpc_tools.protoc \
    -I./proto \
    --python_out=./proto \
    --grpc_python_out=./proto \
    ./proto/user_service.proto

# Copy application code
COPY business-logic/server.py .

# Expose gRPC port
EXPOSE 50051

# Run the server
CMD ["python", "server.py"]
