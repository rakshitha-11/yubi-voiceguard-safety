FROM python:3.12.8-slim
WORKDIR /app
COPY . .
ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1
CMD ["python", "-m", "voiceguard.cli", "audit", "--input", "data/sample_events.jsonl", "--json-out", "reports/audit.json", "--html-out", "reports/audit.html", "--workers", "4"]
