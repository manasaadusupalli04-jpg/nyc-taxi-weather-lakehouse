"""Sanity tests for project config and warehouse tables."""

from pathlib import Path

import duckdb
import pytest

from src import config

DB_PATH = Path("data/warehouse.duckdb")


def test_config_urls_are_https() -> None:
    assert config.TLC_BASE_URL.startswith("https://")
    assert config.TLC_ZONE_LOOKUP_URL.startswith("https://")
    assert config.OPEN_METEO_ARCHIVE_URL.startswith("https://")


@pytest.mark.skipif(not DB_PATH.exists(), reason="Run run_pipeline.py first to build warehouse")
def test_gold_tables_populated_and_valid() -> None:
    con = duckdb.connect(DB_PATH.as_posix(), read_only=True)
    try:
        trips_count = con.execute("SELECT COUNT(*) FROM main_gold.fct_trips").fetchall()[0][0]
        zones_count = con.execute("SELECT COUNT(*) FROM main_gold.dim_zones").fetchall()[0][0]
        weather_count = con.execute("SELECT COUNT(*) FROM main_gold.dim_weather_hourly").fetchall()[
            0
        ][0]
        invalid_trips = con.execute(
            "SELECT COUNT(*) FROM main_gold.fct_trips WHERE total_amount <= 0 OR trip_distance <= 0"
        ).fetchall()[0][0]

        assert trips_count > 3_000_000
        assert zones_count == 265
        assert weather_count == 744
        assert invalid_trips == 0
    finally:
        con.close()
