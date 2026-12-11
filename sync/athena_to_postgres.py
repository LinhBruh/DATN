"""Đồng bộ tầng gold (Athena/Iceberg) về Postgres local.

Lý do: Cube và Grafana truy vấn Postgres local thì nhanh và không tốn tiền Athena.
Chạy theo lịch (cron / make sync) sau khi dbt build xong.

  python sync/athena_to_postgres.py --days 3
"""
from __future__ import annotations

import argparse
import os

import awswrangler as wr
import pandas as pd
from sqlalchemy import create_engine, text

GOLD_DB = os.getenv("GOLD_DATABASE", "airq_gold")
WORKGROUP = os.getenv("ATHENA_WORKGROUP", "airq-dev")
PG_DSN = os.getenv("PG_DSN", "postgresql://airq:airq_dev_pw@localhost:5432/airq").replace(
    "postgresql://", "postgresql+psycopg://", 1
)

TABLES = {
    # bảng: (cột thời gian dùng để lọc, kiểu lọc)
    "fct_air_quality_hourly": "obs_hour",
    "fct_air_quality_daily": "obs_date",
}


def read(sql: str) -> pd.DataFrame:
    return wr.athena.read_sql_query(sql, database=GOLD_DB, workgroup=WORKGROUP, ctas_approach=False)


def replace_window(engine, table: str, df: pd.DataFrame, time_col: str, since: str) -> None:
    with engine.begin() as conn:
        conn.execute(text(f"DELETE FROM gold.{table} WHERE {time_col} >= :since"), {"since": since})
        if not df.empty:
            df.to_sql(table, conn, schema="gold", if_exists="append", index=False, method="multi", chunksize=1000)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=3, help="Số ngày gần nhất cần đồng bộ lại")
    args = ap.parse_args()

    engine = create_engine(PG_DSN)
    since = (pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").normalize() - pd.Timedelta(days=args.days)).tz_localize(None)

    dim = read("SELECT * FROM dim_location")
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE gold.dim_location"))
        dim.to_sql("dim_location", conn, schema="gold", if_exists="append", index=False)
    print(f"dim_location: {len(dim)} dòng")

    for table, col in TABLES.items():
        lit = f"TIMESTAMP '{since:%Y-%m-%d %H:%M:%S}'" if col == "obs_hour" else f"DATE '{since:%Y-%m-%d}'"
        df = read(f"SELECT * FROM {table} WHERE {col} >= {lit}")
        replace_window(engine, table, df, col, since.strftime("%Y-%m-%d %H:%M:%S"))
        print(f"{table}: {len(df)} dòng (từ {since:%Y-%m-%d})")


if __name__ == "__main__":
    main()
