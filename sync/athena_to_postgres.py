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
    # TODO (Lab 7)
    # Xoá cửa sổ thời gian rồi nạp lại, TRONG CÙNG một transaction.
    # Câu hỏi: vì sao chạy 2 lần vẫn không bị trùng dữ liệu?
    raise NotImplementedError("Lab 7: replace_window")


def main() -> None:
    # TODO (Lab 7)
    # 1. Tham số --days
    # 2. dim_location: nạp lại toàn bộ
    # 3. Từng bảng trong TABLES: đọc cửa sổ từ Athena, gọi replace_window
    raise NotImplementedError("Lab 7: main")


if __name__ == "__main__":
    main()
