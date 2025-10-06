# Medical Claims Anomaly Detection System - Deployment Guide

## Overview

This guide provides step-by-step instructions for deploying the Medical Claims Anomaly Detection System using Docker and Docker Compose.

## Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **RAM**: Minimum 8GB, Recommended 16GB
- **Storage**: Minimum 20GB free space
- **CPU**: 4+ cores recommended

### Software Requirements
- **Docker**: Version 20.10+ ([Download](https://www.docker.com/products/docker-desktop))
- **Docker Compose**: Version 2.0+ (included with Docker Desktop)
- **Git**: For cloning the repository

## Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd medical-claims-detection
```

### 2. Start the System (Windows)
```cmd
scripts\start.bat
```

### 3. Start the System (Linux/macOS)
```bash
chmod +x scripts/start.sh
./scripts/start.sh
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **MLflow UI**: http://localhost:5000

### 5. Default Login Credentials
- **Username**: admin
- **Password**: admin123

## Manual Deployment

### 1. Environment Setup

Create a `.env` file in the root directory:
```env
# Database Configuration
POSTGRES_DB=medical_claims
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

MONGODB_URL=mongodb://localhost:27017
MONGODB_DB=medical_notes

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ML Model Configuration
MODEL_PATH=./models
MLFLOW_TRACKING_URI=http://localhost:5000

# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=Medical Claims Anomaly Detection

# File Upload
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./data/uploads

# External APIs
HOSPITAL_API_URL=http://localhost:8001
INSURANCE_API_URL=http://localhost:8002

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
```

### 2. Start Services

#### Start All Services
```bash
docker-compose up -d
```

#### Start Individual Services
```bash
# Start databases
docker-compose up -d postgres mongodb redis

# Start backend
docker-compose up -d backend

# Start frontend
docker-compose up -d frontend
```

### 3. Initialize Database
```bash
docker-compose exec backend python scripts/init_db.py
```

### 4. Verify Deployment
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f

# Check health endpoints
curl http://localhost:8000/health
curl http://localhost:3000
```

## Production Deployment

### 1. Security Configuration

#### Update Environment Variables
```env
SECRET_KEY=your-very-secure-secret-key-here
POSTGRES_PASSWORD=your-very-secure-database-password
```

#### Configure SSL/TLS
1. Place SSL certificates in the `ssl/` directory
2. Update `nginx.conf` with SSL configuration
3. Set up Let's Encrypt for automatic certificate renewal

### 2. Database Configuration

#### PostgreSQL Optimization
```sql
-- Increase connection limits
ALTER SYSTEM SET max_connections = 200;

-- Optimize memory settings
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';

-- Restart PostgreSQL
SELECT pg_reload_conf();
```

#### MongoDB Optimization
```javascript
// Enable authentication
use admin
db.createUser({
  user: "admin",
  pwd: "your-password",
  roles: ["userAdminAnyDatabase", "dbAdminAnyDatabase", "readWriteAnyDatabase"]
})
```

### 3. Monitoring and Logging

#### Application Logs
```bash
# View application logs
docker-compose logs -f backend

# View specific service logs
docker-compose logs -f postgres
docker-compose logs -f mongodb
```

#### Health Monitoring
- Backend health: `http://localhost:8000/health`
- Database connectivity: Check container logs
- MLflow tracking: `http://localhost:5000`

### 4. Backup and Recovery

#### Database Backup
```bash
# PostgreSQL backup
docker-compose exec postgres pg_dump -U postgres medical_claims > backup.sql

# MongoDB backup
docker-compose exec mongodb mongodump --out /backup
```

#### Application Data Backup
```bash
# Backup uploaded files
tar -czf uploads_backup.tar.gz data/uploads/

# Backup models
tar -czf models_backup.tar.gz models/
```

## Troubleshooting

### Common Issues

#### 1. Port Conflicts
```bash
# Check if ports are in use
netstat -tulpn | grep :8000
netstat -tulpn | grep :3000

# Kill processes using ports
sudo kill -9 $(lsof -t -i:8000)
sudo kill -9 $(lsof -t -i:3000)
```

#### 2. Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready -U postgres
docker-compose exec mongodb mongosh --eval "db.runCommand('ping')"

# Reset databases
docker-compose down -v
docker-compose up -d
```

#### 3. Memory Issues
```bash
# Check memory usage
docker stats

# Increase Docker memory limits in Docker Desktop settings
```

#### 4. Permission Issues
```bash
# Fix file permissions
sudo chown -R $USER:$USER data/ models/ logs/ reports/
chmod -R 755 data/ models/ logs/ reports/
```

### Log Analysis

#### Backend Logs
```bash
# View error logs
docker-compose logs backend | grep ERROR

# View access logs
docker-compose logs backend | grep "GET\|POST\|PUT\|DELETE"
```

#### Database Logs
```bash
# PostgreSQL logs
docker-compose logs postgres

# MongoDB logs
docker-compose logs mongodb
```

## Maintenance

### Regular Tasks

#### 1. Update System
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose up --build -d
```

#### 2. Clean Up
```bash
# Remove unused containers and images
docker system prune -a

# Clean up logs
docker-compose logs --tail=1000 > logs_backup.txt
docker-compose down
docker-compose up -d
```

#### 3. Monitor Performance
```bash
# Check resource usage
docker stats

# Monitor disk space
df -h
du -sh data/ models/ logs/
```

### Security Updates

#### 1. Update Dependencies
```bash
# Update Python packages
docker-compose exec backend pip list --outdated
docker-compose exec backend pip install --upgrade package_name

# Update Node.js packages
docker-compose exec frontend npm update
```

#### 2. Security Scanning
```bash
# Scan for vulnerabilities
docker-compose exec backend safety check
docker-compose exec frontend npm audit
```

## Support

### Getting Help
- Check the logs for error messages
- Review the API documentation at `/docs`
- Consult the troubleshooting section above
- Create an issue in the repository

### Performance Optimization
- Monitor resource usage with `docker stats`
- Optimize database queries
- Scale services horizontally if needed
- Implement caching strategies

## License

This project is licensed under the MIT License - see the LICENSE file for details.

