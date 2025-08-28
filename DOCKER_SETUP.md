# Educational Gaming Platform - Docker Setup Guide

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed on your system
- At least 1GB of available RAM
- Port 8001 available on your host machine

### Option 1: Using Docker Compose (Recommended)

1. **Clone and navigate to the project:**
```bash
cd /path/to/gambling/project
```

2. **Start the entire platform:**
```bash
docker-compose up -d
```

3. **Access the application:**
- Player Interface: http://localhost:8001
- Admin Interface: http://localhost:8001/admin.html

4. **View logs:**
```bash
docker-compose logs -f gaming-platform
```

5. **Stop the platform:**
```bash
docker-compose down
```

### Option 2: Using Docker Build

1. **Build the image:**
```bash
docker build -t educational-gaming-platform .
```

2. **Run the container:**
```bash
docker run -p 8001:8001 \
  -v gambling_data:/app/data \
  -v gambling_logs:/app/logs \
  --name gaming-platform \
  educational-gaming-platform
```

### Environment Variables

You can customize the following environment variables:

```bash
# Security (CHANGE THESE IN PRODUCTION!)
JWT_SECRET_KEY=your-super-secure-jwt-secret-key
ADMIN_SECRET_KEY=your-admin-secret-key

# Database
DATABASE_URL=sqlite:///data/gambling_platform.db

# Application
ENVIRONMENT=production
```

### Docker Compose Services

The `docker-compose.yml` includes optional services you can enable:

1. **Nginx Reverse Proxy** (commented out)
2. **PostgreSQL Database** (commented out)
3. **Redis Cache** (commented out)

To enable these services, uncomment the relevant sections in `docker-compose.yml`.

### Data Persistence

The Docker setup includes persistent volumes for:
- **Database**: `/app/data` - SQLite database files
- **Logs**: `/app/logs` - Application logs

### Health Checks

The container includes health checks that verify:
- HTTP endpoint is responding on port 8001
- Application is properly initialized

### Production Deployment

For production deployment:

1. **Update security keys:**
```yaml
environment:
  - JWT_SECRET_KEY=your-production-jwt-secret
  - ADMIN_SECRET_KEY=your-production-admin-secret
```

2. **Enable SSL/TLS** (uncomment nginx service):
```bash
# Add SSL certificates to nginx configuration
```

3. **Use PostgreSQL** (uncomment postgres service):
```yaml
environment:
  - DATABASE_URL=postgresql://user:pass@postgres/db
```

4. **Add Redis for sessions** (uncomment redis service):
```yaml
environment:
  - REDIS_URL=redis://redis:6379
```

### Troubleshooting

**Container won't start:**
```bash
docker-compose logs gaming-platform
```

**Port already in use:**
```bash
# Change port in docker-compose.yml
ports:
  - "8002:8001"  # Use different host port
```

**Permission issues:**
```bash
# Fix volume permissions
sudo chown -R 1000:1000 /var/lib/docker/volumes/gambling_data
```

**Database issues:**
```bash
# Reset database
docker-compose down -v
docker-compose up -d
```

### Development with Docker

For development, you can mount the source code:

```yaml
volumes:
  - .:/app
  - gambling_data:/app/data
```

This allows you to edit code and see changes without rebuilding the image.

### Monitoring

View real-time logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f gaming-platform
```

Check container status:
```bash
docker-compose ps
```

Resource usage:
```bash
docker stats
```

## Educational Use

This Docker setup makes it easy to:
1. **Deploy quickly** for classroom demonstrations
2. **Isolate the environment** from host system
3. **Reset easily** by recreating containers
4. **Scale horizontally** by running multiple instances

Remember: This platform is designed for **educational purposes only** to understand gambling algorithms and web development concepts.
