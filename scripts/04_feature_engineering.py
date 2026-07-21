import pandas as pd

DATA_PATH = r"E:\cyber_threat_analytics\data\cleaned_login_data.csv"
OUT_PATH = r"E:\cyber_threat_analytics\data\featured_login_data.csv"

df = pd.read_csv(DATA_PATH)

# Binary encodings
df["Login_Status_Bin"] = (df["Login_Status"] == "Success").astype(int)
df["VPN_Used_Bin"] = (df["VPN_Used"] == "Yes").astype(int)
df["New_Device_Bin"] = (df["New_Device"] == "Yes").astype(int)
df["Is_Odd_Hour_Bin"] = (df["Is_Odd_Hour"] == "Yes").astype(int)

# Frequency encoding for high-cardinality categoricals
for col in ["Country", "Device_Type", "Browser", "Operating_System"]:
    freq = df[col].value_counts(normalize=True)
    df[f"{col}_Freq"] = df[col].map(freq)

# Per-user rolling behavior features (helps flag deviation from a user's norm)
user_home_country = df.groupby("User_ID")["Country"].agg(lambda s: s.value_counts().idxmax())
df["Away_From_Home_Country"] = df.apply(
    lambda r: 0 if r["Country"] == user_home_country.get(r["User_ID"], r["Country"]) else 1, axis=1
)

df.to_csv(OUT_PATH, index=False)
print(f"Feature-engineered dataset saved -> {OUT_PATH}")
print(f"Shape: {df.shape}")
print("\nNew feature columns:")
new_cols = ["Login_Status_Bin", "VPN_Used_Bin", "New_Device_Bin", "Is_Odd_Hour_Bin",
            "Country_Freq", "Device_Type_Freq", "Browser_Freq", "Operating_System_Freq",
            "Away_From_Home_Country"]
print(df[new_cols].head())
