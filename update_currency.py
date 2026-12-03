
import os
import requests
import pandas as pd
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# STEP 1: Get API key from GitHub Secrets
API_KEY = os.environ["EXCHANGE_RATE_API_KEY"].strip()

BASE = "EUR"
CURRENCIES = ["USD", "GBP", "INR", "CAD", "AUD"]

# STEP 2: Connect to ExchangeRate-API
url = (
    f"https://v6.exchangerate-api.com/v6/"
    f"{API_KEY}/latest/{BASE}"
)

response = requests.get(url, timeout=30)
response.raise_for_status()

data = response.json()

if data.get("result") != "success":
    raise ValueError(
        data.get("error-type", "API connection failed")
    )

print("API connected successfully!")

# STEP 3: Get the API update date
rate_date = datetime.fromtimestamp(
    data["time_last_update_unix"],
    tz=timezone.utc
).date().isoformat()

collected_at = datetime.now(
    timezone.utc
).isoformat()

# STEP 4: Collect and validate currency data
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

print("\nLatest Currency Exchange Rates:")
print(new_df)

# STEP 5: Load previous CSV data
csv_file = Path("Currency_Exchange_History.csv")

if csv_file.exists():
    old_df = pd.read_csv(csv_file)

    history = pd.concat(
        [old_df, new_df],
        ignore_index=True
    )
else:
    history = new_df.copy()

# STEP 6: Clean the dataset
history["Exchange_Rate"] = pd.to_numeric(
    history["Exchange_Rate"],
    errors="coerce"
)

history = history.dropna(
    subset=[
        "Date",
        "Base_Currency",
        "Target_Currency",
        "Exchange_Rate"
    ]
)

history = history[
    history["Exchange_Rate"] > 0
]

# Remove duplicate observations
history = history.drop_duplicates(
    subset=[
        "Date",
        "Base_Currency",
        "Target_Currency"
    ],
    keep="last"
)

history = history.sort_values(
    ["Date", "Target_Currency"]
).reset_index(drop=True)

# STEP 7: Create SQLite database
conn = sqlite3.connect("Currency_Exchange.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS exchange_rates (
    Date TEXT NOT NULL,
    Base_Currency TEXT NOT NULL,
    Target_Currency TEXT NOT NULL,
    Exchange_Rate REAL NOT NULL,
    Collected_At TEXT,
    PRIMARY KEY (
        Date,
        Base_Currency,
        Target_Currency
    )
)
""")

# STEP 8: Insert or update database records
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
INSERT OR REPLACE INTO exchange_rates (
    Date,
    Base_Currency,
    Target_Currency,
    Exchange_Rate,
    Collected_At
)
VALUES (?, ?, ?, ?, ?)
""", rows)

conn.commit()

# STEP 9: Verify SQLite database
count = conn.execute(
    "SELECT COUNT(*) FROM exchange_rates"
).fetchone()[0]

print("\nSQLite database updated successfully!")
print("Total database records:", count)

result = pd.read_sql_query(
    """
    SELECT *
    FROM exchange_rates
    ORDER BY Date DESC, Target_Currency
    LIMIT 10
    """,
    conn
)

print(result)

conn.close()

# STEP 10: Save updated CSV
history.to_csv(csv_file, index=False)

print("\nCSV updated successfully!")
print("API update date:", rate_date)
print("Total CSV records:", len(history))
print("Total SQLite records:", count)

print("\nCurrency Exchange Rate Pipeline Completed!")


import pandas as pd

df = pd.read_csv("Currency_Exchange_History.csv")

print("Historical dates:", df["Date"].nunique())

print("\nRecords by currency:")
print(
    df.groupby("Target_Currency")["Date"].nunique()
)

print("\n========== AUTOMATION CHECK ==========")
print("GitHub run date:",
      datetime.now(timezone.utc).date())

print("API update date:", rate_date)

print("CSV file exists:", csv_file.exists())

print("Historical dates available:")
print(sorted(history["Date"].astype(str).unique()))

print("\nTotal historical records:", len(history))

