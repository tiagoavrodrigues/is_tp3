from __future__ import annotations

import csv
from typing import Dict, Tuple


def enrich_csv_with_weather(
    normalized_path: str,
    enriched_path: str,
    weather_map: Dict[str, Tuple[float, float]],
    latitude: float,
    longitude: float,
    weather_source: str = "open-meteo",
) -> None:
    """
    Streams normalized CSV -> writes enriched CSV by adding weather columns.

    Expects normalized CSV to contain a 'delivery_date' column in ISO format (YYYY-MM-DD).

    Adds columns:
      - temp_min_c
      - temp_max_c
      - latitude
      - longitude
      - weather_source
    """
    with open(normalized_path, "r", encoding="utf-8", newline="") as fin:
        reader = csv.DictReader(fin)
        if reader.fieldnames is None:
            raise ValueError("Normalized CSV is missing headers.")

        in_fields = list(reader.fieldnames)

        extra_fields = [
            "temp_min_c",
            "temp_max_c",
            "latitude",
            "longitude",
            "weather_source",
        ]
        out_fields = in_fields + [f for f in extra_fields if f not in in_fields]

        with open(enriched_path, "w", encoding="utf-8", newline="") as fout:
            writer = csv.DictWriter(fout, fieldnames=out_fields)
            writer.writeheader()

            for row in reader:
                delivery_date = (row.get("delivery_date") or "").strip()
                if not delivery_date:
                    #raise ValueError("Row missing 'delivery_date'.")
                    continue

                temps = weather_map.get(delivery_date)
                if temps is None:
                    # Fail fast: either your weather range didn't cover this date
                    # or the date parsing/normalization is inconsistent.
                    raise KeyError(
                        f"No weather data for delivery_date={delivery_date}. "
                        f"Weather map keys sample={list(weather_map.keys())[:3]}"
                    )

                tmin, tmax = temps

                row["temp_min_c"] = f"{tmin:.1f}"
                row["temp_max_c"] = f"{tmax:.1f}"
                row["latitude"] = str(latitude)
                row["longitude"] = str(longitude)
                row["weather_source"] = weather_source

                writer.writerow(row)
