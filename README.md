# 🛡 AI Cyber Threat Analytics
### Suspicious Login Detection & Security Risk Dashboard

An end-to-end cybersecurity analytics project that uses **Python, Machine Learning, SQL, and Power BI** to detect suspicious login activity and classify login risk levels (Low / Medium / High).

---

## Project Overview

Organizations receive thousands of login attempts every day, some of which are brute-force attacks, credential stuffing, password guessing, or unauthorized access attempts from unusual locations or devices. Manually monitoring this volume of activity isn't feasible.

This project builds an automated pipeline that:
1. Generates/ingests login activity data
2. Cleans and preprocesses it
3. Engineers behavioral features (odd-hour logins, geo-distance jumps, new devices, VPN usage, etc.)
4. Trains a **Random Forest classifier** to predict login risk level
5. Exports a scored dataset ready to plug into **Power BI**
6. Provides SQL queries for ad hoc security analysis

> **Note on data:** No real user or login data is used anywhere in this project. `01_generate_dataset.py` produces a statistically realistic *synthetic* dataset (6,000 login events / 250 users) with injected attack patterns, so the full pipeline — including the ML model — has genuine signal to learn from. Swap in a real login export with the same column schema and the rest of the pipeline works unchanged.

---

## Folder Structure

```
cyber_threat_analytics/
├── data/
│   ├── raw_login_data.csv                  # synthetic raw dataset
│   ├── cleaned_login_data.csv              # after cleaning
│   ├── featured_login_data.csv             # after feature engineering
│   └── final_predictions_for_powerbi.csv   # <- load this into Power BI
├── scripts/
│   ├── 01_generate_dataset.py
│   ├── 02_data_cleaning.py
│   ├── 03_eda.py
│   ├── 04_feature_engineering.py
│   └── 05_train_model.py
├── models/
│   ├── risk_model.pkl                      # trained RandomForestClassifier
│   └── label_encoder.pkl
├── visuals/                                 # EDA + model evaluation charts (PNG)
├── sql/
│   └── analysis_queries.sql
├── powerbi/
│   └── POWERBI_BUILD_GUIDE.md              # step-by-step Power BI dashboard build instructions
├── tableau/
│   └── TABLEAU_BUILD_GUIDE.md              # step-by-step Tableau dashboard build instructions
├── requirements.txt
└── README.md
```

---

## How to Run

```bash
pip install -r requirements.txt

cd scripts
python 01_generate_dataset.py       # -> data/raw_login_data.csv
python 02_data_cleaning.py          # -> data/cleaned_login_data.csv
python 03_eda.py                    # -> visuals/*.png + KPI summary
python 04_feature_engineering.py    # -> data/featured_login_data.csv
python 05_train_model.py            # -> model + data/final_predictions_for_powerbi.csv
```

Then build the dashboard in whichever BI tool you use, both read from the same file — `data/final_predictions_for_bi.csv`:
- **Power BI:** follow `powerbi/POWERBI_BUILD_GUIDE.md` (includes DAX measures)
- **Tableau:** follow `tableau/TABLEAU_BUILD_GUIDE.md` (includes calculated fields)

---

## Dataset Columns

| Column | Description |
|---|---|
| Login_ID | Unique login identifier |
| User_ID | User identification |
| Username | User name |
| Login_Time / Date | Login timestamp |
| IP_Address | User IP address |
| Country / City | Login location |
| Device_Type | Mobile / Desktop / Laptop |
| Browser | Chrome, Edge, Firefox, Safari |
| Operating_System | Windows, Linux, macOS, Android, iOS |
| Login_Status | Success / Failed |
| Failed_Attempts | Number of failed attempts |
| Session_Duration | Minutes |
| VPN_Used | Yes / No |
| New_Device | Yes / No |
| Geo_Distance | Distance (km) from user's typical location |
| Risk_Level | Low / Medium / High (ground truth, rule-based) |
| Attack_Type | Brute Force, Credential Stuffing, Password Guessing, Normal |
| Suspicious | Yes / No |
| Predicted_Risk_Level | ML model's prediction |
| Prediction_Confidence | Model's confidence in its prediction |

---

## Machine Learning

- **Model:** Random Forest Classifier (`n_estimators=300`, `class_weight="balanced"`)
- **Target:** `Risk_Level` (Low / Medium / High)
- **Features:** failed attempts, session duration, geo-distance, login hour, login status, VPN use, new device flag, odd-hour flag, country/device/browser/OS frequency encodings, "away from home country" flag
- **Results on held-out test set (20%):**
  - Accuracy: **91.1%**
  - Macro F1-score: **0.875**
  - High-risk recall: 91% — the model catches the large majority of true high-risk logins, which is the most important class to detect in a security context.

See `visuals/07_confusion_matrix.png` and `visuals/08_feature_importance.png` for details. `Failed_Attempts`, `Geo_Distance`, and `New_Device_Bin` are the strongest predictors, which lines up with real-world attack signatures (repeated failed logins from unfamiliar devices/locations).

---

## BI Dashboards (Power BI or Tableau)

Same 3 dashboards, built from the same CSV, in either tool:

1. **Risk Level** — risk distribution, risk by country/device, per-user risk score
2. **Attack Trends** — daily/monthly attack trend, attack type breakdown, country heatmap
3. **Failed Login Patterns** — failed attempts by user, hour, country, device, browser

Full build instructions:
- Power BI (DAX measures): `powerbi/POWERBI_BUILD_GUIDE.md`
- Tableau (calculated fields): `tableau/TABLEAU_BUILD_GUIDE.md`

---

## Skills Demonstrated

Data Cleaning · SQL Queries · Exploratory Data Analysis · Feature Engineering · Machine Learning Classification · Cybersecurity Analytics · Power BI Dashboard Development · Data Visualization · Business Intelligence Reporting

---

## 1-Minute Interview Explanation

> "AI Cyber Threat Analytics is a cybersecurity analytics project that detects suspicious login behavior using machine learning. I built a pipeline that ingests login data — login time, IP address, device, failed attempts, and geolocation — cleans it, and engineers behavioral features like odd-hour logins and geo-distance jumps. A Random Forest model predicts login risk level with 91% accuracy, and I exported the scored data into Power BI to build Risk Level, Attack Trends, and Failed Login Pattern dashboards so a security team can monitor threats and identify high-risk users in real time."
