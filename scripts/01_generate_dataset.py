import numpy as np
import pandas as pd
from datetime import datetime, timedelta

RNG = np.random.default_rng(42)
N_USERS = 250
N_RECORDS = 6000

FIRST_NAMES = ["james","mary","john","patricia","robert","jennifer","michael","linda",
               "william","elizabeth","david","barbara","richard","susan","joseph","jessica",
               "thomas","sarah","charles","karen","daniel","nancy","matthew","lisa","anthony"]
LAST_INITIALS = list("abcdefghijklmnopqrstuvwxyz")

COUNTRIES_CITIES = {
    "United States": ["New York", "Chicago", "Dallas", "Seattle"],
    "United Kingdom": ["London", "Manchester"],
    "India": ["Mumbai", "Bengaluru", "Delhi"],
    "Germany": ["Berlin", "Munich"],
    "Canada": ["Toronto", "Vancouver"],
    "Nigeria": ["Lagos"],
    "Russia": ["Moscow"],
    "China": ["Beijing", "Shanghai"],
    "Brazil": ["Sao Paulo"],
    "Australia": ["Sydney"],
}
HIGH_RISK_COUNTRIES = {"Nigeria", "Russia", "China"}
ALL_COUNTRIES = list(COUNTRIES_CITIES.keys())

DEVICE_TYPES = ["Desktop", "Laptop", "Mobile"]
BROWSERS = ["Chrome", "Edge", "Firefox", "Safari"]
OS_LIST = ["Windows", "macOS", "Linux", "Android", "iOS"]

# ---- Build user "home" profiles (normal behavior baseline) ----
users = []
for uid in range(1, N_USERS + 1):
    fname = RNG.choice(FIRST_NAMES)
    uname = f"{fname}.{RNG.choice(LAST_INITIALS)}{uid}"
    home_country = RNG.choice(ALL_COUNTRIES, p=[0.35,0.15,0.15,0.08,0.08,0.04,0.04,0.05,0.03,0.03])
    home_city = RNG.choice(COUNTRIES_CITIES[home_country])
    users.append({
        "User_ID": f"U{uid:04d}",
        "Username": uname,
        "Home_Country": home_country,
        "Home_City": home_city,
        "Home_Device": RNG.choice(DEVICE_TYPES, p=[0.35, 0.30, 0.35]),
        "Home_Browser": RNG.choice(BROWSERS),
        "Home_OS": RNG.choice(OS_LIST),
    })
users_df = pd.DataFrame(users)

start_date = datetime(2025, 1, 1)
records = []

