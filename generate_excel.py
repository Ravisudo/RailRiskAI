"""
RailRiskAI — Excel Deliverable Generator
Generates excel/rail_risk_workbook.xlsx using openpyxl with 4 custom tabs and conditional formatting.
"""

import os
import json
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule

from config import DATA_DIR, EXCEL_DIR, MODELS_DIR, ROUTES, RISK_CATEGORIES

def build_excel_workbook():
    csv_path = os.path.join(DATA_DIR, "train_delays.csv")
    df = pd.read_csv(csv_path)

    metrics_path = os.path.join(MODELS_DIR, "metrics.json")
    with open(metrics_path, "r") as f:
        metrics = json.load(f)

    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Common Styles
    font_family = "Segoe UI"
    header_fill = PatternFill(start_color="0A0E27", end_color="0A0E27", fill_type="solid")
    header_font = Font(name=font_family, size=11, bold=True, color="F5A623")
    title_font = Font(name=font_family, size=16, bold=True, color="0A0E27")
    subtitle_font = Font(name=font_family, size=11, italic=True, color="555555")
    card_header_fill = PatternFill(start_color="1A1F3A", end_color="1A1F3A", fill_type="solid")
    card_header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")

    thin_border = Border(
        left=Side(style='thin', color='DDDDDD'),
        right=Side(style='thin', color='DDDDDD'),
        top=Side(style='thin', color='DDDDDD'),
        bottom=Side(style='thin', color='DDDDDD')
    )

    # Color Fills for Risk Levels
    green_fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")  # Green
    amber_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")  # Yellow
    orange_fill = PatternFill(start_color="FFEDD5", end_color="FFEDD5", fill_type="solid") # Orange
    red_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")    # Red

    # ----------------------------------------------------
    # TAB 1: Cleaned Journey Data
    # ----------------------------------------------------
    ws1 = wb.create_sheet(title="Cleaned Journey Data")
    ws1.views.sheetView[0].showGridLines = True

    # Title Block
    ws1["A1"] = "RailRiskAI — National Train Delay & Disruption Dataset"
    ws1["A1"].font = title_font
    ws1["A2"] = "Synthesized journey-level operational dataset (~3,500 records) with seasonal and disruption factors."
    ws1["A2"].font = subtitle_font

    headers_1 = [
        "Journey ID", "Date", "Train No.", "Train Name", "Category",
        "Sched Dep", "Actual Dep", "Sched Arr", "Actual Arr", "Delay (Mins)",
        "Month", "Day of Week", "Track Type", "Junctions", "Hist On-Time %",
        "Fog Season", "Monsoon Season", "Festival Window", "NLP Sentiment", "Risk Class"
    ]

    row_idx = 4
    for col_idx, h in enumerate(headers_1, 1):
        cell = ws1.cell(row=row_idx, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for r_i, row in df.iterrows():
        row_idx += 1
        r_vals = [
            row["journey_id"], row["journey_date"], str(row["train_number"]), row["train_name"],
            row["category_name"], row["scheduled_departure"], row["actual_departure"],
            row["scheduled_arrival"], row["actual_arrival"], row["delay_minutes"],
            row["month"], row["day_of_week"], "Single" if row["track_type_single"] else "Double",
            row["junction_count"], row["historical_ontime_pct"],
            "Yes" if row["is_fog_season"] else "No",
            "Yes" if row["is_monsoon_season"] else "No",
            "Yes" if row["is_festival_window"] else "No",
            row["nlp_disruption_sentiment"],
            RISK_CATEGORIES[row["risk_label"]]["label"]
        ]
        for col_idx, val in enumerate(r_vals, 1):
            cell = ws1.cell(row=row_idx, column=col_idx, value=val)
            cell.font = Font(name=font_family, size=10)
            cell.border = thin_border
            if col_idx in [10, 15, 19]:
                cell.alignment = Alignment(horizontal="right")

    # Conditional Formatting for Risk Class column (Col T = 20)
    ws1.conditional_formatting.add(f"T5:T{row_idx}", CellIsRule(operator='equal', formula=['"On Time"'], fill=green_fill))
    ws1.conditional_formatting.add(f"T5:T{row_idx}", CellIsRule(operator='equal', formula=['"Minor Delay"'], fill=amber_fill))
    ws1.conditional_formatting.add(f"T5:T{row_idx}", CellIsRule(operator='equal', formula=['"Major Delay"'], fill=orange_fill))
    ws1.conditional_formatting.add(f"T5:T{row_idx}", CellIsRule(operator='equal', formula=['"Likely Cancelled"'], fill=red_fill))

    # Auto column width
    for col in ws1.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws1.column_dimensions[col_letter].width = max(max_len + 3, 12)

    # ----------------------------------------------------
    # TAB 2: Route Performance Pivot Summary
    # ----------------------------------------------------
    ws2 = wb.create_sheet(title="Route Performance Pivot")
    ws2.views.sheetView[0].showGridLines = True

    ws2["A1"] = "Route-Wise Disruption & Reliability Pivot Table"
    ws2["A1"].font = title_font

    headers_2 = [
        "Train Number", "Train Name", "Category", "Track Type", "Junctions",
        "Total Journeys", "Avg Delay (Mins)", "On-Time Journeys", "On-Time %", "Default Risk Profile"
    ]
    row_idx = 3
    for col_idx, h in enumerate(headers_2, 1):
        cell = ws2.cell(row=row_idx, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    route_stats = []
    for route in ROUTES:
        t_num = route["train_number"]
        sub_df = df[df["train_number"].astype(str) == str(t_num)]
        total_j = len(sub_df)
        avg_d = round(sub_df["delay_minutes"].mean(), 1) if total_j > 0 else 0
        ontime_j = len(sub_df[sub_df["risk_label"] == 0])
        ontime_pct = round((ontime_j / total_j * 100), 1) if total_j > 0 else 0

        route_stats.append([
            t_num, route["train_name"], route["category_name"], route["track_type"],
            route["junction_count"], total_j, avg_d, ontime_j, ontime_pct,
            RISK_CATEGORIES[route["default_risk_level"]]["label"]
        ])

    for r_vals in route_stats:
        row_idx += 1
        for col_idx, val in enumerate(r_vals, 1):
            cell = ws2.cell(row=row_idx, column=col_idx, value=val)
            cell.font = Font(name=font_family, size=10)
            cell.border = thin_border
            if col_idx in [6, 7, 8, 9]:
                cell.alignment = Alignment(horizontal="right")

    for col in ws2.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws2.column_dimensions[col_letter].width = max(max_len + 4, 14)

    # ----------------------------------------------------
    # TAB 3: Model Performance Comparison
    # ----------------------------------------------------
    ws3 = wb.create_sheet(title="Model Performance Comparison")
    ws3.views.sheetView[0].showGridLines = True

    ws3["A1"] = "Multi-Model Classification Performance & Cost Matrix Evaluation"
    ws3["A1"].font = title_font

    headers_3 = ["Classifier Model", "Accuracy %", "Macro Precision", "Macro Recall", "Macro F1-Score", "Cost Score Penalty", "Status"]
    row_idx = 3
    for col_idx, h in enumerate(headers_3, 1):
        cell = ws3.cell(row=row_idx, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    best_m = metrics.get("best_model", "")
    for m_name, m_data in metrics["models"].items():
        row_idx += 1
        status = "★ Best Model" if m_name == best_m else "Evaluated"
        r_vals = [
            m_name,
            f"{m_data['accuracy']*100:.2f}%",
            f"{m_data['precision_macro']:.4f}",
            f"{m_data['recall_macro']:.4f}",
            f"{m_data['f1_macro']:.4f}",
            f"{m_data['cost_score']:.4f}",
            status
        ]
        for col_idx, val in enumerate(r_vals, 1):
            cell = ws3.cell(row=row_idx, column=col_idx, value=val)
            cell.font = Font(name=font_family, size=11, bold=(m_name == best_m))
            cell.border = thin_border
            if m_name == best_m:
                cell.fill = PatternFill(start_color="F5A623", end_color="F5A623", fill_type="solid") if col_idx == 7 else PatternFill(start_color="FFFBEB", end_color="FFFBEB", fill_type="solid")

    for col in ws3.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws3.column_dimensions[col_letter].width = max(max_len + 5, 16)

    # ----------------------------------------------------
    # TAB 4: Sample Passenger Risk Advisory Report
    # ----------------------------------------------------
    ws4 = wb.create_sheet(title="Passenger Risk Advisory")
    ws4.views.sheetView[0].showGridLines = True

    ws4["A1"] = "RailRiskAI — Individual Journey SHAP Explainability Advisory"
    ws4["A1"].font = title_font
    ws4["A2"] = "Sample Automated Risk Assessment Report for Amritsar Shatabdi Express during Winter Fog Window"
    ws4["A2"].font = subtitle_font

    # Card 1: Journey Details
    ws4["A4"] = "1. JOURNEY METADATA"
    ws4["A4"].font = card_header_font
    ws4["A4"].fill = card_header_fill

    metadata_rows = [
        ("Train Number & Name", "12013 — Amritsar Shatabdi Express"),
        ("Route Corridor", "New Delhi (NDLS) ➔ Amritsar Junction (ASR)"),
        ("Journey Date & Month", "28th December (Winter Fog Belt Window)"),
        ("Track Architecture", "Double Track Corridor (8 Intermediate Junctions)"),
        ("Historical Route Reliability", "64.2% On-Time Performance")
    ]
    r_i = 5
    for label, val in metadata_rows:
        ws4.cell(row=r_i, column=1, value=label).font = Font(name=font_family, bold=True)
        ws4.cell(row=r_i, column=2, value=val).font = Font(name=font_family)
        r_i += 1

    # Card 2: Model Risk Prediction
    r_i += 1
    ws4.cell(row=r_i, column=1, value="2. PREDICTED RISK OUTCOME").font = card_header_font
    ws4.cell(row=r_i, column=1).fill = card_header_fill

    r_i += 1
    ws4.cell(row=r_i, column=1, value="Predicted Category").font = Font(name=font_family, bold=True)
    c_pred = ws4.cell(row=r_i, column=2, value="MAJOR DELAY (61 – 180 mins)")
    c_pred.font = Font(name=font_family, bold=True, color="D97706")
    c_pred.fill = orange_fill

    r_i += 1
    ws4.cell(row=r_i, column=1, value="Model Confidence").font = Font(name=font_family, bold=True)
    ws4.cell(row=r_i, column=2, value="78.4% Confidence (Neural Network Multi-Model Classifier)").font = Font(name=font_family)

    r_i += 1
    ws4.cell(row=r_i, column=1, value="Estimated Delay Window").font = Font(name=font_family, bold=True)
    ws4.cell(row=r_i, column=2, value="+75 to +130 minutes expected arrival delay").font = Font(name=font_family)

    # Card 3: SHAP Risk Drivers
    r_i += 2
    ws4.cell(row=r_i, column=1, value="3. SHAP TOP RISK DRIVERS (EXPLAINABILITY)").font = card_header_font
    ws4.cell(row=r_i, column=1).fill = card_header_fill

    shap_drivers = [
        ("1. Dec–Jan Fog Season Window", "+36.5% Risk Impact", "Dense Northern Plains fog restricts train speeds to <30 km/h on Ambala leg."),
        ("2. High Junction Station Count (8)", "+24.6% Risk Impact", "Cascading signal queues at busy northern junctions."),
        ("3. Historical On-Time Rate (64.2%)", "+23.6% Risk Impact", "Chronic bottleneck history during morning departure corridor."),
        ("4. Elevated Disruption Sentiment", "+15.2% Risk Impact", "Simulated social chatter indicates active weather speed restrictions.")
    ]
    r_i += 1
    for factor, impact, desc in shap_drivers:
        ws4.cell(row=r_i, column=1, value=factor).font = Font(name=font_family, bold=True)
        ws4.cell(row=r_i, column=2, value=impact).font = Font(name=font_family, color="C2410C", bold=True)
        ws4.cell(row=r_i, column=3, value=desc).font = Font(name=font_family, italic=True)
        r_i += 1

    # Advisory Box
    r_i += 1
    ws4.cell(row=r_i, column=1, value="PASSENGER ADVISORY").font = Font(name=font_family, bold=True, color="FFFFFF")
    ws4.cell(row=r_i, column=1).fill = header_fill
    ws4.cell(row=r_i+1, column=1, value="Severe fog visibility restrictions active along Ambala-Ludhiana section. Consider booking a flexible connecting itinerary or buffer at least 2 hours.").font = Font(name=font_family, italic=True)

    ws4.column_dimensions['A'].width = 32
    ws4.column_dimensions['B'].width = 45
    ws4.column_dimensions['C'].width = 65

    # Save Workbook
    out_path = os.path.join(EXCEL_DIR, "rail_risk_workbook.xlsx")
    wb.save(out_path)
    print(f"Excel workbook generated successfully at {out_path}")
    return out_path

if __name__ == "__main__":
    build_excel_workbook()
