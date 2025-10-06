#!/bin/bash

# Medical Claims Anomaly Detection System Startup Script

set -e

echo "Starting Medical Claims Anomaly Detection System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose and try again."
    exit 1
fi

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p data/uploads
mkdir -p models
mkdir -p logs
mkdir -p reports
mkdir -p ssl

# Set permissions
chmod 755 data/uploads
chmod 755 models
chmod 755 logs
chmod 755 reports

# Build and start services
echo "Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 30

# Check service health
echo "Checking service health..."

# Check PostgreSQL
if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
    echo "✓ PostgreSQL is ready"
else
    echo "✗ PostgreSQL is not ready"
fi

# Check MongoDB
if docker-compose exec -T mongodb mongosh --eval "db.runCommand('ping')" > /dev/null 2>&1; then
    echo "✓ MongoDB is ready"
else
    echo "✗ MongoDB is not ready"
fi

# Check Redis
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✓ Redis is ready"
else
    echo "✗ Redis is not ready"
fi

# Check Backend
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ Backend API is ready"
else
    echo "✗ Backend API is not ready"
fi

# Check Frontend
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✓ Frontend is ready"
else
    echo "✗ Frontend is not ready"
fi

# Initialize database
echo "Initializing database..."
docker-compose exec backend python scripts/init_db.py

echo ""
echo "🎉 Medical Claims Anomaly Detection System is now running!"
echo ""
echo "Access the application:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Documentation: http://localhost:8000/docs"
echo "  MLflow UI: http://localhost:5000"
echo ""
echo "Default admin credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "To stop the system, run: docker-compose down"
echo "To view logs, run: docker-compose logs -f"

