"""
RailRiskAI — Model Training, Evaluation & SHAP Analysis Pipeline
Trains 4 models: Logistic Regression, Random Forest, XGBoost, PyTorch Neural Network.
Evaluates using Cost Matrix penalizing False Negatives on Cancellations.
Computes SHAP feature importances and exports models/metrics.json.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import xgboost as xgb

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset

import shap

from config import DATA_DIR, MODELS_DIR, FEATURE_NAMES, COST_MATRIX

# 1. PyTorch Neural Network Definition
class RailRiskNN(nn.Module):
    def __init__(self, input_dim=9, num_classes=4):
        super(RailRiskNN, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, num_classes)
        )

    def forward(self, x):
        return self.net(x)

def calculate_cost_score(cm, cost_matrix):
    """
    Computes total cost penalty based on confusion matrix and cost matrix.
    Lower score = better cost performance.
    """
    cm = np.array(cm)
    cost_mat = np.array(cost_matrix)
    total_samples = np.sum(cm)
    if total_samples == 0:
        return 0.0
    total_cost = np.sum(cm * cost_mat)
    return float(round(total_cost / total_samples, 4))

def train_and_evaluate():
    # Load dataset
    csv_path = os.path.join(DATA_DIR, "train_delays.csv")
    df = pd.read_csv(csv_path)

    X = df[FEATURE_NAMES]
    y = df["risk_label"].values

    # Train / Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Save Scaler
    joblib.dump(scaler, os.path.join(MODELS_DIR, "scaler.pkl"))
    print("Scaler saved to models/scaler.pkl")

    # Class weights for PyTorch loss & Sklearn
    class_counts = np.bincount(y_train)
    class_weights = 1.0 / (class_counts + 1e-5)
    class_weights = class_weights / np.sum(class_weights) * 4.0
    tensor_class_weights = torch.tensor(class_weights, dtype=torch.float32)

    results = {}

    # --- 1. Logistic Regression ---
    print("\n--- Training Logistic Regression ---")
    lr = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)
    lr.fit(X_train_scaled, y_train)
    y_pred_lr = lr.predict(X_test_scaled)
    y_prob_lr = lr.predict_proba(X_test_scaled)
    joblib.dump(lr, os.path.join(MODELS_DIR, "logistic_regression.pkl"))

    # --- 2. Random Forest ---
    print("--- Training Random Forest ---")
    rf = RandomForestClassifier(n_estimators=150, max_depth=10, class_weight='balanced_subsample', random_state=42)
    rf.fit(X_train, y_train)  # Tree models fit raw features well
    y_pred_rf = rf.predict(X_test)
    y_prob_rf = rf.predict_proba(X_test)
    joblib.dump(rf, os.path.join(MODELS_DIR, "random_forest.pkl"))

    # --- 3. XGBoost ---
    print("--- Training XGBoost Classifier ---")
    # Custom sample weights for XGBoost based on cost matrix
    sample_weights = np.array([class_weights[c] for c in y_train])
    xgb_model = xgb.XGBClassifier(
        n_estimators=150,
        max_depth=6,
        learning_rate=0.08,
        eval_metric='mlogloss',
        random_state=42
    )
    xgb_model.fit(X_train, y_train, sample_weight=sample_weights)
    y_pred_xgb = xgb_model.predict(X_test)
    y_prob_xgb = xgb_model.predict_proba(X_test)
    joblib.dump(xgb_model, os.path.join(MODELS_DIR, "xgboost.pkl"))

    # --- 4. PyTorch Neural Network ---
    print("--- Training PyTorch Feed-Forward Neural Network ---")
    X_train_t = torch.tensor(X_train_scaled, dtype=torch.float32)
    y_train_t = torch.tensor(y_train, dtype=torch.long)
    X_test_t = torch.tensor(X_test_scaled, dtype=torch.float32)

    dataset = TensorDataset(X_train_t, y_train_t)
    loader = DataLoader(dataset, batch_size=64, shuffle=True)

    nn_model = RailRiskNN(input_dim=len(FEATURE_NAMES), num_classes=4)
    criterion = nn.CrossEntropyLoss(weight=tensor_class_weights)
    optimizer = optim.Adam(nn_model.parameters(), lr=0.005, weight_decay=1e-4)

    nn_model.train()
    for epoch in range(60):
        for bx, by in loader:
            optimizer.zero_grad()
            out = nn_model(bx)
            loss = criterion(out, by)
            loss.backward()
            optimizer.step()

    nn_model.eval()
    with torch.no_grad():
        logits = nn_model(X_test_t)
        probs_nn = torch.softmax(logits, dim=1).numpy()
        y_pred_nn = np.argmax(probs_nn, axis=1)

    torch.save(nn_model.state_dict(), os.path.join(MODELS_DIR, "neural_net.pt"))
    print("PyTorch model state dict saved to models/neural_net.pt")

    # Evaluate All Models
    models_dict = {
        "Logistic Regression": (y_pred_lr, y_prob_lr),
        "Random Forest": (y_pred_rf, y_prob_rf),
        "XGBoost": (y_pred_xgb, y_prob_xgb),
        "Neural Network": (y_pred_nn, probs_nn)
    }

    best_name = None
    best_f1 = -1.0

    for name, (y_pred, y_prob) in models_dict.items():
        acc = float(accuracy_score(y_test, y_pred))
        prec, rec, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='macro', zero_division=0)
        p_cls, r_cls, f_cls, _ = precision_recall_fscore_support(y_test, y_pred, average=None, zero_division=0)
        cm = confusion_matrix(y_test, y_pred).tolist()
        cost_score = calculate_cost_score(cm, COST_MATRIX)

        if f1 > best_f1:
            best_f1 = f1
            best_name = name

        results[name] = {
            "accuracy": round(acc, 4),
            "precision_macro": round(float(prec), 4),
            "recall_macro": round(float(rec), 4),
            "f1_macro": round(float(f1), 4),
            "cost_score": cost_score,
            "confusion_matrix": cm,
            "per_class": {
                "precision": [round(float(p), 4) for p in p_cls],
                "recall": [round(float(r), 4) for r in r_cls],
                "f1": [round(float(f), 4) for f in f_cls]
            }
        }
        print(f"{name:20s} | Acc: {acc:.4f} | F1-Macro: {f1:.4f} | Cost Score: {cost_score:.4f}")

    # SHAP Feature Importance Analysis on Best Model (XGBoost / Random Forest)
    print(f"\n--- Running SHAP Feature Importance Analysis on {best_name} ---")
    explainer = shap.TreeExplainer(xgb_model)
    shap_vals = explainer.shap_values(X_test)

    # Multi-class SHAP values list [class_0, class_1, class_2, class_3]
    if isinstance(shap_vals, list):
        mean_abs_shap = np.mean([np.abs(sv) for sv in shap_vals], axis=(0, 1))
    else:
        mean_abs_shap = np.mean(np.abs(shap_vals), axis=(0, 1))

    # Normalize to percentage
    shap_importance = mean_abs_shap / np.sum(mean_abs_shap)

    global_shap_importances = []
    for f_name, imp in zip(FEATURE_NAMES, shap_importance):
        global_shap_importances.append({
            "feature": f_name,
            "display_name": f_name.replace("_", " ").title(),
            "importance_pct": round(float(imp * 100), 2)
        })

    # Sort descending
    global_shap_importances.sort(key=lambda x: x["importance_pct"], reverse=True)

    metrics_export = {
        "best_model": best_name,
        "models": results,
        "global_shap_importance": global_shap_importances,
        "cost_matrix_used": COST_MATRIX
    }

    metrics_path = os.path.join(MODELS_DIR, "metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics_export, f, indent=2)

    print(f"\nAll models trained and saved successfully. Metrics exported to {metrics_path}")
    return metrics_export

if __name__ == "__main__":
    train_and_evaluate()