for i in range(1, N_RECORDS + 1):
    user = users[RNG.integers(0, N_USERS)]

    # 12% of records are deliberately "attack" style events
    is_attack_event = RNG.random() < 0.12

    login_dt = start_date + timedelta(
        days=int(RNG.integers(0, 180)),
        hours=int(RNG.integers(0, 24)),
        minutes=int(RNG.integers(0, 60)),
    )

    if is_attack_event:
        attack_type = RNG.choice(["Brute Force", "Credential Stuffing", "Password Guessing"],
                                  p=[0.45, 0.35, 0.20])
        # attacks skew toward odd hours (midnight - 5am)
        login_dt = login_dt.replace(hour=int(RNG.integers(0, 5)))
        country = RNG.choice(ALL_COUNTRIES)  # often not the home country
        city = RNG.choice(COUNTRIES_CITIES[country])
        device = RNG.choice(DEVICE_TYPES)
        browser = RNG.choice(BROWSERS)
        os_ = RNG.choice(OS_LIST)
        failed_attempts = int(RNG.integers(4, 15))
        login_status = "Failed" if RNG.random() < 0.7 else "Success"
        vpn_used = RNG.choice(["Yes", "No"], p=[0.6, 0.4])
        new_device = "Yes"
        geo_distance = float(RNG.uniform(2000, 15000))
        session_duration = round(float(RNG.uniform(0.2, 4)), 1) if login_status == "Success" else 0.0
    else:
        attack_type = "Normal"
        country = user["Home_Country"] if RNG.random() < 0.92 else RNG.choice(ALL_COUNTRIES)
        city = COUNTRIES_CITIES[country][0] if country != user["Home_Country"] else user["Home_City"]
        device = user["Home_Device"] if RNG.random() < 0.85 else RNG.choice(DEVICE_TYPES)
        browser = user["Home_Browser"] if RNG.random() < 0.85 else RNG.choice(BROWSERS)
        os_ = user["Home_OS"] if RNG.random() < 0.9 else RNG.choice(OS_LIST)
        failed_attempts = int(RNG.choice([0, 0, 0, 1, 1, 2], p=[0.55,0.2,0.1,0.08,0.05,0.02]))
        login_status = "Success" if RNG.random() < 0.95 else "Failed"
        vpn_used = RNG.choice(["Yes", "No"], p=[0.1, 0.9])
        new_device = "Yes" if RNG.random() < 0.05 else "No"
        geo_distance = float(RNG.uniform(0, 50)) if country == user["Home_Country"] else float(RNG.uniform(500, 9000))
        session_duration = round(float(RNG.uniform(2, 90)), 1) if login_status == "Success" else 0.0

    ip_octets = RNG.integers(1, 255, size=4)
    ip_address = ".".join(map(str, ip_octets))

    # ---- Rule-based ground-truth risk scoring (with a little noise) ----
    score = 0
    score += min(failed_attempts, 10) * 6
    score += 25 if new_device == "Yes" else 0
    score += 15 if vpn_used == "Yes" else 0
    score += 20 if geo_distance > 1000 else (5 if geo_distance > 100 else 0)
    score += 15 if country in HIGH_RISK_COUNTRIES else 0
    score += 10 if login_dt.hour in (0, 1, 2, 3, 4) else 0
    score += 20 if login_status == "Failed" else 0
    score += int(RNG.integers(-8, 9))  # noise
    score = max(score, 0)

    if score >= 55:
        risk_level = "High"
    elif score >= 25:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    suspicious = "Yes" if (risk_level == "High" or (risk_level == "Medium" and RNG.random() < 0.3)) else "No"

    records.append({
        "Login_ID": f"L{i:06d}",
        "User_ID": user["User_ID"],
        "Username": user["Username"],
        "Login_Time": login_dt.strftime("%H:%M:%S"),
        "Date": login_dt.strftime("%Y-%m-%d"),
        "IP_Address": ip_address,
        "Country": country,
        "City": city,
        "Device_Type": device,
        "Browser": browser,
        "Operating_System": os_,
        "Login_Status": login_status,
        "Failed_Attempts": failed_attempts,
        "Session_Duration": session_duration,
        "VPN_Used": vpn_used,
        "New_Device": new_device,
        "Geo_Distance": round(geo_distance, 1),
        "Risk_Level": risk_level,
        "Attack_Type": attack_type,
        "Suspicious": suspicious,
    })

df = pd.DataFrame(records)

# Sprinkle a small amount of realistic messiness (missing values, dup rows)
# so the cleaning script in step 02 has real work to do.
missing_idx = RNG.choice(df.index, size=int(0.015 * len(df)), replace=False)
df.loc[missing_idx, "City"] = np.nan
missing_idx2 = RNG.choice(df.index, size=int(0.01 * len(df)), replace=False)
df.loc[missing_idx2, "Session_Duration"] = np.nan
dup_rows = df.sample(n=15, random_state=1)
df = pd.concat([df, dup_rows], ignore_index=True)

out_path = "/home/claude/cyber_threat_analytics/data/raw_login_data.csv"
df.to_csv(out_path, index=False)
print(f"Generated {len(df)} rows -> {out_path}")
print(df["Risk_Level"].value_counts())
print(df["Attack_Type"].value_counts())