print("\nRecords by currency:")
print(
    history.groupby("Target_Currency")["Date"].nunique()
)

print("\nLatest currency data:")
print(
    history.groupby("Target_Currency").tail(1)
)

print("======================================")
history.to_csv(csv_file, index=False)

# STEP 11: Calculate daily percentage changes

percentage_df = history.copy()

percentage_df = percentage_df.sort_values(
    ["Base_Currency", "Target_Currency", "Date"]
)

percentage_df["Previous_Rate"] = percentage_df.groupby(
    ["Base_Currency", "Target_Currency"]
)["Exchange_Rate"].shift(1)

percentage_df["Percentage_Change"] = (
    (percentage_df["Exchange_Rate"]
     - percentage_df["Previous_Rate"])
    / percentage_df["Previous_Rate"]
) * 100

def rate_status(change):
    if pd.isna(change):
        return "No previous data"
    elif change > 0:
        return "Increased"
    elif change < 0:
        return "Decreased"
    return "No change"

percentage_df["Status"] = (
    percentage_df["Percentage_Change"].apply(rate_status)
)

latest_changes = (
    percentage_df.groupby(
        ["Base_Currency", "Target_Currency"]
    )
    .tail(1)
    .copy()
)

latest_changes["Change"] = (
    latest_changes["Percentage_Change"]
    .apply(
        lambda x: "N/A" if pd.isna(x)
        else f"{x:+.2f}%"
    )
)

output = latest_changes[
    [
        "Target_Currency",
        "Exchange_Rate",
        "Previous_Rate",
        "Change",
        "Status"
    ]
].rename(columns={
    "Target_Currency": "Currency",
    "Exchange_Rate": "Current rate",
    "Previous_Rate": "Previous rate"
})

output.to_csv(
    "Currency_Daily_Percentage_Changes.csv",
    index=False
)

print("\nLatest Daily Percentage Changes:")
print(output.to_string(index=False))
output.to_csv(
    "Currency_Daily_Percentage_Changes.csv",
    index=False
)

print("Moving averages saved successfully!")

# STEP 12: Calculate 7-Day and 30-Day Moving Averages

print("\n========== MOVING AVERAGES ==========")

# Copy historical exchange rate data
moving_df = history.copy()

# Convert date column to datetime
moving_df["Date"] = pd.to_datetime(
    moving_df["Date"],
    errors="coerce",
    utc=True
)

# Convert exchange rates to numbers
moving_df["Exchange_Rate"] = pd.to_numeric(
    moving_df["Exchange_Rate"],
    errors="coerce"
)

# Remove invalid records
moving_df = moving_df.dropna(
    subset=[
        "Date",
        "Base_Currency",
        "Target_Currency",
        "Exchange_Rate"
    ]
)

moving_df = moving_df[
    moving_df["Exchange_Rate"] > 0
].copy()

# Remove duplicate date/currency records
moving_df = moving_df.drop_duplicates(
    subset=[
        "Date",
        "Base_Currency",
        "Target_Currency"
    ],
    keep="last"
)

# Sort records
moving_df = moving_df.sort_values(
    ["Base_Currency", "Target_Currency", "Date"]
)

# Calculate moving averages for each currency
results = []

for (base, target), group in moving_df.groupby(
    ["Base_Currency", "Target_Currency"]
):

    group = group.copy()
    group = group.set_index("Date").sort_index()

    # 7-day moving average
    group["Average_7_Days"] = (
        group["Exchange_Rate"]
        .rolling("7D", min_periods=1)
        .mean()
    )

    # 30-day moving average
    group["Average_30_Days"] = (
        group["Exchange_Rate"]
        .rolling("30D", min_periods=1)
        .mean()
    )

    # Count records in each period
    group["Records_7_Days"] = (
        group["Exchange_Rate"]
        .rolling("7D", min_periods=1)
        .count()
        .astype(int)
    )

    group["Records_30_Days"] = (
        group["Exchange_Rate"]
        .rolling("30D", min_periods=1)
        .count()
        .astype(int)
    )

    results.append(group.reset_index())

