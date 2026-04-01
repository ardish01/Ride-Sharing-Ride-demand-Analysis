# Ride Sharing Demand and Fare Analysis

## Project Objective
Analyze Uber ride-sharing data to uncover demand patterns, peak ride periods, fare behavior, and location-level trends. The final cleaned dataset is prepared for Power BI dashboard development.

## Dataset Description
- Source file: `data/uber_trips_dataset_50k.csv`
- Record type: Trip-level ride records
- Key fields used:
  - `pickup_time`, `drop_time`
  - `distance_km`, `fare_amount`
  - `pickup_lat`, `pickup_lng`
  - `city`, `status`

## Project Structure
- `data/`: raw and cleaned datasets
- `notebooks/`: analysis notebook
- `scripts/`: reusable Python processing scripts
- `output/`: generated charts and model artifacts
- `dashboard/`: Power BI guidance documentation

## Libraries Used
- pandas
- numpy
- matplotlib
- seaborn
- streamlit
- sqlite3 (built into Python standard library)

## Analysis Workflow
1. Load the raw Uber trips CSV.
2. Clean data:
   - keep only completed rides
   - parse datetime fields (`pickup_time`, `drop_time`)
   - remove nulls in critical columns
   - remove invalid rows (`distance_km <= 0`, `fare_amount <= 0`)
3. Extract time-based features:
   - `hour`, `day`, `weekday`, `month`
   - compatibility field: `pickup_datetime`
4. Remove outliers with IQR filtering on:
   - `fare_amount`
   - `distance_km`
5. Engineer additional features:
   - `trip_duration` (minutes)
   - `fare_per_km`
   - `peak_hour` (boolean)
6. Generate EDA charts in `output/`.
7. Build a simple linear regression demand model using `hour` and `weekday_num`.
8. Export cleaned dataset for Power BI as `data/cleaned_uber_trips.csv`.

## How to Run

### Prerequisites
1. Ensure Python 3.10+ is installed.
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

### Step 1: Process Raw Data (Required First Time)
Generate cleaned dataset, visualizations, and model artifacts:

```powershell
python .\scripts\analyze_uber_data.py
```

**Output:**
- Cleaned dataset: `data/cleaned_uber_trips.csv`
- EDA charts: `output/*.png`
- Power BI tables: `output/*.csv`

### Step 2: Launch Interactive Dashboard
Run the Streamlit app:

```powershell
streamlit run .\app.py
```

The dashboard automatically finds the cleaned dataset and displays:
- Trip KPIs (total, avg fare, avg distance, avg duration)
- Interactive filters (city, month, weekday, peak hours)
- Visualizations (trips by hour/weekday, distance distribution, fare vs distance)
- Pickup map
- Top 10 pickup locations

### Step 3 (Optional): Run SQL Analysis Pipeline
Generate SQL-based insights and additional summary tables:

```powershell
python .\scripts\sql_analysis.py
```

**Output:** `output/sql/*.csv` with aggregated demand patterns

## Outputs Generated
### Cleaned Data
- `data/cleaned_uber_trips.csv`

### EDA Visualizations (`output/`)
- `ride_demand_by_hour.png`
- `ride_demand_by_weekday.png`
- `trip_distance_distribution.png`
- `fare_vs_distance.png`
- `top_pickup_locations.png`

### Bonus Demand Prediction Artifacts (`output/`)
- `demand_prediction_table.csv`
- `demand_prediction_actual_vs_predicted.png`
- `demand_regression_coefficients.csv`
- `demand_regression_metrics.csv`

### Power BI Helper Tables (`output/`)
- `trips_by_hour.csv`
- `trips_by_weekday.csv`
- `city_fare_distance_summary.csv`

### SQL Outputs (`output/sql/`)
- `sql_peak_demand_by_hour.csv`
- `sql_demand_by_weekday.csv`
- `sql_city_fare_distance_trend.csv`
- `sql_monthly_demand_trend.csv`
- `sql_peak_vs_nonpeak.csv`
- `sql_top_pickup_zones.csv`
- `sql_analysis_summary.txt`

### SQL Database
- `data/uber_trips.db`

## Insights Discovered (Current Run)
- Total cleaned trips: **42,025**
- Peak demand hour: **00:00**
- Busiest weekday: **Wednesday**
- Average fare: **15.76**
- Average distance: **6.92 km**
- Linear regression demand model:
  - RMSE: **10.908**
  - MAE: **6.929**

## Power BI Dashboard Suggestions
Build the dashboard using `data/cleaned_uber_trips.csv` with the following visuals:

1. KPI Cards:
   - Total Trips (`COUNT(trip_id)`)
   - Average Fare (`AVERAGE(fare_amount)`)
   - Average Distance (`AVERAGE(distance_km)`)
2. Line Chart:
   - Axis: `hour`
   - Value: trip count
3. Bar Chart:
   - Axis: `weekday`
   - Value: trip count
   - Sort by weekday order (Mon -> Sun)
4. Map Visualization:
   - Latitude: `pickup_lat`
   - Longitude: `pickup_lng`
   - Size: trip count (or use density layer)
5. Scatter Plot:
   - X-axis: `distance_km`
   - Y-axis: `fare_amount`
   - Optional legend: `city`

## Script Notes
The pipeline script is modular and function-based for readability and reuse:
- `load_data`
- `clean_data`
- `add_time_features`
- `remove_iqr_outliers`
- `engineer_features`
- `generate_eda_charts`
- `export_powerbi_summary_tables`
- `demand_regression`
- `run_pipeline`

SQL module:
- `scripts/sql_analysis.py`
- `scripts/sql_queries.sql`

## Dashboard Build Kit
- `dashboard/power_bi_dashboard_guide.md`
- `dashboard/power_bi_build_checklist.md`
- `dashboard/dax_measures.md`
- `dashboard/ride_sharing_theme.json`
- `dashboard/streamlit_app.py`
