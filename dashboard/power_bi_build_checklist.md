# Power BI Build Checklist

## 1. Import Data
1. Open Power BI Desktop.
2. Select Get Data -> Text/CSV.
3. Choose `data/cleaned_uber_trips.csv`.
4. Click Transform Data.

## 2. Validate Data Types
- `trip_id`: Whole number
- `pickup_time`, `drop_time`: Date/Time
- `distance_km`, `fare_amount`, `trip_duration`, `fare_per_km`: Decimal number
- `hour`, `day`, `month`, `weekday_num`: Whole number
- `weekday`, `city`: Text
- `peak_hour`: True/False

## 3. Model Setup
1. Ensure table name is `cleaned_uber_trips`.
2. In Data view, select `weekday`.
3. Use Sort by Column -> `weekday_num`.
4. Create all measures from `dax_measures.md`.

## 4. Build Visuals
1. KPI Card: `Total Trips`
2. KPI Card: `Avg Fare`
3. KPI Card: `Avg Distance`
4. Line Chart:
   - X-axis: `hour`
   - Y-axis: `Total Trips`
5. Bar Chart:
   - Y-axis: `weekday`
   - X-axis: `Total Trips`
6. Map:
   - Latitude: `pickup_lat`
   - Longitude: `pickup_lng`
   - Bubble size: `Total Trips`
   - Legend (optional): `city`
7. Scatter Chart:
   - X: `distance_km`
   - Y: `fare_amount`
   - Legend: `city`
   - Details: `trip_id`

## 5. Add Slicers
- `city`
- `month`
- `weekday`
- `peak_hour`

## 6. Add Prediction View (Optional)
1. Import `output/demand_prediction_table.csv` as a second table.
2. Create line chart:
   - X-axis: `hour`
   - Values: `trip_count` and `predicted_trip_count`
   - Small multiples (optional): `weekday_num`

## 7. QA Before Publish
- Confirm KPI values match summary in `output/insights_summary.txt`.
- Validate weekday sort order is Monday -> Sunday.
- Check map uses latitude/longitude numeric fields.
- Verify filters update all charts.
