# RailRiskAI — Power BI Dashboard Setup & Architecture Guide

This setup guide provides step-by-step instructions to recreate the **RailRiskAI Indian Railway Delay & Disruption Risk Intelligence Dashboard** inside Microsoft Power BI Desktop using the processed dataset (`train_delays.csv`) or Excel workbook (`rail_risk_workbook.xlsx`).

---

## 1. Data Connection & Transformation

1. Open **Power BI Desktop**.
2. Click **Get Data** ➔ **Text/CSV** (or Excel Workbook) and select `data/processed/train_delays.csv` or `excel/rail_risk_workbook.xlsx`.
3. Click **Transform Data** to open **Power Query Editor**.
4. Verify column data types:
   - `journey_date`: Date
   - `delay_minutes`, `month`, `day_of_week`, `junction_count`: Whole Number
   - `historical_ontime_pct`, `nlp_disruption_sentiment`: Decimal Number
   - `risk_label`, `is_fog_season`, `is_monsoon_season`, `is_festival_window`, `track_type_single`: Whole Number
5. Add a Custom Column for **Risk Category Name**:
   ```dax
   Risk_Category_Name = 
   SWITCH(
       train_delays[risk_label],
       0, "On Time (0-15m)",
       1, "Minor Delay (16-60m)",
       2, "Major Delay (61-180m)",
       3, "Likely Cancelled (>180m)",
       "Unknown"
   )
   ```
6. Click **Close & Apply**.

---

## 2. DAX Measures Library

Create a new table named `_Measures` and add the following DAX calculations:

### 1. Average Delay Minutes
```dax
Avg_Delay_Minutes = 
AVERAGE(train_delays[delay_minutes])
```

### 2. On-Time Percentage
```dax
OnTime_Percentage = 
DIVIDE(
    CALCULATE(COUNTROWS(train_delays), train_delays[risk_label] = 0),
    COUNTROWS(train_delays),
    0
) * 100
```

### 3. Major Disruption & Cancellation Rate
```dax
Major_Disruption_Rate = 
DIVIDE(
    CALCULATE(COUNTROWS(train_delays), train_delays[risk_label] IN {2, 3}),
    COUNTROWS(train_delays),
    0
) * 100
```

### 4. Seasonal Disruption Ratio
```dax
Seasonal_Disruption_Ratio = 
DIVIDE(
    CALCULATE(
        COUNTROWS(train_delays),
        train_delays[is_fog_season] = 1 || 
        train_delays[is_monsoon_season] = 1 || 
        train_delays[is_festival_window] = 1
    ),
    COUNTROWS(train_delays),
    0
) * 100
```

### 5. High-Risk Route Count
```dax
High_Risk_Route_Count = 
CALCULATE(
    DISTINCTCOUNT(train_delays[train_number]),
    train_delays[risk_label] IN {2, 3}
)
```

---

## 3. Page Layout & Visual Specifications (3-Page Report)

### Page 1: Route Corridor Reliability & National Snapshot
- **Theme Palette**: Dark Navy background (`#0A0E27`), Surface (`#1A1F3A`), Accent Gold (`#F5A623`).
- **Header Card Row (Top)**:
  - Total Journeys Evaluated (`COUNTROWS(train_delays)`)
  - National On-Time Rate (`[OnTime_Percentage]` formatted with gauge indicator)
  - Average Delay Mins (`[Avg_Delay_Minutes]`)
  - Seasonal Disruption Ratio (`[Seasonal_Disruption_Ratio]`)
- **Main Map / Corridor Visual (Left 60%)**:
  - Clustered Bar / Matrix Visual grouping 11 routes by Category (`Fog-Prone`, `Monsoon-Prone`, `Festival-Surge`, `High-Congestion`).
  - Bar values: `OnTime_Percentage` colored by conditional formatting (Green `#10B981`, Amber `#F59E0B`, Red `#EF4444`).
- **Route Summary Matrix (Right 40%)**:
  - Columns: Train Number, Train Name, Track Type, Junctions, Hist On-Time %, Avg Delay.

---

### Page 2: Seasonal Disruption & Environmental Patterns
- **Top Slicer Bar**: Month, Day of Week, Track Type (Single vs Double).
- **Chart 1 (Top Left - Clustered Column Chart)**:
  - X-Axis: Month (Jan–Dec)
  - Y-Axis: `Avg_Delay_Minutes`
  - Legend: Seasonal Flag (`Fog`, `Monsoon`, `Festival`)
  - *Highlights the severe spike in Dec-Jan (Fog) and Oct-Nov (Chhath Puja Surge).*
- **Chart 2 (Top Right - Scatter Plot)**:
  - X-Axis: `nlp_disruption_sentiment` (Disruption Chatter Score)
  - Y-Axis: `delay_minutes`
  - *Demonstrates strong linear correlation between social/news disruption chatter and actual train delay minutes.*
- **Chart 3 (Bottom - Stacked Area Chart)**:
  - Time-series monthly volume of On Time vs Minor vs Major vs Cancelled journeys.

---

### Page 3: Model Performance Comparison & Confusion Matrix
- **Top Summary Cards**:
  - Best Performing Model (`Neural Network` / `Random Forest`)
  - Macro F1-Score (`42.9%` with Cost Optimization)
  - Stranded Passenger Penalty Score (`0.815`)
- **Visual 1 (Model Comparison Bar Chart)**:
  - Grouped Bar Chart comparing Accuracy, Precision, Recall, and F1-Score across all 4 trained models (`Logistic Regression`, `Random Forest`, `XGBoost`, `PyTorch Neural Network`).
- **Visual 2 (Confusion Matrix Heatmap Visual)**:
  - Matrix Visual mapping Predicted Class vs Actual Class for the Neural Network & XGBoost.
  - Apply Background Color Conditional Formatting using a 3-color gradient (`#1A1F3A` to `#F5A623` to `#EF4444`).
- **Visual 3 (SHAP Global Importance Tornado Chart)**:
  - Horizontal Bar Chart showing relative impact of `junction_count`, `is_fog_season`, `historical_ontime_pct`, and `track_type_single`.

---

## 4. Color Formatting Guidelines

To match the **RailRiskAI** visual design system, apply these hex codes in Power BI:
- **Background**: `#0A0E27`
- **Visual Card Background**: `#1A1F3A`
- **Primary Accent**: `#F5A623`
- **On Time**: `#10B981` (Signal Green)
- **Minor Delay**: `#F59E0B` (Amber)
- **Major Delay**: `#F97316` (Warm Orange)
- **Likely Cancelled**: `#EF4444` (Crimson Red)
