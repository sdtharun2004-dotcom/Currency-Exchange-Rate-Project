
import os
import requests
import pandas as pd
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# Get API key securely from GitHub
API_KEY = os.environ["EXCHANGE_RATE_API_KEY"]

BASE = "EUR"
CURRENCIES = ["USD", "GBP", "INR", "CAD", "AUD"]

# STEP 1: Fetch latest API data
url = (
    f"https://v6.exchangerate-api.com/v6/"
    f"{API_KEY}/latest/{BASE}"
)

response = requests.get(url, timeout=30)
response.raise_for_status()

data = response.json()

if data.get("result") != "success":
    raise ValueError(data.get("error-type", "API failed"))

print("API connected successfully!")

# STEP 2: Extract and clean data
rate_date = datetime.fromtimestamp(
    data["time_last_update_unix"],
    tz=timezone.utc
).date().isoformat()

collected_at = datetime.now(
    timezone.utc
).isoformat()

records = []

for currency in CURRENCIES:
    rate = float(data["conversion_rates"][currency])

    if rate <= 0:
        raise ValueError("Invalid exchange rate")

    records.append({
        "Date": rate_date,
        "Base_Currency": BASE,
        "Target_Currency": currency,
        "Exchange_Rate": rate,
        "Collected_At": collected_at
    })

new_df = pd.DataFrame(records)

# STEP 3: Load existing historical CSV
csv_file = Path("Currency_Exchange_History.csv")

if csv_file.exists():
    history = pd.read_csv(csv_file)

    # Preserve earlier records from the same update date
    # rather than duplicating them
    existing_keys = set(
        zip(
            history["Date"],
            history["Base_Currency"],
            history["Target_Currency"]
        )
    )

    new_df = new_df[
        ~new_df.apply(
            lambda row: (
                row["Date"],
                row["Base_Currency"],
                row["Target_Currency"]
            ) in existing_keys,
            axis=1
        )
    ]

    history = pd.concat(
        [history, new_df],
        ignore_index=True
    )
else:
    history = new_df.copy()

  row["Date"],
                row["Base_Currency"],
                row["Target_Currency"]
            ) in existing_keys,
            axis=1
        )
    ]

  row["Date"],
                row["Base_Currency"],
                row["Target_Currency"]
            ) in existing_keys,
            axis=1
        )
    ]

    Date TEXT NOT NULL,
    Base_Currency TEXT NOT NULL,
    Target_Currency TEXT NOT NULL,
    Exchange_Rate REAL NOT NULL,
    Collected_At TEXT,
    PRIMARY KEY (Date, Base_Currency, Target_Currency)
)
""")

# STEP 6: Save records to SQLite
rows = list(
    history[
        [
            "Date",
            "Base_Currency",
            "Target_Currency",
            "Exchange_Rate",
            "Collected_At"
        ]
    ].itertuples(index=False, name=None)
)

conn.executemany("""
INSERT OR IGNORE INTO exchange_rates
(Date, Base_Currency, Target_Currency,
 Exchange_Rate, Collected_At)
VALUES (?, ?, ?, ?, ?)
""", rows)

conn.commit()

# STEP 7: Verify database
count = conn.execute(
    "SELECT COUNT(*) FROM exchange_rates"
).fetchone()[0]

conn.close()

# Save updated CSV
history.to_csv(csv_file, index=False)

print("Data updated successfully!")
print("API rate date:", rate_date)
print("CSV records:", len(history))
print("SQLite records:", count)
print(history.tail())
