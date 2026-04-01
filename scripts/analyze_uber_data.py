"""Ride Sharing Demand and Fare Analysis

This script cleans Uber trips data, performs EDA, engineers features,
and exports artifacts for dashboarding in Power BI.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")


def load_data(file_path: Path) -> pd.DataFrame:
    """Load source dataset from CSV."""
    return pd.read_csv(file_path)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean nulls, parse datetimes, and keep completed valid trips."""
    required_cols = [
        "trip_id",
        "city",
        "pickup_lat",
        "pickup_lng",
        "drop_lat",
        "drop_lng",
        "distance_km",
        "fare_amount",
        "status",
        "pickup_time",
        "drop_time",
    ]

    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    df = df.copy()

    # Keep completed rides because canceled rides can bias fare/distance analysis.
    if "status" in df.columns:
        df = df[df["status"].astype(str).str.lower() == "completed"]

    df["pickup_time"] = pd.to_datetime(df["pickup_time"], errors="coerce")
    df["drop_time"] = pd.to_datetime(df["drop_time"], errors="coerce")

    numeric_cols = ["distance_km", "fare_amount", "pickup_lat", "pickup_lng", "drop_lat", "drop_lng"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    critical_cols = ["pickup_time", "drop_time", "distance_km", "fare_amount", "city"]
    df = df.dropna(subset=critical_cols)

    # Remove non-sensical values before outlier filtering.
    df = df[(df["distance_km"] > 0) & (df["fare_amount"] > 0)]

    return df


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add hour/day/weekday/month fields from pickup timestamp."""
    df = df.copy()
    df["hour"] = df["pickup_time"].dt.hour
    df["day"] = df["pickup_time"].dt.day
    df["weekday"] = df["pickup_time"].dt.day_name()
    df["weekday_num"] = df["pickup_time"].dt.weekday
    df["month"] = df["pickup_time"].dt.month
    return df


def remove_iqr_outliers(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Remove outliers using IQR rule for selected columns."""
    filtered = df.copy()
    for col in columns:
        q1 = filtered[col].quantile(0.25)
        q3 = filtered[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        filtered = filtered[(filtered[col] >= lower) & (filtered[col] <= upper)]
    return filtered


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create duration, fare-per-km, and peak-hour flags."""
    df = df.copy()
    trip_duration_min = (df["drop_time"] - df["pickup_time"]).dt.total_seconds() / 60
    df["trip_duration"] = trip_duration_min.clip(lower=0)

    df["fare_per_km"] = df["fare_amount"] / df["distance_km"]
    df["fare_per_km"] = df["fare_per_km"].replace([np.inf, -np.inf], np.nan)

    peak_hours = {7, 8, 9, 17, 18, 19, 20}
    df["peak_hour"] = df["hour"].isin(peak_hours)

    df = df.dropna(subset=["fare_per_km", "trip_duration"])
    return df


def save_figure(fig: plt.Figure, output_path: Path, title: str) -> None:
    """Standardize chart formatting and save figure — takes explicit fig to avoid global state."""
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def generate_eda_charts(df: pd.DataFrame, output_dir: Path) -> None:
    """Create and save all requested EDA visualizations."""
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    hourly = df.groupby("hour").size().reset_index(name="trip_count")
    sns.lineplot(data=hourly, x="hour", y="trip_count", marker="o", color="#1f77b4", ax=ax)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Number of Trips")
    save_figure(fig, output_dir / "ride_demand_by_hour.png", "Ride Demand by Hour")

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.countplot(data=df, x="weekday", order=weekday_order, color="#ff7f0e", ax=ax)
    ax.tick_params(axis="x", rotation=25)
    ax.set_xlabel("Weekday")
    ax.set_ylabel("Number of Trips")
    save_figure(fig, output_dir / "ride_demand_by_weekday.png", "Ride Demand by Weekday")

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(df["distance_km"], bins=40, kde=True, color="#2ca02c", ax=ax)
    ax.set_xlabel("Trip Distance (km)")
    ax.set_ylabel("Count")
    save_figure(fig, output_dir / "trip_distance_distribution.png", "Distribution of Trip Distance")

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.scatterplot(data=df, x="distance_km", y="fare_amount", alpha=0.35, s=25, color="#d62728", ax=ax)
    sns.regplot(
        data=df, x="distance_km", y="fare_amount",
        scatter=False, color="black", line_kws={"linewidth": 1.4}, ax=ax,
    )
    ax.set_xlabel("Distance (km)")
    ax.set_ylabel("Fare Amount")
    save_figure(fig, output_dir / "fare_vs_distance.png", "Fare vs Distance")

    # Approximate pickup zones by rounding coordinates to 2 decimals.
    top_pickup = df.copy()
    top_pickup["pickup_zone"] = (
        top_pickup["city"].astype(str)
        + " | "
        + top_pickup["pickup_lat"].round(2).astype(str)
        + ", "
        + top_pickup["pickup_lng"].round(2).astype(str)
    )
    top_pickup = (
        top_pickup.groupby("pickup_zone")
        .size()
        .sort_values(ascending=False)
        .head(10)
        .reset_index(name="trip_count")
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=top_pickup, x="trip_count", y="pickup_zone", color="#17becf", ax=ax)
    ax.set_xlabel("Number of Trips")
    ax.set_ylabel("Pickup Location (Approx Zone)")
    save_figure(fig, output_dir / "top_pickup_locations.png", "Top Pickup Locations")


def export_powerbi_summary_tables(df: pd.DataFrame, output_dir: Path) -> None:
    """Export pre-aggregated summary tables for quick Power BI visuals."""
    trips_by_hour = df.groupby("hour").size().reset_index(name="trip_count")
    trips_by_hour.to_csv(output_dir / "trips_by_hour.csv", index=False)

    trips_by_weekday = (
        df.groupby(["weekday_num", "weekday"]).size().reset_index(name="trip_count").sort_values("weekday_num")
    )
    trips_by_weekday.to_csv(output_dir / "trips_by_weekday.csv", index=False)

    fare_distance_by_city = (
        df.groupby("city")
        .agg(
            trip_count=("trip_id", "count"),
            avg_fare=("fare_amount", "mean"),
            avg_distance_km=("distance_km", "mean"),
        )
        .reset_index()
        .sort_values("trip_count", ascending=False)
    )
    # Round averages so Power BI CSVs are clean out of the box
    fare_distance_by_city["avg_fare"] = fare_distance_by_city["avg_fare"].round(2)
    fare_distance_by_city["avg_distance_km"] = fare_distance_by_city["avg_distance_km"].round(2)
    fare_distance_by_city.to_csv(output_dir / "city_fare_distance_summary.csv", index=False)


def demand_regression(df: pd.DataFrame, output_dir: Path) -> tuple[pd.DataFrame, float, float]:
    """Fit simple linear regression for demand using hour and weekday."""
    demand = df.groupby(["hour", "weekday_num"]).size().reset_index(name="trip_count")

    x = demand[["hour", "weekday_num"]].to_numpy(dtype=float)
    y = demand["trip_count"].to_numpy(dtype=float)

    # Add intercept column and solve least squares.
    x_design = np.column_stack([np.ones(len(x)), x])
    coeffs, _, _, _ = np.linalg.lstsq(x_design, y, rcond=None)

    y_pred = x_design @ coeffs
    demand["predicted_trip_count"] = y_pred

    rmse = float(np.sqrt(np.mean((y - y_pred) ** 2)))
    mae = float(np.mean(np.abs(y - y_pred)))

    coeff_df = pd.DataFrame(
        {
            "feature": ["intercept", "hour", "weekday_num"],
            "coefficient": coeffs,
        }
    )
    coeff_df.to_csv(output_dir / "demand_regression_coefficients.csv", index=False)

    metrics_df = pd.DataFrame({"metric": ["RMSE", "MAE"], "value": [rmse, mae]})
    metrics_df.to_csv(output_dir / "demand_regression_metrics.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.scatterplot(x=y, y=y_pred, color="#9467bd", s=30, ax=ax)
    min_v = min(y.min(), y_pred.min())
    max_v = max(y.max(), y_pred.max())
    ax.plot([min_v, max_v], [min_v, max_v], linestyle="--", color="black", linewidth=1)
    ax.set_xlabel("Actual Trip Count")
    ax.set_ylabel("Predicted Trip Count")
    save_figure(fig, output_dir / "demand_prediction_actual_vs_predicted.png", "Demand Prediction: Actual vs Predicted")

    return demand, rmse, mae


def summarize_insights(df: pd.DataFrame, demand_df: pd.DataFrame, rmse: float, mae: float, output_dir: Path) -> None:
    """Write concise analysis findings for project documentation."""
    peak_hour = int(df.groupby("hour").size().idxmax())
    busiest_weekday = str(df.groupby("weekday").size().idxmax())
    avg_fare = float(df["fare_amount"].mean())
    avg_distance = float(df["distance_km"].mean())

    summary = [
        "Ride Sharing Demand and Fare Analysis - Key Insights",
        f"Total cleaned trips: {len(df):,}",
        f"Peak demand hour: {peak_hour}:00",
        f"Busiest weekday: {busiest_weekday}",
        f"Average fare: {avg_fare:.2f}",
        f"Average distance: {avg_distance:.2f} km",
        f"Demand model RMSE: {rmse:.3f}",
        f"Demand model MAE: {mae:.3f}",
    ]

    (output_dir / "insights_summary.txt").write_text("\n".join(summary), encoding="utf-8")


def run_pipeline(project_root: Path) -> None:
    """Execute end-to-end processing and analysis pipeline."""
    data_file = project_root / "data" / "uber_trips_dataset_50k.csv"
    output_dir = project_root / "output"

    print("Step 1/6: Loading raw data…")
    raw_df = load_data(data_file)

    print("Step 2/6: Cleaning data…")
    cleaned_df = clean_data(raw_df)

    print("Step 3/6: Adding time features…")
    featured_df = add_time_features(cleaned_df)

    print("Step 4/6: Removing outliers…")
    filtered_df = remove_iqr_outliers(featured_df, columns=["fare_amount", "distance_km"])

    print("Step 5/6: Engineering features…")
    final_df = engineer_features(filtered_df)

    print("Step 6/6: Generating charts, tables, and model outputs…")
    generate_eda_charts(final_df, output_dir=output_dir)
    export_powerbi_summary_tables(final_df, output_dir=output_dir)
    demand_df, rmse, mae = demand_regression(final_df, output_dir=output_dir)

    final_df.to_csv(project_root / "data" / "cleaned_uber_trips.csv", index=False)
    demand_df.to_csv(output_dir / "demand_prediction_table.csv", index=False)
    summarize_insights(final_df, demand_df, rmse, mae, output_dir=output_dir)

    print("\nPipeline completed successfully.")
    print(f"  Cleaned dataset : {project_root / 'data' / 'cleaned_uber_trips.csv'}")
    print(f"  Charts & outputs: {output_dir}")


if __name__ == "__main__":
    run_pipeline(Path(__file__).resolve().parent.parent)