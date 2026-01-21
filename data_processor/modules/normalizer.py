import csv
from datetime import date
from typing import Optional, Tuple


MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

def normalize_shipping_date(raw_date: str, year: int) -> str:
  if (raw_date == ""): return ""
  day, _, month = raw_date.strip().lower().split(" ")

  month_number = MONTHS[month]
  return date(year, month_number, int(day)).isoformat()

def normalize_availability(raw_value: str) -> str:
  return raw_value.strip().upper()

def normalize_price(raw_price: str) -> float:
  if raw_price == "" or raw_price is None:
    return 0.0
  value = raw_price.replace("€", "").strip()
  value = value.replace(",", ".")
  return float(value)

def normalize_row(row: dict, year: int) -> dict:
    return {
        "category": row.get("category", "").strip(),
        "name": row.get("name", "").strip(),
        "reference": row.get("reference", "").strip(),
        "link": row.get("link", "").strip(),
        "image_url": row.get("image_url", "").strip(),
        "price": normalize_price(row["price"]),
        "store_price": normalize_price(row["store_price"]),
        "delivery_date": normalize_shipping_date(row["shipping_date"], year),
        "availability": normalize_availability(row["availability"]),
    }

def normalize_csv(input_path: str, normalized_path: str, year: int) -> Tuple[str, str]:
    """
    Streams input CSV -> writes normalized CSV.
    Returns (min_delivery_date_iso, max_delivery_date_iso).

    Memory usage: O(1) relative to CSV size.
    """
    output_fields = [
        "category",
        "name",
        "reference",
        "price",
        "store_price",
        "delivery_date",
        "availability",
        "link",
        "image_url",
    ]

    min_date: Optional[str] = None
    max_date: Optional[str] = None

    with open(input_path, "r", encoding="utf-8", newline="") as file_in, \
         open(normalized_path, "w", encoding="utf-8", newline="") as file_out:

        reader = csv.DictReader(file_in)
        writer = csv.DictWriter(file_out, fieldnames=output_fields)
        writer.writeheader()

        for raw_row in reader:
            nrow = normalize_row(raw_row, year)

            date = nrow["delivery_date"]  # ISO string YYYY-MM-DD
            if min_date is None or date < min_date:
                min_date = date
            if max_date is None or date > max_date:
                max_date = date

            # DictWriter writes values as strings; floats become "74.2" etc (fine)
            writer.writerow(nrow)

    if min_date is None or max_date is None:
        raise ValueError("Input CSV had no data rows to normalize.")

    return min_date, max_date
