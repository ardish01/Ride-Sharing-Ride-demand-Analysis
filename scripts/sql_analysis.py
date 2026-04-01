"""SQL analysis module for Ride Sharing Demand and Fare Analysis.

Builds a SQLite database from cleaned ride data, runs SQL analytics queries,
and exports query outputs for Power BI.
"""

from pathlib import Path
import sqlite3

import pandas as pd

from config import FARE_CURRENCY


def load_cleaned_data(cleaned_csv: Path) -> pd.DataFrame:
    """Load cleaned trip dataset required for SQL analysis."""
    if not cleaned_csv.exists():
        raise FileNotFoundError(
            f"Missing cleaned dataset at {cleaned_csv}. Run scripts/analyze_uber_data.py first."
        )
    return pd.read_csv(cleaned_csv)


def build_sqlite_database(df: pd.DataFrame, db_path: Path, table_name: str = "uber_trips") -> None:
    """Create or replace SQLite database table with cleaned records."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)


def run_query(conn: sqlite3.Connection, query: str) -> pd.DataFrame:
    """Execute a SQL query and return a DataFrame. Useful for ad-hoc analysis."""
    return pd.read_sql_query(query, conn)


def export_sql_outputs(db_path: Path, output_dir: Path) -> None:
    """Run predefined SQL queries and export outputs to CSV."""
    output_dir.mkdir(parents=True, exist_ok=True)

    queries = {
        "sql_peak_demand_by_hour": """
            SELECT hour, COUNT(*) AS trip_count
            FROM uber_trips
            GROUP BY hour
            ORDER BY trip_count DESC
        """,
        "sql_demand_by_weekday": """
            SELECT weekday_num, weekday, COUNT(*) AS trip_count
            FROM uber_trips
            GROUP BY weekday_num, weekday
            ORDER BY weekday_num
        """,
        "sql_city_fare_distance_trend": """
            SELECT
                city,
                COUNT(*) AS trip_count,
                ROUND(AVG(fare_amount), 2) AS avg_fare,
                ROUND(AVG(distance_km), 2) AS avg_distance_km,
                ROUND(AVG(fare_per_km), 2) AS avg_fare_per_km
            FROM uber_trips
            GROUP BY city
            ORDER BY trip_count DESC
        """,
        "sql_monthly_demand_trend": """
            SELECT
                month,
                COUNT(*) AS trip_count,
                ROUND(AVG(fare_amount), 2) AS avg_fare
            FROM uber_trips
            GROUP BY month
            ORDER BY month
        """,
        "sql_peak_vs_nonpeak": """
            SELECT
                peak_hour,
                COUNT(*) AS trip_count,
                ROUND(AVG(fare_amount), 2) AS avg_fare,
                ROUND(AVG(distance_km), 2) AS avg_distance_km,
                ROUND(AVG(trip_duration), 2) AS avg_trip_duration_min
            FROM uber_trips
            GROUP BY peak_hour
            ORDER BY peak_hour DESC
        """,
        "sql_top_pickup_zones": """
            SELECT
                city || ' | ' || ROUND(pickup_lat, 2) || ', ' || ROUND(pickup_lng, 2) AS pickup_zone,
                COUNT(*) AS trip_count
            FROM uber_trips
            GROUP BY pickup_zone
            ORDER BY trip_count DESC
            LIMIT 15
        """,
    }

    with sqlite3.connect(db_path) as conn:
        for name, query in queries.items():
            result_df = run_query(conn, query)
            result_df.to_csv(output_dir / f"{name}.csv", index=False)


def write_sql_summary(db_path: Path, output_dir: Path) -> None:
    """Save a concise summary from SQL outputs for reporting."""
    # Fetch total trips, avg fare, and busiest hour in as few round trips as possible.
    with sqlite3.connect(db_path) as conn:
        stats = pd.read_sql_query(
            "SELECT COUNT(*) AS total_trips, AVG(fare_amount) AS avg_fare FROM uber_trips", conn
        ).iloc[0]

        busiest_hour = pd.read_sql_query(
            "SELECT hour FROM uber_trips GROUP BY hour ORDER BY COUNT(*) DESC LIMIT 1", conn
        )["hour"].iloc[0]

    summary_lines = [
        "SQL Analysis Summary",
        f"Database: {db_path}",
        f"Total trips in SQL table: {int(stats['total_trips']):,}",
        f"Average fare: {FARE_CURRENCY}{float(stats['avg_fare']):.2f}",
        f"Busiest hour (SQL): {int(busiest_hour):02d}:00",
    ]
    (output_dir / "sql_analysis_summary.txt").write_text("\n".join(summary_lines), encoding="utf-8")


def run_sql_pipeline(project_root: Path) -> None:
    """Build SQLite data mart and export SQL analytic outputs."""
    cleaned_csv = project_root / "data" / "cleaned_uber_trips.csv"
    db_path = project_root / "data" / "uber_trips.db"
    sql_output_dir = project_root / "output" / "sql"

    df = load_cleaned_data(cleaned_csv)
    build_sqlite_database(df, db_path=db_path)
    export_sql_outputs(db_path=db_path, output_dir=sql_output_dir)
    write_sql_summary(db_path=db_path, output_dir=sql_output_dir)

    print("SQL pipeline completed successfully.")
    print(f"  SQLite database: {db_path}")
    print(f"  SQL outputs    : {sql_output_dir}")


if __name__ == "__main__":
    run_sql_pipeline(Path(__file__).resolve().parent.parent)