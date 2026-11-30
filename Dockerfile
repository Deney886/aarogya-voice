FROM python:3.12-slim
WORKDIR /app
COPY engine.py server.py ./
COPY static ./static
ENV PORT=8000 DB_PATH=/data/aarogya.db PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["python", "server.py"]
