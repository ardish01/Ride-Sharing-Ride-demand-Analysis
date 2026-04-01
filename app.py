from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from config import FARE_CURRENCY, HIST_BINS, MAP_ROW_LIMIT, SCATTER_SAMPLE_SIZE

st.set_page_config(
    page_title="Ride Sharing Demand and Fare Analysis",
    page_icon="🚕",
    layout="wide",
)

sns.set_theme(style="whitegrid")


@st.cache_data
def load_data(csv_path: Path) -> pd.DataFrame:
    with st.spinner("Loading data…"):
        df = pd.read_csv(csv_path)
    if "pickup_time" in df.columns:
        df["pickup_time"] = pd.to_datetime(df["pickup_time"], errors="coerce")
    if "drop_time" in df.columns:
        df["drop_time"] = pd.to_datetime(df["drop_time"], errors="coerce")
    return df


def find_cleaned_dataset() -> Path | None:
    """Find cleaned dataset in common locations even if app file is moved."""
    script_dir = Path(__file__).resolve().parent
    cwd = Path.cwd()

    candidates = [
        script_dir / "data" / "cleaned_uber_trips.csv",
        script_dir.parent / "data" / "cleaned_uber_trips.csv",
        cwd / "data" / "cleaned_uber_trips.csv",
        cwd / "cleaned_uber_trips.csv",
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    # Last fallback: search upwards from script and current working directory.
    roots = [script_dir, cwd]
    for root in roots:
        for parent in [root, *root.parents]:
            candidate = parent / "data" / "cleaned_uber_trips.csv"
            if candidate.exists():
                return candidate

    return None


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")

    city_options = sorted(df["city"].dropna().astype(str).unique().tolist())
    selected_cities = st.sidebar.multiselect("City", city_options, default=city_options)

    month_options = sorted(df["month"].dropna().astype(int).unique().tolist())
    selected_months = st.sidebar.multiselect("Month", month_options, default=month_options)

    weekday_options = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    weekday_available = [d for d in weekday_options if d in set(df["weekday"].dropna().unique())]
    selected_weekdays = st.sidebar.multiselect("Weekday", weekday_available, default=weekday_available)

    peak_mode = st.sidebar.selectbox("Peak Hour", ["All", "Peak Only", "Non-Peak Only"])

    filtered = df.copy()
    filtered = filtered[filtered["city"].astype(str).isin(selected_cities)]
    filtered = filtered[filtered["month"].astype(int).isin(selected_months)]
    filtered = filtered[filtered["weekday"].isin(selected_weekdays)]

    # Use direct boolean column — avoids == True / == False linting warnings
    if peak_mode == "Peak Only":
        filtered = filtered[filtered["peak_hour"]]
    elif peak_mode == "Non-Peak Only":
        filtered = filtered[~filtered["peak_hour"]]

    return filtered


def render_kpis(df: pd.DataFrame) -> None:
    total_trips = int(len(df))
    # Guard all aggregates uniformly so an empty df never produces NaN metrics
    avg_fare = float(df["fare_amount"].mean()) if total_trips else 0.0
    avg_distance = float(df["distance_km"].mean()) if total_trips else 0.0
    avg_duration = float(df["trip_duration"].mean()) if total_trips else 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Trips", f"{total_trips:,}")
    c2.metric("Avg Fare", f"{FARE_CURRENCY}{avg_fare:.2f}")
    c3.metric("Avg Distance (km)", f"{avg_distance:.2f}")
    c4.metric("Avg Duration (min)", f"{avg_duration:.1f}")


def render_charts(df: pd.DataFrame) -> None:
    left, right = st.columns(2)

    with left:
        st.subheader("Trips by Hour")
        hourly = df.groupby("hour").size().reindex(range(24), fill_value=0)
        st.line_chart(hourly)

        st.subheader("Trip Distance Distribution")
        fig1, ax1 = plt.subplots(figsize=(8, 4))
        sns.histplot(df["distance_km"], bins=HIST_BINS, kde=True, ax=ax1, color="#2ca02c")
        ax1.set_xlabel("Distance (km)")
        ax1.set_ylabel("Count")
        st.pyplot(fig1)
        plt.close(fig1)

    with right:
        st.subheader("Trips by Weekday")
        order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        weekday_counts = (
            df.groupby("weekday").size().reindex(order, fill_value=0).reset_index(name="trip_count")
        )
        st.bar_chart(weekday_counts.set_index("weekday"))

        st.subheader("Fare vs Distance")
        fig2, ax2 = plt.subplots(figsize=(8, 4))
        sns.scatterplot(
            data=df.sample(min(len(df), SCATTER_SAMPLE_SIZE), random_state=42),
            x="distance_km",
            y="fare_amount",
            alpha=0.35,
            s=25,
            ax=ax2,
            color="#d62728",
        )
        ax2.set_xlabel("Distance (km)")
        ax2.set_ylabel("Fare Amount")
        st.pyplot(fig2)
        plt.close(fig2)


def render_map(df: pd.DataFrame) -> None:
    st.subheader("Pickup Map")

    # Guard against datasets that don't have coordinate columns
    required_cols = {"pickup_lat", "pickup_lng"}
    if not required_cols.issubset(df.columns):
        st.info("Pickup coordinates not available in this dataset — map skipped.")
        return

    map_df = (
        df[["pickup_lat", "pickup_lng"]]
        .rename(columns={"pickup_lat": "lat", "pickup_lng": "lon"})
        .dropna()
        .head(MAP_ROW_LIMIT)
    )
    st.map(map_df)


def main() -> None:
    st.title("Ride Sharing Demand and Fare Analysis")
    st.caption("Interactive dashboard powered by Streamlit")

    data_path = find_cleaned_dataset()

    if data_path is None:
        st.error(
            "cleaned_uber_trips.csv not found. Keep it in a data folder or run scripts/analyze_uber_data.py first."
        )
        st.info("Tip: If you run from project root, data should be at ./data/cleaned_uber_trips.csv")
        return

    st.caption(f"Using data file: {data_path}")
    df = load_data(data_path)
    filtered_df = apply_filters(df)

    if filtered_df.empty:
        st.warning("No records after applying filters. Please broaden selections.")
        return

    render_kpis(filtered_df)
    st.divider()
    render_charts(filtered_df)
    st.divider()
    render_map(filtered_df)

    st.subheader("Top Pickup Locations")
    top_locations = filtered_df.groupby("city").size().sort_values(ascending=False).head(10)
    st.dataframe(top_locations.reset_index(name="trip_count"), use_container_width=True)


if __name__ == "__main__":
    main()