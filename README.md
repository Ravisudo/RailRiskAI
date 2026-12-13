# RailRiskAI — Indian Railway Delay & Disruption Risk Classifier

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App%20%26%20API-000000?style=for-the-badge&logo=flask&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-MLP%20%7C%20XGBoost%20%7C%20RF-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![SHAP](https://img.shields.io/badge/Explainability-SHAP-F59E0B?style=for-the-badge)

**Multi-class machine learning risk classifier and interactive Flask dashboard estimating Indian railway delay & cancellation severity across 11 disruption-prone trunk corridors.**

</div>

---

## 🎯 Overview

**RailRiskAI** evaluates route geometry, historical punctuality, fog/monsoon seasonality, and junction density to classify disruption risk into four actionable tiers:

- **On Time** (`0–15 mins`)
- **Minor Delay** (`16–60 mins`)
- **Major Delay** (`61–180 mins`)
- **Likely Cancelled** (`>180 mins / Cancellation risk`)

The system benchmarks **4 trained classifiers** with a cost matrix heavily penalizing false negatives on cancellations (`cost=10.0` for predicting On Time when Cancelled), exposes global & per-route **SHAP feature importances**, exports an OpenPyXL analysis workbook (`excel/rail_risk_workbook.xlsx`), and documents a Power BI model (`powerbi/powerbi_setup_guide.md`).

---

## 📊 Verified Model Benchmarks (`models/metrics.json`)

| Model | Accuracy | Precision (Macro) | Recall (Macro) | F1 (Macro) | Cost Score (lower is better) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **PyTorch Neural Network** *(Selected)* | `52.57%` | `0.3976` | **`0.4842`** | `0.4021` | `0.8750` |
| **Random Forest** | **`58.71%`** | `0.3955` | `0.4116` | `0.4016` | **`0.8421`** |
| **XGBoost** | `53.29%` | `0.3767` | `0.4311` | `0.3858` | `0.9293` |
| **Logistic Regression (Baseline)** | `52.71%` | `0.3961` | `0.4597` | `0.3977` | `1.0121` |

### Top Global SHAP Feature Drivers (`models/metrics.json`)
1. **`junction_count`** — `36.51%`
2. **`is_fog_season`** — `24.66%`
3. **`historical_ontime_pct`** — `23.65%`
4. **`track_type_single`** — `15.18%`

---

## 🔌 Web Views & API Routes (`app.py`)

- **UI Pages:** `/` (Overview), `/dashboard` (Live Risk Predictor), `/routes` (11-Route Directory), `/analytics` (Benchmarks & Distributions), `/methodology` (Cost Matrix & SHAP)
- **REST Endpoints:** `POST /api/predict`, `GET /api/route-status`, `GET /api/historical/<route_id>`, `GET /api/analytics`, `GET /download/<file_type>`

---

## 📁 Project Structure

```text
RailRiskAI/
├── app.py                     # Flask application & JSON API server
├── config.py                  # Routes (11 corridors), risk bands & cost matrix
├── data_synthesis.py          # Multi-corridor delay dataset generator
├── train_models.py            # LogReg, RandomForest, XGBoost & PyTorch MLP + SHAP trainer
├── generate_excel.py          # OpenPyXL multi-sheet workbook exporter
├── data/processed/            # Generated training dataset (train_delays.csv)
├── models/                    # Saved .pkl / .pt artifacts & metrics.json
├── excel/                     # rail_risk_workbook.xlsx deliverable
├── powerbi/                   # Power BI setup & DAX guide
├── templates/ & static/       # 5-page dark responsive frontend
└── requirements.txt
```

---

## 🚀 Quick Start

```bash
git clone https://github.com/Ravisudo/RailRiskAI.git
cd RailRiskAI
pip install -r requirements.txt

# (Optional) Regenerate dataset, retrain models & export Excel workbook
python data_synthesis.py
python train_models.py
python generate_excel.py

# Launch Flask app
python app.py
```

---

## 👤 Author & Connect

**Ravi Kumar** — AI / ML Engineer & Data Analyst  
- **GitHub:** [@Ravisudo](https://github.com/Ravisudo)
- **LinkedIn:** [linkedin.com/in/ravi-kumar-1217b8321](https://www.linkedin.com/in/ravi-kumar-1217b8321/)
- **Email:** raviyadav96440@gmail.com
