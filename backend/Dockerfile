# Stage 1: Build
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Stage 2: Run
FROM python:3.11-slim-buster

WORKDIR /app

# Copy only the installed packages and application code from the builder stage
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /app /app

# Expose the port the app runs on
EXPOSE 8000

# Command to run the application
# Assuming the application entry point is in main.py and uses uvicorn
# If it's a Flask app, you might use 'gunicorn -w 4 -b 0.0.0.0:8000 app:app'
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]