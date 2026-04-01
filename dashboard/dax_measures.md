# DAX Measures for Ride Sharing Dashboard

Create these measures in Power BI after loading `cleaned_uber_trips.csv`.

```DAX
Total Trips = COUNT('cleaned_uber_trips'[trip_id])

Avg Fare = AVERAGE('cleaned_uber_trips'[fare_amount])

Avg Distance = AVERAGE('cleaned_uber_trips'[distance_km])

Avg Trip Duration (Min) = AVERAGE('cleaned_uber_trips'[trip_duration])

Peak Hour Trips =
CALCULATE(
    [Total Trips],
    'cleaned_uber_trips'[peak_hour] = TRUE()
)

Peak Hour % = DIVIDE([Peak Hour Trips], [Total Trips], 0)

Fare per Km (Avg) = AVERAGE('cleaned_uber_trips'[fare_per_km])

Trips (Selected City) = [Total Trips]
```

## Formatting Suggestions
- `Avg Fare`: Currency (2 decimals)
- `Avg Distance`: Decimal (2)
- `Avg Trip Duration (Min)`: Decimal (1)
- `Peak Hour %`: Percentage (1)
- `Fare per Km (Avg)`: Currency (2)
