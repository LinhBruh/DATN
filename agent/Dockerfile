# Build context là thư mục gốc repo (xem docker-compose.yml)
FROM python:3.12-slim
WORKDIR /srv
COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent/app ./app
COPY ingestion/common/aqi.py ./app/aqi.py
COPY config/locations.json ./config/locations.json
ENV LOCATIONS_FILE=/srv/config/locations.json
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
