# ── Stage 1: Base image ──────────────────────────────────────────
FROM python:3.12-slim

# Who maintains this — shows up in Docker Hub metadata
LABEL maintainer="naveen08.17@gmail.com"

# ── Stage 2: System setup ─────────────────────────────────────────
# Prevents Python from writing .pyc files (we don't need them in containers)
ENV PYTHONDONTWRITEBYTECODE=1
# Prevents Python from buffering stdout/stderr
# (so Jenkins sees your app's logs in real time, not after a delay)
ENV PYTHONUNBUFFERED=1

# ── Stage 3: App setup ────────────────────────────────────────────
WORKDIR /app

# Copy requirements FIRST (before copying app code)
# Why? Docker caches layers. If you copy everything at once,
# every code change forces a full pip install. This way,
# pip install only reruns when requirements.txt actually changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the rest of your app code
COPY app/ ./app/
COPY conftest.py .
COPY setup.cfg .

# ── Stage 4: Run ──────────────────────────────────────────────────
# Expose port 5000 so outside world can reach your app
EXPOSE 5000

# Gunicorn is the production server (NOT Flask's built-in server)
# "app.app:create_app()" means: in the app/app folder,
# call the create_app function to get the Flask app
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:create_app()"]