# Combine all currency results
moving_averages = pd.concat(
    results,
    ignore_index=True
)

# Format dates
moving_averages["Date"] = (
    moving_averages["Date"]
    .dt.strftime("%Y-%m-%d")
)

# Sort final data
moving_averages = moving_averages.sort_values(
    ["Date", "Target_Currency"]
)

# Save to CSV
moving_averages.to_csv(
    "Currency_Moving_Averages.csv",
    index=False
)

# Display latest moving averages
latest_averages = (
    moving_averages.groupby(
        ["Base_Currency", "Target_Currency"]
    )
    .tail(1)
    .copy()
)

print("\nLatest Currency Moving Averages:")

print(
    latest_averages[
        [
            "Target_Currency",
            "Exchange_Rate",
            "Average_7_Days",
            "Average_30_Days",
            "Records_7_Days",
            "Records_30_Days"
        ]
    ].round(4).to_string(index=False)
)

print("\nMoving averages saved successfully!")
print("File: Currency_Moving_Averages.csv")


# STEP 13: Highest and Lowest Historical Exchange Rates

print("\n========== HIGHEST AND LOWEST RATES ==========")

# Copy historical data
extreme_df = history.copy()

# Convert date and rate columns
extreme_df["Date"] = pd.to_datetime(
    extreme_df["Date"], errors="coerce"
)

extreme_df["Exchange_Rate"] = pd.to_numeric(
    extreme_df["Exchange_Rate"], errors="coerce"
)

# Remove invalid data
extreme_df = extreme_df.dropna(
    subset=[
        "Date",
        "Base_Currency",
        "Target_Currency",
        "Exchange_Rate"
    ]
)

extreme_df = extreme_df[
    extreme_df["Exchange_Rate"] > 0
].copy()

# Sort by date
extreme_df = extreme_df.sort_values("Date")

# Find highest rates for each currency
highest_idx = extreme_df.groupby(
    ["Base_Currency", "Target_Currency"]
)["Exchange_Rate"].idxmax()

highest = extreme_df.loc[
    highest_idx,
    [
        "Base_Currency",
        "Target_Currency",
        "Date",
        "Exchange_Rate"
    ]
].rename(columns={
    "Date": "Highest_Date",
    "Exchange_Rate": "Highest_Rate"
})

# Find lowest rates for each currency
lowest_idx = extreme_df.groupby(
    ["Base_Currency", "Target_Currency"]
)["Exchange_Rate"].idxmin()

lowest = extreme_df.loc[
    lowest_idx,
    [
        "Base_Currency",
        "Target_Currency",
        "Date",
        "Exchange_Rate"
    ]
].rename(columns={
    "Date": "Lowest_Date",
    "Exchange_Rate": "Lowest_Rate"
})

# Combine highest and lowest results
extreme_results = highest.merge(
    lowest,
    on=["Base_Currency", "Target_Currency"]
)

# Calculate the difference
extreme_results["Rate_Difference"] = (
    extreme_results["Highest_Rate"]
    - extreme_results["Lowest_Rate"]
)

# Calculate percentage range relative to lowest rate
extreme_results["Difference_Percentage"] = (
    extreme_results["Rate_Difference"]
    / extreme_results["Lowest_Rate"]
) * 100

# Format dates
extreme_results["Highest_Date"] = (
    extreme_results["Highest_Date"]
    .dt.strftime("%Y-%m-%d")
)

extreme_results["Lowest_Date"] = (
    extreme_results["Lowest_Date"]
    .dt.strftime("%Y-%m-%d")
)

# Sort by currency
extreme_results = extreme_results.sort_values(
    "Target_Currency"
).reset_index(drop=True)

# Save results as CSV
extreme_results.to_csv(
    "Currency_Highest_Lowest_Rates.csv",
    index=False
)

# Display results
print("\nHistorical Highest and Lowest Rates:")
print(extreme_results.round(4).to_string(index=False))

print("\nFile saved: Currency_Highest_Lowest_Rates.csv")


