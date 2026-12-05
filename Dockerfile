# Small official Python image.
FROM python:3.12-slim

# Don't write .pyc files, and print output straight away (no buffering).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first, so Docker can cache this layer
# and only redo it when requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the code the game needs (no tests, no .venv).
COPY deckofcards_sdk/ deckofcards_sdk/
COPY game/ game/
COPY scripts/ scripts/
COPY main.py .

# Run as a normal user, not root.
RUN useradd --create-home appuser && mkdir -p /app/logs && chown appuser /app/logs
USER appuser

# `docker run deck-of-cards --quiet` passes --quiet to main.py.
ENTRYPOINT ["python", "main.py"]
