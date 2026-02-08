# Docker Setup for Backend

This document describes the Docker setup for the backend service of the Todo application.

## Docker Files

- `Dockerfile`: Standard Dockerfile optimized for production use
- `Dockerfile.prod`: Production-optimized Dockerfile (identical to main Dockerfile)
- `Dockerfile.multistage`: Multi-stage Dockerfile with both development and production stages

## Building the Image

### For Production:
```bash
docker build -t todo-backend .
```

### For Development:
```bash
docker build --target development -t todo-backend:dev .
```

### Using Multistage Build:
```bash
# Build for production
docker build --target production -t todo-backend:prod .

# Build for development
docker build --target development -t todo-backend:dev .
```

## Running the Container

### Basic Run:
```bash
docker run -p 8000:8000 -e DATABASE_URL="postgresql://..." todo-backend
```

### With Environment File:
```bash
docker run -p 8000:8000 --env-file .env todo-backend
```

### With Volume Mount (for development):
```bash
docker run -p 8000:8000 -v $(pwd):/app --env-file .env todo-backend:dev
```

## Environment Variables

The application expects the following environment variables:

- `DATABASE_URL`: PostgreSQL database connection string
- `BETTER_AUTH_SECRET`: Secret key for JWT authentication (should be at least 32 characters)
- `PORT`: Port to run the application on (defaults to 7860 for Hugging Face compatibility)

## Ports

- `8000`: Standard FastAPI port
- `7860`: Hugging Face Spaces compatible port

## Health Check

The Docker image includes a health check that verifies the application is responding on either port 8000 or 7860.

## Best Practices Implemented

1. **Non-root user**: The application runs as a non-root user for security
2. **Multi-stage build**: Separate development and production stages
3. **Layer caching**: Dependencies are copied separately to leverage Docker layer caching
4. **Security**: System dependencies are cleaned up after installation
5. **Health check**: Built-in health check for container orchestration
6. **Environment variables**: Proper handling of environment variables for configuration

## Integration with docker-compose

The Dockerfile is designed to work seamlessly with the main `docker-compose.yml` file in the project root, which sets up the complete application stack with PostgreSQL and the frontend.