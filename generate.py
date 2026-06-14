import csv
import random
import time
import os
from datetime import datetime, timedelta

# ============ НАСТРОЙКИ ============
OUTPUT_FILE = "data.csv"
TARGET_SIZE_GB = 1.15
APPROX_ROW_SIZE_BYTES = 85
# ===================================

AIRLINES = [
    "Aeroflot", "S7_Airlines", "Pobeda", "Ural_Airlines",
    "Turkish_Airlines", "Emirates", "Lufthansa", "Air_France",
    "Qatar_Airways", "British_Airways", "KLM", "Finnair"
]

FLIGHT_CODES = ["SU", "S7", "DP", "U6", "TK", "EK", "LH", "AF", "QR", "BA", "KL", "AY"]

CITIES = [
    "Moscow", "Saint_Petersburg", "Dubai", "Istanbul", "London",
    "Paris", "Berlin", "New_York", "Tokyo", "Beijing", "Bangkok",
    "Rome", "Madrid", "Barcelona", "Amsterdam", "Vienna",
    "Prague", "Helsinki", "Stockholm", "Oslo", "Copenhagen",
    "Zurich", "Geneva", "Milan", "Warsaw", "Budapest",
    "Athens", "Lisbon", "Dublin", "Brussels"
]


def generate_flight_number(airline_index):
    code = FLIGHT_CODES[airline_index]
    number = random.randint(1000, 9999)
    return f"{code}{number}"


def generate_departure_time():
    start = datetime(2026, 1, 1, 0, 0, 0)
    end = datetime(2026, 12, 31, 23, 59, 59)
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


def generate_row(flight_id):
    airline_idx = random.randint(0, len(AIRLINES) - 1)
    airline = AIRLINES[airline_idx]
    flight_number = generate_flight_number(airline_idx)

    dep_city = random.choice(CITIES)
    arr_city = random.choice(CITIES)
    while arr_city == dep_city:
        arr_city = random.choice(CITIES)

    dep_time = generate_departure_time()
    duration = random.randint(45, 900)
    price = round(random.uniform(5000.0, 250000.0), 2)

    return [
        flight_id,
        airline,
        flight_number,
        dep_city,
        arr_city,
        dep_time.strftime("%Y-%m-%d %H:%M:%S"),
        duration,
        price
    ]


def main():
    print("=" * 50, flush=True)
    print("ГЕНЕРАТОР АВИАРЕЙСОВ v1.0", flush=True)
    print("=" * 50, flush=True)

    target_bytes = int(TARGET_SIZE_GB * 1024 ** 3)
    total_rows = target_bytes // APPROX_ROW_SIZE_BYTES
    print(f"Целевой размер: {TARGET_SIZE_GB} ГБ", flush=True)
    print(f"Примерное количество строк: {total_rows:,}", flush=True)
    print(flush=True)

    start_time = time.time()
    last_report = start_time

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "flight_id", "airline", "flight_number",
            "departure_city", "arrival_city",
            "departure_time", "duration_min", "ticket_price"
        ])

        for i in range(1, total_rows + 1):
            row = generate_row(i)
            writer.writerow(row)

            now = time.time()
            if now - last_report >= 5:
                elapsed = now - start_time
                percent = (i / total_rows) * 100
                file_size = os.path.getsize(OUTPUT_FILE) / (1024 ** 3)
                speed = i / elapsed if elapsed > 0 else 0
                print(f"  [{percent:5.1f}%] Строк: {i:,} | "
                      f"Размер: {file_size:.2f} ГБ | "
                      f"Скорость: {speed:,.0f} строк/с", flush=True)
                last_report = now

    elapsed_total = time.time() - start_time
    final_size = os.path.getsize(OUTPUT_FILE) / (1024 ** 3)

    print(flush=True)
    print("=" * 50, flush=True)
    print("ГОТОВО!", flush=True)
    print(f"  Файл: {OUTPUT_FILE}", flush=True)
    print(f"  Строк: {total_rows:,}", flush=True)
    print(f"  Размер: {final_size:.2f} ГБ", flush=True)
    print(f"  Время: {elapsed_total:.1f} сек ({elapsed_total/60:.1f} мин)", flush=True)
    print("=" * 50, flush=True)


if __name__ == "__main__":
    main()