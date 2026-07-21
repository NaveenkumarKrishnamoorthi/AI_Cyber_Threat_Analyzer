import pandas as pd
import numpy as np

RAW_PATH = r"E:\cyber_threat_analytics\data\raw_login_data.csv"
CLEAN_PATH = r"E:\cyber_threat_analytics\data\cleaned_login_data.csv"

df = pd.read_csv(RAW_PATH)
print(f"Loaded raw data: {df.shape[0]} rows, {df.shape[1]} columns")

# --- 1. Remove exact duplicate rows ---
before = len(df)
df = df.drop_duplicates()
print(f"Removed {before - len(df)} duplicate rows")

# --- 2. Handle missing values ---
print("\nMissing values before cleaning:")
print(df.isna().sum()[df.isna().sum() > 0])

# City: fill missing with "Unknown"
df["City"] = df["City"].fillna("Unknown")

# Session_Duration: missing usually means a failed login -> fill with 0
df["Session_Duration"] = df["Session_Duration"].fillna(0.0)

# --- 3. Fix / enforce data types ---
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Failed_Attempts"] = df["Failed_Attempts"].astype(int)
df["Session_Duration"] = df["Session_Duration"].astype(float)
df["Geo_Distance"] = df["Geo_Distance"].astype(float)

# --- 4. Standardize text fields ---
text_cols = ["Country", "City", "Device_Type", "Browser", "Operating_System",
             "Login_Status", "VPN_Used", "New_Device", "Risk_Level",
             "Attack_Type", "Suspicious", "Username"]
for col in text_cols:
    df[col] = df[col].astype(str).str.strip()

# --- 5. Derived time fields (useful for EDA + Power BI) ---
df["Login_Hour"] = pd.to_datetime(df["Login_Time"], format="%H:%M:%S").dt.hour
df["Day_Of_Week"] = df["Date"].dt.day_name()
df["Month"] = df["Date"].dt.month_name()
df["Is_Odd_Hour"] = df["Login_Hour"].apply(lambda h: "Yes" if h in [0, 1, 2, 3, 4] else "No")

# --- 6. Sanity checks / clip outliers ---
df["Failed_Attempts"] = df["Failed_Attempts"].clip(lower=0, upper=20)
df["Geo_Distance"] = df["Geo_Distance"].clip(lower=0)

print(f"\nFinal cleaned shape: {df.shape[0]} rows, {df.shape[1]} columns")
print("\nMissing values after cleaning:", df.isna().sum().sum())

df.to_csv(CLEAN_PATH, index=False)
print(f"Saved cleaned dataset -> {CLEAN_PATH}")
