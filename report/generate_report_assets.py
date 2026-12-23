"""Generate all diagrams and real experimental evaluation plots for the AGROSMART mini-project report."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.recommender import AgroSmartRecommender

OUT_DIR = Path(__file__).resolve().parent / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Serif"
plt.rcParams["axes.unicode_minus"] = False

# Palette matching the clean academic look of the reference PDF
NAVY = "#1f4e78"
BLUE_BG = "#e8f1fa"
BLUE_BD = "#4a7eb0"
GREEN_BG = "#e9f5ec"
GREEN_BD = "#4c9a63"
AMBER_BG = "#fff6e5"
AMBER_BD = "#d4942a"
PURPLE_BG = "#f3ebf8"
PURPLE_BD = "#7b4ea3"
RED_BG = "#fdecec"
RED_BD = "#c0504d"
TEAL_BG = "#e6f4f4"
TEAL_BD = "#2f8f8f"
SLATE_BG = "#f2f4f7"
SLATE_BD = "#607080"


def box(ax, x, y, w, h, text, fc="#ffffff", ec=NAVY, lw=1.4, fontsize=8.5,
        weight="normal", text_color="#1a1a1a", radius=0.12):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.04,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, fontweight=weight, color=text_color, zorder=4, linespacing=1.28)


def arrow(ax, x1, y1, x2, y2, label="", color="#2c4a6b", lw=1.3, lx_off=0, ly_off=0, fs=7.0):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=5,head_width=3",
        color=color, linewidth=lw, zorder=2, mutation_scale=1.0
    )
    ax.add_patch(arr)
    if label:
        ax.text((x1 + x2) / 2 + lx_off, (y1 + y2) / 2 + ly_off, label,
                ha="center", va="center", fontsize=fs, color="#222222",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88), zorder=5)


def make_fig4_1_architecture():
    fig, ax = plt.subplots(figsize=(9.5, 5.9), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.text(5, 5.92, "AGROSMART – Overall System Architecture", ha="center", va="center",
            fontsize=11.5, fontweight="bold", color=NAVY)

    # Layer 1: Presentation
    l1 = FancyBboxPatch((0.45, 4.45), 9.1, 1.15, boxstyle="round,pad=0.05,rounding_size=0.14",
                        fc=BLUE_BG, ec=NAVY, lw=1.5, zorder=1)
    ax.add_patch(l1)
    ax.text(5, 5.40, "PRESENTATION LAYER (Streamlit Web Dashboard & Optional FastAPI Client)",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color=NAVY)
    box(ax, 0.72, 4.62, 2.0, 0.62, "Login / Sign-Up &\nLanguage Picker (EN/KN/HI)", fc="white", ec=BLUE_BD, fontsize=7.2)
    box(ax, 2.92, 4.62, 2.0, 0.62, "Soil, Weather & City\nInput Panel + Sliders", fc="white", ec=BLUE_BD, fontsize=7.2)
    box(ax, 5.12, 4.62, 2.0, 0.62, "One-Tap GPS Locator\n(components.v2 DOM)", fc="white", ec=BLUE_BD, fontsize=7.2)
    box(ax, 7.32, 4.62, 2.0, 0.62, "AI Voice Widget &\nPlotly Dashboards", fc="white", ec=BLUE_BD, fontsize=7.2)

    arrow(ax, 5.0, 4.42, 5.0, 4.10)

    # Layer 2: Application Logic
    l2 = FancyBboxPatch((0.45, 2.90), 9.1, 1.15, boxstyle="round,pad=0.05,rounding_size=0.14",
                        fc=GREEN_BG, ec=GREEN_BD, lw=1.5, zorder=1)
    ax.add_patch(l2)
    ax.text(5, 3.85, "APPLICATION LOGIC & API LAYER (Python Services / FastAPI REST Server)",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color="#2d6a3e")
    box(ax, 0.72, 3.07, 2.0, 0.62, "Input Validation &\nNPK Ratio Engineering", fc="white", ec=GREEN_BD, fontsize=7.2)
    box(ax, 2.92, 3.07, 2.0, 0.62, "Haversine Nearest-Mandi\nMatcher (9 Cities)", fc="white", ec=GREEN_BD, fontsize=7.2)
    box(ax, 5.12, 3.07, 2.0, 0.62, "Multi-Criteria Ranker\n(Agro + Market + Bonus)", fc="white", ec=GREEN_BD, fontsize=7.2)
    box(ax, 7.32, 3.07, 2.0, 0.62, "i18n Localization Engine\n& Voice Script Builder", fc="white", ec=GREEN_BD, fontsize=7.2)

    arrow(ax, 2.7, 2.87, 2.7, 2.55)
    arrow(ax, 7.3, 2.87, 7.3, 2.55)

    # Layer 3: Dual ML + XAI
    l3a = FancyBboxPatch((0.45, 1.48), 4.35, 1.02, boxstyle="round,pad=0.05,rounding_size=0.14",
                         fc=AMBER_BG, ec=AMBER_BD, lw=1.5, zorder=1)
    ax.add_patch(l3a)
    ax.text(2.625, 2.31, "AGRONOMIC ML & EXPLAINABILITY", ha="center", va="center",
            fontsize=7.9, fontweight="bold", color="#8a5a10")
    box(ax, 0.68, 1.62, 1.85, 0.56, "RF & XGBoost Classifiers\n(40 Crops, Scaled)", fc="white", ec=AMBER_BD, fontsize=7.0)
    box(ax, 2.72, 1.62, 1.85, 0.56, "SHAP TreeExplainer\n(Plain-Language XAI)", fc="white", ec=AMBER_BD, fontsize=7.0)

    l3b = FancyBboxPatch((5.20, 1.48), 4.35, 1.02, boxstyle="round,pad=0.05,rounding_size=0.14",
                         fc=PURPLE_BG, ec=PURPLE_BD, lw=1.5, zorder=1)
    ax.add_patch(l3b)
    ax.text(7.375, 2.31, "MARKET FORECASTING ENGINE", ha="center", va="center",
            fontsize=7.9, fontweight="bold", color="#523073")
    box(ax, 5.43, 1.62, 1.85, 0.56, "XGBoost Regressor\n(Lag & Seasonal Feats)", fc="white", ec=PURPLE_BD, fontsize=7.0)
    box(ax, 7.47, 1.62, 1.85, 0.56, "Demand-Stability Index\n([0.15, 0.98] Per City)", fc="white", ec=PURPLE_BD, fontsize=7.0)

    arrow(ax, 2.625, 1.45, 2.625, 1.15)
    arrow(ax, 7.375, 1.45, 7.375, 1.15)

    # Layer 4: Data & Security
    l4 = FancyBboxPatch((0.45, 0.18), 9.1, 0.94, boxstyle="round,pad=0.05,rounding_size=0.14",
                        fc=TEAL_BG, ec=TEAL_BD, lw=1.5, zorder=1)
    ax.add_patch(l4)
    ax.text(5, 0.94, "DATA PERSISTENCE & SECURITY LAYER", ha="center", va="center",
            fontsize=8.0, fontweight="bold", color="#1c5e5e")
    box(ax, 0.72, 0.30, 2.65, 0.50, "CSV Datasets: 4,000 Agro &\n12,960 AGMARKNET Records", fc="white", ec=TEAL_BD, fontsize=7.0)
    box(ax, 3.67, 0.30, 2.65, 0.50, "Joblib Models & JSON Artifacts\n(RF, XGB, Encoder, Summaries)", fc="white", ec=TEAL_BD, fontsize=7.0)
    box(ax, 6.62, 0.30, 2.65, 0.50, "SQLite Auth DB (users.db)\nPBKDF2-HMAC-SHA256 + Salt", fc="white", ec=TEAL_BD, fontsize=7.0)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT_DIR / "fig4_1_architecture.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_2_dfd():
    fig, ax = plt.subplots(figsize=(9.5, 4.7), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    ax.text(5, 4.70, "Data Flow Diagram (Level 1) – AGROSMART", ha="center", va="center",
            fontsize=11.5, fontweight="bold", color=NAVY)

    # External entity
    box(ax, 0.35, 2.10, 1.35, 0.95, "Farmer /\nUser\n(External\nEntity)", fc=AMBER_BG, ec=AMBER_BD, fontsize=7.6, weight="bold")

    # Processes
    box(ax, 2.45, 2.15, 1.75, 0.85, "1.0\nAuth, GPS &\nInput Validation", fc=BLUE_BG, ec=BLUE_BD, fontsize=7.6)
    box(ax, 4.85, 2.15, 1.85, 0.85, "2.0\nDual ML Inference\n& Multi-Criteria\nRanking", fc=GREEN_BG, ec=GREEN_BD, fontsize=7.4)
    box(ax, 7.35, 2.15, 2.05, 0.85, "3.0\nSHAP Explanation,\ni18n & Voice\nSummary", fc=PURPLE_BG, ec=PURPLE_BD, fontsize=7.4)

    # Data stores
    box(ax, 2.45, 3.60, 1.75, 0.60, "D1: SQLite Auth\n(users.db)", fc=TEAL_BG, ec=TEAL_BD, fontsize=7.2)
    box(ax, 4.45, 0.65, 1.95, 0.62, "D2: Trained Models\n(RF, XGB .joblib)", fc=AMBER_BG, ec=AMBER_BD, fontsize=7.2)
    box(ax, 6.75, 0.65, 2.05, 0.62, "D3: Market Summary\n& City Profiles", fc=AMBER_BG, ec=AMBER_BD, fontsize=7.2)
    box(ax, 7.35, 3.60, 2.05, 0.60, "D4: i18n Dictionary\n(EN / KN / HI)", fc=SLATE_BG, ec=SLATE_BD, fontsize=7.2)

    # Arrows
    arrow(ax, 1.74, 2.57, 2.41, 2.57, "NPK, Weather,\nCity/GPS, Lang", ly_off=0.33, fs=6.2)
    arrow(ax, 3.32, 3.04, 3.32, 3.56, "Verify", lx_off=0.34, fs=6.2)
    arrow(ax, 4.24, 2.57, 4.81, 2.57, "Scaled\nVector", ly_off=0.28, fs=6.2)
    arrow(ax, 6.74, 2.57, 7.31, 2.57, "Top-N\nCrops", ly_off=0.28, fs=6.2)
    arrow(ax, 5.45, 1.31, 5.55, 2.11, "")
    arrow(ax, 7.45, 1.31, 6.15, 2.11, "")
    arrow(ax, 8.37, 3.56, 8.37, 3.04, "Labels &\nTips", lx_off=0.45, fs=6.2)

    # Return path
    ax.plot([8.37, 8.37, 1.02, 1.02], [2.11, 0.28, 0.28, 2.05], color="#2c4a6b", lw=1.3, zorder=1)
    arrow(ax, 1.02, 1.85, 1.02, 2.07)
    ax.text(4.70, 0.14, "Localized Top-N Recommendations, Price Forecasts, SHAP Explanations, Charts & Audio Speech",
            ha="center", va="center", fontsize=6.9, color="#2c4a6b")

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT_DIR / "fig4_2_dfd.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_3_preprocessing():
    fig, ax = plt.subplots(figsize=(9.5, 2.55), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.65)
    ax.axis("off")
    ax.text(5, 2.38, "Dual Data Preprocessing & Feature Engineering Workflow", ha="center", va="center",
            fontsize=10.8, fontweight="bold", color=NAVY)

    # Row 1: Agronomic
    steps1 = [
        ("1. Load\n4,000 Crop\nRecords (40)", BLUE_BG, BLUE_BD),
        ("2. Drop Nulls &\nDuplicates", BLUE_BG, BLUE_BD),
        ("3. Range Filter\n(pH 0–14, H%\n0–100, ≥0)", GREEN_BG, GREEN_BD),
        ("4. Engineer NPK\nRatios & Sum\n(7 → 11 Feats)", GREEN_BG, GREEN_BD),
        ("5. Stratified\n80/20 Split\n(Seed=42)", AMBER_BG, AMBER_BD),
        ("6. Fit Scaler\nInside Pipeline\n(Zero Leakage)", PURPLE_BG, PURPLE_BD),
    ]
    xs = [0.22, 1.86, 3.50, 5.14, 6.78, 8.42]
    ax.text(0.18, 1.82, "A) Agronomic", fontsize=7.2, fontweight="bold", color=NAVY, ha="left")
    for i, (txt, fc, ec) in enumerate(steps1):
        box(ax, xs[i], 1.24, 1.38, 0.50, txt, fc=fc, ec=ec, fontsize=6.5, radius=0.09)
        if i < len(steps1) - 1:
            arrow(ax, xs[i] + 1.41, 1.49, xs[i + 1] - 0.03, 1.49)

    # Row 2: Market
    steps2 = [
        ("1. Load 12,960\nMandi Rows\n(9 Cities×36 Mo)", BLUE_BG, BLUE_BD),
        ("2. Filter Price > 0\n& Sort by\nDate Series", BLUE_BG, BLUE_BD),
        ("3. Cyclical Month\nsin / cos\nEncoding", GREEN_BG, GREEN_BD),
        ("4. Lag-1, Lag-3\n& Rolling Mean /\nStd (3-Month)", GREEN_BG, GREEN_BD),
        ("5. Arrival\nMomentum\nFeature", AMBER_BG, AMBER_BD),
        ("6. Chronological\nSplit (Cutoff:\n2026-06-15)", PURPLE_BG, PURPLE_BD),
    ]
    ax.text(0.18, 0.88, "B) Market", fontsize=7.2, fontweight="bold", color=NAVY, ha="left")
    for i, (txt, fc, ec) in enumerate(steps2):
        box(ax, xs[i], 0.30, 1.38, 0.50, txt, fc=fc, ec=ec, fontsize=6.5, radius=0.09)
        if i < len(steps2) - 1:
            arrow(ax, xs[i] + 1.41, 0.55, xs[i + 1] - 0.03, 0.55)

    plt.tight_layout(pad=0.15)
    fig.savefig(OUT_DIR / "fig4_3_preprocessing.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_4_dual_ml():
    fig, ax = plt.subplots(figsize=(9.5, 2.3), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.35)
    ax.axis("off")
    ax.text(5, 2.08, "Dual-Pipeline ML Scoring, Viability Gating & Multi-Criteria Ranking Workflow",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    steps = [
        ("Validated Soil\n& Weather Input\n(11 Features)", BLUE_BG, BLUE_BD),
        ("RF / XGBoost /\n50-50 Ensemble\nSuitability P(y|x)", AMBER_BG, AMBER_BD),
        ("City Market\nDemand-Stability\nIndex [0.15, 0.98]", PURPLE_BG, PURPLE_BD),
        ("Viability Gate\n(P ≥ 0.015) &\n+0.08 City Bonus", GREEN_BG, GREEN_BD),
        ("Weighted Rank\n& SHAP Top\nDrivers (EN/KN/HI)", TEAL_BG, TEAL_BD),
    ]
    xs = [0.25, 2.20, 4.15, 6.10, 8.05]
    for i, (txt, fc, ec) in enumerate(steps):
        box(ax, xs[i], 0.55, 1.65, 1.02, txt, fc=fc, ec=ec, fontsize=7.5, radius=0.12)
        if i < len(steps) - 1:
            arrow(ax, xs[i] + 1.69, 1.06, xs[i + 1] - 0.04, 1.06)

    plt.tight_layout(pad=0.15)
    fig.savefig(OUT_DIR / "fig4_4_dual_ml.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_5_i18n_voice():
    fig, ax = plt.subplots(figsize=(9.5, 3.6), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.8)
    ax.axis("off")
    ax.text(5, 3.55, "Multilingual (EN / KN / HI), Live GPS & AI Voice Workflow Logic",
            ha="center", va="center", fontsize=10.8, fontweight="bold", color=NAVY)

    box(ax, 3.15, 2.82, 3.70, 0.48, "Farmer Selects Language (EN / KN / HI)\nor Taps Live GPS / Voice Mic", fc=BLUE_BG, ec=BLUE_BD, fontsize=7.4)
    arrow(ax, 5.0, 2.78, 5.0, 2.46)
    arrow(ax, 3.12, 3.06, 1.55, 2.46)
    arrow(ax, 6.88, 3.06, 8.45, 2.46)

    box(ax, 0.35, 1.72, 2.40, 0.70, "GPS Path (Local Only)\nBrowser Geolocation →\nHaversine Distance", fc=TEAL_BG, ec=TEAL_BD, fontsize=7.2)
    box(ax, 3.55, 1.72, 2.90, 0.70, "Offline i18n Dictionary\n40 Crops, 9 Cities, UI,\nSHAP Text & Tips", fc=AMBER_BG, ec=AMBER_BD, fontsize=7.2)
    box(ax, 7.25, 1.72, 2.40, 0.70, "Voice Path (Web Speech)\nSTT: City / Lang Cmd\nTTS: en-IN / kn-IN / hi-IN", fc=PURPLE_BG, ec=PURPLE_BD, fontsize=7.1)

    arrow(ax, 1.55, 1.68, 2.75, 1.15)
    arrow(ax, 5.00, 1.68, 5.00, 1.15)
    arrow(ax, 8.45, 1.68, 7.25, 1.15)

    box(ax, 1.35, 0.42, 7.30, 0.68, "Instant Reactive UI Update & Spoken Advisory Summary\n(Zero External Translation API Required • Full Privacy for GPS Coordinates)", fc=GREEN_BG, ec=GREEN_BD, fontsize=7.7, weight="bold")

    plt.tight_layout(pad=0.15)
    fig.savefig(OUT_DIR / "fig4_5_i18n_voice.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_6_e2e():
    fig, ax = plt.subplots(figsize=(9.5, 3.1), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.25)
    ax.axis("off")
    ax.text(5, 2.98, "Complete End-to-End AGROSMART System Workflow",
            ha="center", va="center", fontsize=10.8, fontweight="bold", color=NAVY)

    top = [
        ("1. Open App &\nSign In / Sign Up\n(SQLite PBKDF2)", GREEN_BG, GREEN_BD),
        ("2. Select Language\n(English / Kannada\n/ Hindi)", BLUE_BG, BLUE_BD),
        ("3. Select City or\nTap One-Tap GPS\n(Nearest Mandi)", BLUE_BG, BLUE_BD),
        ("4. Enter / Sync\nSoil NPK, pH &\nWeather Sliders", AMBER_BG, AMBER_BD),
    ]
    bot = [
        ("8. Speak / Read\nResults & Plotly\nMarket Charts", GREEN_BG, GREEN_BD),
        ("7. Translate UI,\nTips & Plain-Text\nSHAP Rationale", PURPLE_BG, PURPLE_BD),
        ("6. Combine Agro +\nMarket + Regional\nBonus & Rank Top-N", RED_BG, RED_BD),
        ("5. Validate Input,\nScale Features &\nRun RF / XGBoost", BLUE_BG, BLUE_BD),
    ]
    xs = [0.35, 2.75, 5.15, 7.55]
    for i, (txt, fc, ec) in enumerate(top):
        box(ax, xs[i], 1.78, 2.05, 0.85, txt, fc=fc, ec=ec, fontsize=7.2)
        if i < 3:
            arrow(ax, xs[i] + 2.09, 2.20, xs[i + 1] - 0.04, 2.20)

    arrow(ax, 8.57, 1.74, 8.57, 1.24, "Valid", lx_off=0.35, fs=6.8)

    for i, (txt, fc, ec) in enumerate(bot):
        box(ax, xs[i], 0.35, 2.05, 0.85, txt, fc=fc, ec=ec, fontsize=7.2)
    arrow(ax, xs[3] - 0.04, 0.77, xs[2] + 2.09, 0.77)
    arrow(ax, xs[2] - 0.04, 0.77, xs[1] + 2.09, 0.77)
    arrow(ax, xs[1] - 0.04, 0.77, xs[0] + 2.09, 0.77)

    plt.tight_layout(pad=0.15)
    fig.savefig(OUT_DIR / "fig4_6_e2e_workflow.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_7_use_case():
    fig, ax = plt.subplots(figsize=(9.2, 4.1), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.text(5, 4.12, "Use Case Diagram – AGROSMART", ha="center", va="center",
            fontsize=11.0, fontweight="bold", color=NAVY)

    # Boundary box
    bnd = patches.Rectangle((2.55, 0.25), 6.85, 3.55, fill=False, edgecolor=NAVY, linestyle="--", lw=1.4)
    ax.add_patch(bnd)
    ax.text(5.975, 3.60, "AGROSMART Web Application & REST API", ha="center", va="center",
            fontsize=8.3, fontweight="bold", color=NAVY)

    # Stick figure actor
    ax.add_patch(patches.Circle((1.1, 2.55), 0.24, fill=False, ec=NAVY, lw=1.6))
    ax.plot([1.1, 1.1], [2.31, 1.62], color=NAVY, lw=1.6)
    ax.plot([0.75, 1.45], [2.08, 2.08], color=NAVY, lw=1.6)
    ax.plot([1.1, 0.80], [1.62, 1.10], color=NAVY, lw=1.6)
    ax.plot([1.1, 1.40], [1.62, 1.10], color=NAVY, lw=1.6)
    ax.text(1.1, 0.85, "Farmer / User", ha="center", va="center", fontsize=8.0, fontweight="bold", color=NAVY)

    use_cases = [
        "Register / Login & Logout (SQLite Auth)",
        "Select Language (EN / KN / HI)",
        "Auto-Detect Nearest Mandi via Live GPS",
        "Input Soil NPK, pH, Weather & Adjust Weights",
        "View Top-N Ranked Crops & SHAP Explanations",
        "Explore Mandi Price Forecasts & Model Metrics",
        "Use AI Voice Assistant (TTS Readout & STT Cmd)",
    ]
    ys = np.linspace(3.15, 0.58, len(use_cases))
    for y, label in zip(ys, use_cases):
        e = Ellipse((6.0, y), 5.65, 0.36, fc=BLUE_BG, ec=NAVY, lw=1.2, zorder=3)
        ax.add_patch(e)
        ax.text(6.0, y, label, ha="center", va="center", fontsize=7.4, color="#1a1a1a", zorder=4)
        ax.plot([1.48, 3.16], [2.00, y], color="#3b5e85", lw=0.95, zorder=2)

    plt.tight_layout(pad=0.15)
    fig.savefig(OUT_DIR / "fig4_7_use_case.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig4_8_training():
    fig, ax = plt.subplots(figsize=(9.5, 2.2), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    ax.text(5, 1.94, "Dual-Model Training, Evaluation & Artifact Persistence Workflow",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    steps = [
        ("Raw CSV Data\n(4,000 Agro +\n12,960 Market)", BLUE_BG, BLUE_BD),
        ("Clean, Filter &\nEngineer Ratio /\nLag Features", GREEN_BG, GREEN_BD),
        ("Stratified &\nChronological\nTrain/Test Split", AMBER_BG, AMBER_BD),
        ("Fit RF, XGB\nClassifiers &\nXGB Regressor", AMBER_BG, AMBER_BD),
        ("Evaluate Acc,\nP/R/F1, CM,\nMAE & RMSE", PURPLE_BG, PURPLE_BD),
        ("Persist .joblib\n& JSON Metrics\n/ Summaries", TEAL_BG, TEAL_BD),
    ]
    xs = [0.18, 1.83, 3.48, 5.13, 6.78, 8.43]
    for i, (txt, fc, ec) in enumerate(steps):
        box(ax, xs[i], 0.45, 1.40, 1.00, txt, fc=fc, ec=ec, fontsize=7.1, radius=0.10)
        if i < len(steps) - 1:
            arrow(ax, xs[i] + 1.44, 0.95, xs[i + 1] - 0.04, 0.95)

    plt.tight_layout(pad=0.15)
    fig.savefig(OUT_DIR / "fig4_8_training.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig6_1_model_comparison(metrics):
    labels = ["Accuracy", "Precision\n(Weighted)", "Recall\n(Weighted)", "F1-Score\n(Weighted)"]
    rf_vals = [
        metrics["random_forest"]["accuracy"] * 100,
        metrics["random_forest"]["precision_weighted"] * 100,
        metrics["random_forest"]["recall_weighted"] * 100,
        metrics["random_forest"]["f1_weighted"] * 100,
    ]
    xgb_vals = [
        metrics["xgboost"]["accuracy"] * 100,
        metrics["xgboost"]["precision_weighted"] * 100,
        metrics["xgboost"]["recall_weighted"] * 100,
        metrics["xgboost"]["f1_weighted"] * 100,
    ]

    x = np.arange(len(labels))
    w = 0.34
    fig, ax = plt.subplots(figsize=(7.6, 4.0), dpi=220)
    b1 = ax.bar(x - w / 2, rf_vals, w, label="Random Forest (200 trees, depth 16)", color="#4a7eb0", edgecolor=NAVY)
    b2 = ax.bar(x + w / 2, xgb_vals, w, label="XGBoost (200 trees, lr=0.08, depth 5)", color="#4c9a63", edgecolor="#2d6a3e")

    ax.set_ylabel("Score (%)", fontsize=9.5, fontweight="bold")
    ax.set_title("Agronomic Suitability Classifier Comparison (Held-Out Test Set, n = 800)",
                 fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(90.0, 95.5)
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", fontsize=8.2, frameon=True)

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.08, f"{h:.2f}%",
                    ha="center", va="bottom", fontsize=7.6, fontweight="bold")

    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig6_1_model_comparison.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig6_2_confusion_matrix(metrics):
    cm = np.array(metrics["xgboost"]["confusion_matrix"])
    classes = [c.title() for c in metrics["classes"]]

    fig, ax = plt.subplots(figsize=(8.8, 7.6), dpi=220)
    im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
    cbar = fig.colorbar(im, ax=ax, fraction=0.042, pad=0.03)
    cbar.set_label("Test Samples (20 per class)", fontsize=8.5)

    ticks = np.arange(len(classes))
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels(classes, rotation=90, fontsize=6.4)
    ax.set_yticklabels(classes, fontsize=6.4)
    ax.set_xlabel("Predicted Crop Label", fontsize=9.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("True Crop Label", fontsize=9.5, fontweight="bold", labelpad=8)
    ax.set_title("XGBoost 40-Crop Confusion Matrix (Accuracy: 93.13%, 745 / 800 Correct)",
                 fontsize=10.5, fontweight="bold", color=NAVY, pad=10)

    # Annotate non-zero cells lightly
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            v = cm[i, j]
            if v > 0:
                ax.text(j, i, str(v), ha="center", va="center", fontsize=5.1,
                        color="white" if v > thresh else "#1f2d3d")

    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig6_2_confusion_matrix.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig6_3_market_forecast(rec: AgroSmartRecommender):
    pairs = [
        ("Kalaburagi", "pigeonpeas", "Pigeonpeas – Kalaburagi"),
        ("Davangere", "cotton", "Cotton – Davangere"),
        ("Bengaluru", "tomato", "Tomato – Bengaluru"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.3), dpi=220)
    colors = ["#1f4e78", "#4c9a63", "#c0504d"]
    for ax, (market, crop, title), col in zip(axes, pairs, colors):
        trend = rec.get_market_trend(market, crop)
        hist = trend["history"]
        dates = pd.to_datetime([h["date"] for h in hist])
        prices = [h["modal_price"] for h in hist]
        fc = trend["forecast_modal_price"]
        next_date = dates[-1] + pd.DateOffset(months=1)

        ax.plot(dates, prices, color=col, lw=1.8, marker="o", markersize=2.6, label="Historical")
        ax.plot([dates[-1], next_date], [prices[-1], fc], color="#d4942a", lw=2.0, linestyle="--", marker="D", markersize=4.5, label="Forecast")
        ax.set_title(f"{title}\n(Next Forecast: ₹{fc:,.0f})", fontsize=8.4, fontweight="bold", color=NAVY)
        ax.set_ylabel("Modal Price (INR/qtl)", fontsize=7.6)
        ax.tick_params(axis="x", rotation=35, labelsize=6.6)
        ax.tick_params(axis="y", labelsize=6.8)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend(fontsize=6.6, loc="upper left")

    fig.suptitle("AGMARKNET-Style Monthly Modal Prices & Next-Month XGBoost Forecasts (2024–2026)",
                 fontsize=10.2, fontweight="bold", color=NAVY, y=1.02)
    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig6_3_market_forecast.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig6_4_shap(rec: AgroSmartRecommender):
    res = rec.recommend(
        soil_weather=rec.get_city_climate("Mangaluru"),
        market="Mangaluru",
        model_choice="xgboost",
        top_n=1,
        lang="en",
    )
    top = res["recommendations"][0]
    attrs = top["shap_attributions"][:8][::-1]
    labels = [f"{a['feature']} ({a['value']})" for a in attrs]
    vals = [a["shap_value"] for a in attrs]
    cols = ["#4c9a63" if v >= 0 else "#c0504d" for v in vals]

    fig, ax = plt.subplots(figsize=(7.6, 3.8), dpi=220)
    bars = ax.barh(labels, vals, color=cols, edgecolor="#333333", linewidth=0.5)
    ax.axvline(0, color="#222222", lw=0.9)
    ax.set_xlabel("SHAP Contribution (Log-Odds Impact)", fontsize=9.0, fontweight="bold")
    ax.set_title(f"Top SHAP Feature Attributions – Recommended Crop: {top['crop_name']} (Mangaluru, P={top['agronomic_probability']*100:.1f}%)",
                 fontsize=9.6, fontweight="bold", color=NAVY, pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    for b, v in zip(bars, vals):
        offset = 0.03 if v >= 0 else -0.03
        ha = "left" if v >= 0 else "right"
        ax.text(v + offset, b.get_y() + b.get_height() / 2, f"{v:+.3f}",
                va="center", ha=ha, fontsize=7.6, fontweight="bold")

    ax.margins(x=0.18)
    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig6_4_shap_example.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def make_fig6_5_city_comparison(rec: AgroSmartRecommender):
    shared = {"N": 80, "P": 48, "K": 45, "temperature": 25.0, "humidity": 76.0, "ph": 6.4, "rainfall": 115.0}
    hub = rec.recommend(shared, market="Hubballi", model_choice="xgboost", top_n=3, agro_weight=0.50, lang="en")["recommendations"]
    mys = rec.recommend(shared, market="Mysuru", model_choice="xgboost", top_n=3, agro_weight=0.50, lang="en")["recommendations"]

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.3), dpi=220, sharey=True)
    for ax, recs, title in [(axes[0], hub, "Hubballi Mandi (Same Soil & Weather)"),
                            (axes[1], mys, "Mysuru Mandi (Same Soil & Weather)")]:
        crops = [r["crop_name"] for r in recs]
        agro = [r["agronomic_probability"] * 100 for r in recs]
        mkt = [r["market_demand_index"] * 100 for r in recs]
        comb = [r["combined_score"] * 100 for r in recs]
        x = np.arange(len(crops))
        w = 0.26
        ax.bar(x - w, agro, w, label="Agro Prob %", color="#4a7eb0")
        ax.bar(x, mkt, w, label="Market Index %", color="#d4942a")
        ax.bar(x + w, comb, w, label="Combined %", color="#4c9a63")
        ax.set_xticks(x)
        ax.set_xticklabels(crops, fontsize=8.5, fontweight="bold")
        ax.set_title(title, fontsize=9.2, fontweight="bold", color=NAVY)
        ax.set_ylim(0, 108)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        for xi, c in zip(x, comb):
            ax.text(xi + w, c + 1.5, f"{c:.1f}%", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.965), ncol=3, fontsize=8.0, frameon=True)
    axes[0].set_ylabel("Score (%)", fontsize=8.8, fontweight="bold")
    fig.suptitle("City-Reactive Re-Ranking Under Identical Soil & Weather Inputs (50% Agro / 50% Market)",
                 fontsize=10.0, fontweight="bold", color=NAVY, y=1.06)
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(OUT_DIR / "fig6_5_city_comparison.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


def main():
    metrics = json.loads((PROJECT_ROOT / "models" / "agronomic_metrics.json").read_text(encoding="utf-8"))
    rec = AgroSmartRecommender()

    make_fig4_1_architecture()
    make_fig4_2_dfd()
    make_fig4_3_preprocessing()
    make_fig4_4_dual_ml()
    make_fig4_5_i18n_voice()
    make_fig4_6_e2e()
    make_fig4_7_use_case()
    make_fig4_8_training()
    make_fig6_1_model_comparison(metrics)
    make_fig6_2_confusion_matrix(metrics)
    make_fig6_3_market_forecast(rec)
    make_fig6_4_shap(rec)
    make_fig6_5_city_comparison(rec)
    print(f"Generated 13 figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
