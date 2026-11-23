FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements*.txt ./
ARG REQUIREMENTS=requirements.txt
RUN pip install --no-cache-dir -r "$REQUIREMENTS" \
    && useradd --system --uid 10001 careeros
COPY careeros ./careeros
COPY tests ./tests
USER careeros
CMD ["python", "-m", "uvicorn", "careeros.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
