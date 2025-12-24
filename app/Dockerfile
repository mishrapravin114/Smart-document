# Use FastAPI base image instead of plain Python
FROM tiangolo/uvicorn-gunicorn-fastapi:python3.8

# Set working directory
WORKDIR /app

# Set Python path to include current directory
ENV PYTHONPATH=/app

# Install deps needed by opencv-python
RUN apt-get update && apt-get install ffmpeg libsm6 libxext6 -y

# Copy requirements first to leverage Docker cache
COPY requirements.txt .
COPY setup.py .

# Install dependencies and app package
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install -e .

# Copy the rest of the application
COPY . .

# Expose port
EXPOSE 9000

# Command to run the application with multiple workers
ENTRYPOINT ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "9000", "--workers", "4"]
