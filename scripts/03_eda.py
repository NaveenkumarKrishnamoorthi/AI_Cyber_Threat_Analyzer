

import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = r"E:\cyber_threat_analytics\data\cleaned_login_data.csv"
VIZ_DIR = r"E:\cyber_threat_analytics\visuals"

df = pd.read_csv(DATA_PATH)
plt.style.use("seaborn-v0_8-whitegrid") if "seaborn-v0_8-whitegrid" in plt.style.available else None

RISK_COLORS = {"Low": "#4CAF50", "Medium": "#FFA726", "High": "#E53935"}

# --- 1. KPI summary printed to console ---
total_logins = len(df)
successful = (df["Login_Status"] == "Success").sum()
failed = (df["Login_Status"] == "Failed").sum()
high_risk = (df["Risk_Level"] == "High").sum()
suspicious_users = df.loc[df["Suspicious"] == "Yes", "User_ID"].nunique()
attack_success_rate = round(
    (df[(df["Attack_Type"] != "Normal") & (df["Login_Status"] == "Success")].shape[0]
     / max(df[df["Attack_Type"] != "Normal"].shape[0], 1)) * 100, 1
)

print("===== KPI SUMMARY =====")
print(f"Total Login Attempts : {total_logins}")
print(f"Successful Logins    : {successful}")
print(f"Failed Logins        : {failed}")
print(f"High-Risk Logins     : {high_risk}")
print(f"Suspicious Users     : {suspicious_users}")
print(f"Attack Success Rate  : {attack_success_rate}%")

# --- 2. Risk Level Distribution ---
fig, ax = plt.subplots(figsize=(6, 4))
counts = df["Risk_Level"].value_counts().reindex(["Low", "Medium", "High"])
ax.bar(counts.index, counts.values, color=[RISK_COLORS[r] for r in counts.index])
ax.set_title("Risk Level Distribution")
ax.set_ylabel("Number of Logins")
for i, v in enumerate(counts.values):
    ax.text(i, v + 20, str(v), ha="center")
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/01_risk_level_distribution.png", dpi=140)
plt.close()

# --- 3. Attack Type Distribution ---
fig, ax = plt.subplots(figsize=(6, 4))
atk_counts = df["Attack_Type"].value_counts()
ax.pie(atk_counts.values, labels=atk_counts.index, autopct="%1.1f%%", startangle=90,
       colors=["#90A4AE", "#E53935", "#FB8C00", "#8E24AA"])
ax.set_title("Attack Type Distribution")
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/02_attack_type_distribution.png", dpi=140)
plt.close()

# --- 4. Country-wise Risk (top 10 by high-risk count) ---
country_risk = df[df["Risk_Level"] == "High"]["Country"].value_counts().head(10)
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(country_risk.index[::-1], country_risk.values[::-1], color="#E53935")
ax.set_title("Top Countries by High-Risk Logins")
ax.set_xlabel("High-Risk Login Count")
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/03_high_risk_by_country.png", dpi=140)
plt.close()

# --- 5. Login Hour Distribution (attack vs normal) ---
fig, ax = plt.subplots(figsize=(8, 4))
normal_hours = df[df["Attack_Type"] == "Normal"]["Login_Hour"].value_counts().sort_index()
attack_hours = df[df["Attack_Type"] != "Normal"]["Login_Hour"].value_counts().sort_index()
ax.plot(normal_hours.index, normal_hours.values, label="Normal Logins", color="#4CAF50", marker="o")
ax.plot(attack_hours.index, attack_hours.values, label="Attack Logins", color="#E53935", marker="o")
ax.set_title("Login Activity by Hour of Day")
ax.set_xlabel("Hour (24h)")
ax.set_ylabel("Number of Logins")
ax.legend()
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/04_login_hour_distribution.png", dpi=140)
plt.close()

# --- 6. Daily Attack Trend ---
daily = df[df["Attack_Type"] != "Normal"].groupby("Date").size()
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(pd.to_datetime(daily.index), daily.values, color="#E53935")
ax.set_title("Daily Attack Trend")
ax.set_ylabel("Attack Login Count")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/05_daily_attack_trend.png", dpi=140)
plt.close()

# --- 7. Failed Attempts by Device Type ---
fig, ax = plt.subplots(figsize=(6, 4))
dev = df.groupby("Device_Type")["Failed_Attempts"].sum().sort_values(ascending=False)
ax.bar(dev.index, dev.values, color="#5C6BC0")
ax.set_title("Total Failed Attempts by Device Type")
ax.set_ylabel("Failed Attempts")
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/06_failed_attempts_by_device.png", dpi=140)
plt.close()

print(f"\nSaved 6 EDA charts to {VIZ_DIR}")
