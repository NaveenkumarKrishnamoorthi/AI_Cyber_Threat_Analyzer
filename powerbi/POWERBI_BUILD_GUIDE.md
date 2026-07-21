# Power BI Dashboard Build Guide

**Data source:** `data/final_predictions_for_powerbi.csv`

## 1. Load the data
1. Power BI Desktop → **Get Data → Text/CSV** → select `final_predictions_for_powerbi.csv`.
2. In Power Query Editor, set data types: `Date` → Date, `Login_Hour` / `Failed_Attempts` → Whole Number, `Session_Duration` / `Geo_Distance` / `Prediction_Confidence` → Decimal Number.
3. Click **Close & Apply**.

## 2. Create DAX measures
Add a new table (Modeling → New Table, or a measures-only table) and create these measures:

```DAX
Total Login Attempts = COUNTROWS(login_activity)

Successful Logins = CALCULATE([Total Login Attempts], login_activity[Login_Status] = "Success")

Failed Logins = CALCULATE([Total Login Attempts], login_activity[Login_Status] = "Failed")

High Risk Logins = CALCULATE([Total Login Attempts], login_activity[Risk_Level] = "High")

Suspicious Users = CALCULATE(DISTINCTCOUNT(login_activity[User_ID]), login_activity[Suspicious] = "Yes")

Attack Success Rate =
DIVIDE(
    CALCULATE([Total Login Attempts], login_activity[Attack_Type] <> "Normal", login_activity[Login_Status] = "Success"),
    CALCULATE([Total Login Attempts], login_activity[Attack_Type] <> "Normal")
)

Model Accuracy =
DIVIDE(
    CALCULATE([Total Login Attempts], login_activity[Prediction_Match] = "Match", login_activity[Is_Test_Row] = TRUE),
    CALCULATE([Total Login Attempts], login_activity[Is_Test_Row] = TRUE)
)
```

## 3. Dashboard 1 — Risk Level
| Visual | Fields |
|---|---|
| Donut/Pie: Risk Level Distribution | Legend: `Risk_Level`, Values: `Total Login Attempts` |
| Bar: Risk by Country | Axis: `Country`, Values: `High Risk Logins`, filter Risk_Level = High |
| Bar: Risk by Device | Axis: `Device_Type`, Values: `High Risk Logins` |
| Table: User Risk Score | `User_ID`, `Username`, count of High-risk rows, sorted descending |

Suggested conditional formatting: Low = green, Medium = amber, High = red (matches the chart colors already generated in `visuals/`).

## 4. Dashboard 2 — Attack Trends
| Visual | Fields |
|---|---|
| Line: Daily Attack Trend | Axis: `Date`, Values: count of rows where `Attack_Type <> Normal` |
| Line: Monthly Attack Trend | Axis: `Month`, same filter |
| Pie: Attack Type Distribution | Legend: `Attack_Type`, Values: `Total Login Attempts` |
| Filled Map / Heatmap: Country-wise Attacks | Location: `Country`, Values: attack count |
| Timeline: Login Activity | Axis: `Date`, Values: `Total Login Attempts`, split by `Login_Status` |

## 5. Dashboard 3 — Failed Login Patterns
| Visual | Fields |
|---|---|
| Bar: Failed Logins by User | Axis: `Username`, Values: `Failed_Attempts` (Top N filter = 15) |
| Line: Failed Attempts by Hour | Axis: `Login_Hour`, Values: `Failed_Attempts` |
| Bar: Failed Attempts by Country | Axis: `Country`, Values: `Failed_Attempts` |
| Bar: Failed Attempts by Device | Axis: `Device_Type`, Values: `Failed_Attempts` |
| Bar: Failed Attempts by Browser | Axis: `Browser`, Values: `Failed_Attempts` |

## 6. Slicers to add on every page
- `Date` (range slicer)
- `Country`
- `Risk_Level`
- `Attack_Type`

## 7. KPI card row (top of every page)
Total Login Attempts | Successful Logins | Failed Logins | High Risk Logins | Suspicious Users | Attack Success Rate

## 8. Optional: model transparency page
Add a 4th page showing `visuals/07_confusion_matrix.png` and `visuals/08_feature_importance.png` as images, plus the `Model Accuracy` card — useful for explaining the ML component in interviews.
