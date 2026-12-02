FROM python:3.12-slim
WORKDIR /app
COPY src/firewater/collection.py /app/src/firewater/collection.py
COPY scripts/human_data_collection/serve_collection.py scripts/human_data_collection/export_dataset.py /app/scripts/human_data_collection/
RUN mkdir -p /data && chown -R 10001:10001 /data /app
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "scripts/human_data_collection/serve_collection.py", "--host", "0.0.0.0", "--port", "8080", "--db", "/data/episodes.sqlite3"]
