FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY gateway/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate gRPC code
COPY proto ./proto
RUN python -m grpc_tools.protoc \
    -I./proto \
    --python_out=./proto \
    --grpc_python_out=./proto \
    ./proto/user_service.proto

# Copy application code
COPY gateway/app.py .

# Expose port
EXPOSE 8080

# Run the application
CMD ["python", "app.py"]
