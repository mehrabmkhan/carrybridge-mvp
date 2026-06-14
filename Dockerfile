FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (layer cache friendly)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Create instance directory for SQLite DB volume mount
RUN mkdir -p /app/instance

# Expose Flask port
EXPOSE 5000

# Environment — override SECRET_KEY at runtime for production
ENV FLASK_ENV=production

# run.py auto-initialises the DB on startup; gunicorn serves the WSGI app.
# Using gunicorn with 1 worker keeps SQLite write locking simple for this MVP.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--timeout", "60", "run:app"]
