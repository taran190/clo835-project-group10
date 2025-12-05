FROM python:3.11-slim

# Workdir inside the container
WORKDIR /app

# We DON'T install build-essential or default-libmysqlclient-dev anymore
# because pymysql is pure Python and doesn't need MySQL C client libs.

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code (including templates/)
COPY . .

# Environment (can be overridden by Kubernetes/ Docker env vars)
ENV FLASK_ENV=production

# App listens on port 81 (as required by assignment)
EXPOSE 81

# Start the Flask app
CMD ["python", "app.py"]
