# Tableau Dashboard Build Guide

**Data source:** `data/final_predictions_for_bi.csv` (same file works for Power BI too — it's a plain CSV)

---

## 1. Connect the data

1. Open Tableau Desktop → **Connect → Text File** → select `final_predictions_for_bi.csv`.
2. On the data source screen, fix field types:
   - `Date` → Date
   - `Login_Hour`, `Failed_Attempts` → Number (whole)
   - `Session_Duration`, `Geo_Distance`, `Prediction_Confidence` → Number (decimal)
   - `Is_Test_Row` → Boolean
3. Go to a new sheet to start building.

---

## 2. Calculated fields to create

Right-click in the **Data pane → Create Calculated Field** for each of these (Tableau calculation syntax, not DAX):

```
// Risk color sort order, so Low/Medium/High display left-to-right correctly
Risk Level Sort
CASE [Risk_Level]
    WHEN "Low" THEN 1
    WHEN "Medium" THEN 2
    WHEN "High" THEN 3
END
```

```
// Is this an attack-type login (non-Normal)?
Is Attack
IIF([Attack_Type] != "Normal", 1, 0)
```

```
// Attack Success Rate (use as a table calc / aggregated measure)
Attack Success Rate
SUM(IIF([Attack_Type] != "Normal" AND [Login_Status] = "Success", 1, 0))
/
SUM(IIF([Attack_Type] != "Normal", 1, 0))
```

```
// Model Accuracy (only evaluate on held-out test rows)
Model Accuracy
SUM(IIF([Is_Test_Row] = TRUE AND [Prediction_Match] = "Match", 1, 0))
/
SUM(IIF([Is_Test_Row] = TRUE, 1, 0))
```

```
// High Risk Flag
Is High Risk
IIF([Risk_Level] = "High", 1, 0)
```

```
// Suspicious Users (distinct count) — used directly as {FIXED} or just
// drag User_ID to Detail and set the pill to Count Distinct, filtered
// where Suspicious = "Yes"
Suspicious User Flag
IIF([Suspicious] = "Yes", 1, 0)
```

Also create a **Risk Color** field for consistent conditional formatting across every sheet:
```
Risk Color
CASE [Risk_Level]
    WHEN "Low" THEN "#4CAF50"
    WHEN "Medium" THEN "#FFA726"
    WHEN "High" THEN "#E53935"
END
```
Then in each sheet's Marks card, drag `Risk_Level` to Color and manually set: Low = green (#4CAF50), Medium = amber (#FFA726), High = red (#E53935) — matches the charts already generated in `visuals/`.

---

## 3. KPI cards (build as text/number sheets, place in a top row container)

Create one worksheet per KPI (Tableau has no native "card" object like Power BI — each KPI is its own sheet with a single Big Number):

| Sheet name | Field on Text/Label |
|---|---|
| KPI - Total Logins | `COUNT([Login_ID])` |
| KPI - Successful Logins | `SUM(IIF([Login_Status]="Success",1,0))` |
| KPI - Failed Logins | `SUM(IIF([Login_Status]="Failed",1,0))` |
| KPI - High Risk Logins | `SUM([Is High Risk])` |
| KPI - Suspicious Users | `COUNTD(IIF([Suspicious]="Yes",[User_ID],NULL))` |
| KPI - Attack Success Rate | `[Attack Success Rate]`, format as % |

Format each as large centered text (Format → Font size 28-36), no axis/gridlines. Group all six into a horizontal container and pin it to the top of every dashboard.

---

## 4. Dashboard 1 — Risk Level

| Worksheet | Build |
|---|---|
| Risk Level Distribution | Bar or pie. Columns: `Risk_Level` (sorted by `Risk Level Sort`), Rows: `COUNT([Login_ID])`, Color: `Risk_Level` |
| Risk by Country | Bar chart. Rows: `Country`, Columns: `SUM([Is High Risk])`, sort descending, filter Top 10 |
| Risk by Device | Bar chart. Rows: `Device_Type`, Columns: `SUM([Is High Risk])` |
| User Risk Score (table) | Rows: `User_ID`, `Username`, Columns: `SUM([Is High Risk])`, sorted descending, Top N filter = 15 |

## 5. Dashboard 2 — Attack Trends

| Worksheet | Build |
|---|---|
| Daily Attack Trend | Line chart. Columns: `Date` (continuous, day), Rows: `SUM([Is Attack])`, filter `Attack_Type != Normal` |
| Monthly Attack Trend | Line chart. Columns: `Date` (continuous, month), Rows: `SUM([Is Attack])` |
| Attack Type Distribution | Pie chart. Color/Angle: `Attack_Type`, Angle: `COUNT([Login_ID])` |
| Country-wise Attack Heatmap | Filled Map. Location: `Country` (set geographic role), Color: `SUM([Is Attack])` |
| Login Activity Timeline | Line chart. Columns: `Date`, Rows: `COUNT([Login_ID])`, Color: `Login_Status` |

## 6. Dashboard 3 — Failed Login Patterns

| Worksheet | Build |
|---|---|
| Failed Logins by User | Bar. Rows: `Username`, Columns: `SUM([Failed_Attempts])`, Top N filter = 15, sort descending |
| Failed Attempts by Hour | Line/bar. Columns: `Login_Hour`, Rows: `SUM([Failed_Attempts])` |
| Failed Attempts by Country | Bar. Rows: `Country`, Columns: `SUM([Failed_Attempts])` |
| Failed Attempts by Device | Bar. Rows: `Device_Type`, Columns: `SUM([Failed_Attempts])` |
| Failed Attempts by Browser | Bar. Rows: `Browser`, Columns: `SUM([Failed_Attempts])` |

---

## 7. Filters / quick filters to add on every dashboard

Add these as sheets-affecting filters (right-click field → Show Filter), applied to all worksheets via **Apply to Worksheets → All Using This Data Source**:
- `Date` (range filter)
- `Country`
- `Risk_Level`
- `Attack_Type`

---

## 8. Assembling the dashboards

1. **Dashboard → New Dashboard**, set size to "Automatic" or a fixed 1280×800.
2. Drag the KPI container to the top.
3. Drag the relevant worksheets below it in a grid (2 columns × 2 rows works well for Dashboards 2 and 3).
4. Drag the 4 filter fields into a sidebar or top strip, apply to all sheets.
5. Repeat for a page each: **Risk Level**, **Attack Trends**, **Failed Login Patterns**.
6. Optional 4th page: place `visuals/07_confusion_matrix.png` and `visuals/08_feature_importance.png` as **Image Objects**, plus a `KPI - Model Accuracy` sheet — good for explaining the ML component.
7. Use **Dashboard → Actions** to add a filter action (click a country on the map → filters the other sheets) for interactivity.

---

## 9. Publishing (optional)

If you have Tableau Public or Tableau Server/Cloud access: **Server/Public → Publish Workbook**. Tableau Public is free and gives you a shareable link — useful for a portfolio project.
