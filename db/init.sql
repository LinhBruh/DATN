-- Chạy tự động khi container Postgres khởi tạo lần đầu
CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE SCHEMA IF NOT EXISTS rag;

-- ---------- Bản sao tầng gold (sync từ Athena) phục vụ Cube + Grafana ----------
CREATE TABLE IF NOT EXISTS gold.dim_location (
    location_id TEXT PRIMARY KEY,
    name        TEXT,
    district    TEXT,
    city        TEXT,
    region      TEXT,
    lat         DOUBLE PRECISION,
    lon         DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS gold.fct_air_quality_hourly (
    location_id        TEXT NOT NULL,
    source             TEXT NOT NULL,
    obs_hour           TIMESTAMP NOT NULL,
    pm2_5 DOUBLE PRECISION, pm10 DOUBLE PRECISION, no2 DOUBLE PRECISION,
    so2   DOUBLE PRECISION, o3   DOUBLE PRECISION, co  DOUBLE PRECISION,
    pm2_5_nowcast DOUBLE PRECISION, pm10_nowcast DOUBLE PRECISION,
    aqi_pm2_5 INT, aqi_pm10 INT, aqi_no2 INT, aqi_so2 INT, aqi_o3 INT, aqi_co INT,
    vn_aqi             INT,
    aqi_level          INT,
    aqi_category       TEXT,
    dominant_pollutant TEXT,
    temperature DOUBLE PRECISION, humidity DOUBLE PRECISION, wind_speed DOUBLE PRECISION,
    wind_direction DOUBLE PRECISION, precipitation DOUBLE PRECISION,
    n_readings BIGINT,
    PRIMARY KEY (location_id, source, obs_hour)
);

CREATE TABLE IF NOT EXISTS gold.fct_air_quality_daily (
    location_id         TEXT NOT NULL,
    source              TEXT NOT NULL,
    obs_date            DATE NOT NULL,
    avg_pm2_5 DOUBLE PRECISION, max_pm2_5 DOUBLE PRECISION, avg_pm10 DOUBLE PRECISION,
    avg_vn_aqi DOUBLE PRECISION, max_vn_aqi INT,
    hours_observed      BIGINT,
    hours_aqi_unhealthy BIGINT,
    pm2_5_exceed_qcvn   BOOLEAN,
    pm2_5_exceed_who    BOOLEAN,
    avg_temperature DOUBLE PRECISION, avg_humidity DOUBLE PRECISION,
    avg_wind_speed DOUBLE PRECISION, total_precipitation DOUBLE PRECISION,
    PRIMARY KEY (location_id, source, obs_date)
);

-- ---------- Kho vector cho RAG (bge-m3 = 1024 chiều) ----------
CREATE TABLE IF NOT EXISTS rag.chunks (
    id         BIGSERIAL PRIMARY KEY,
    doc_name   TEXT NOT NULL,
    chunk_idx  INT  NOT NULL,
    page       INT,
    content    TEXT NOT NULL,
    metadata   JSONB DEFAULT '{}'::jsonb,
    embedding  VECTOR(1024) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (doc_name, chunk_idx)
);
CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw
    ON rag.chunks USING hnsw (embedding vector_cosine_ops);
