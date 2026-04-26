# Use Python 3.10 slim image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy pyproject.toml first for better caching
COPY pyproject.toml .

# Install uv
RUN pip install uv

# Install dependencies using uv
RUN uv pip install --system --no-cache-dir google-genai python-dotenv fastapi uvicorn

# Copy application files
COPY chatbot.py .
COPY backend.py .
COPY .env.example .

# Create directory for conversation history
RUN mkdir -p /app/data

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV HISTORY_FILE=/app/data/conversation_history.json

# Expose port (Cloud Run sets PORT env var)
EXPOSE 8080

# Run the application with uvicorn, using PORT env var from Cloud Run
CMD ["sh", "-c", "uvicorn backend:app --host 0.0.0.0 --port ${PORT:-8080}"]
