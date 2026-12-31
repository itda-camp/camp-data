FROM python:3.14-slim
RUN pip install --no-cache-dir fastapi uvicorn httpx python-multipart redis
WORKDIR /app
COPY api.py web.py ./
CMD ["uvicorn", "web:app", "--host", "0.0.0.0", "--no-access-log"]
