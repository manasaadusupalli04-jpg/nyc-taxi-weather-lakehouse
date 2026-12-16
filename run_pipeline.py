import subprocess
import sys
import time

PYTHON = sys.executable

STEPS = [
    ("1. Ingest NYC Taxi Trips", [PYTHON, "src/ingest/download_taxi.py"]),
    ("2. Ingest NYC Hourly Weather", [PYTHON, "src/ingest/download_weather.py"]),
    ("3. Ingest NYC Taxi Zones", [PYTHON, "src/ingest/download_zones.py"]),
    ("4. Load Bronze into DuckDB", [PYTHON, "src/load/load_bronze.py"]),
    (
        "5. Run dbt Silver & Gold Models",
        [
            PYTHON,
            "-m",
            "dbt.cli.main",
            "run",
            "--project-dir",
            "dbt_project",
            "--profiles-dir",
            "dbt_project",
        ],
    ),
    (
        "6. Run dbt Data Quality Tests",
        [
            PYTHON,
            "-m",
            "dbt.cli.main",
            "test",
            "--project-dir",
            "dbt_project",
            "--profiles-dir",
            "dbt_project",
        ],
    ),
]


def main() -> None:
    total_start = time.perf_counter()
    for name, cmd in STEPS:
        print(f"\n>>> Starting: {name}")
        step_start = time.perf_counter()
        subprocess.run(cmd, check=True)
        print(f"<<< Finished {name} in {time.perf_counter() - step_start:.1f}s")

    print(f"\nPipeline completed successfully in {time.perf_counter() - total_start:.1f}s!")


if __name__ == "__main__":
    main()
