"""Generate reproducible 40-crop Soil/Weather and 9-city AGMARKNET Market datasets for AGROSMART."""

from __future__ import annotations

import csv
import math
import random
from datetime import date
from pathlib import Path

RANDOM_SEED = 42

# 40 benchmark + Indian/Karnataka regional crops with realistic agronomic bounds:
# (N_min, N_max, P_min, P_max, K_min, K_max, temp_min, temp_max, hum_min, hum_max, ph_min, ph_max, rain_min, rain_max)
CROP_AGRONOMY_SPECS: dict[str, tuple[float, ...]] = {
    "rice": (60, 99, 35, 60, 35, 45, 20.0, 27.0, 80.0, 85.0, 5.0, 7.8, 180.0, 295.0),
    "maize": (60, 100, 35, 60, 15, 25, 18.0, 26.5, 55.0, 75.0, 5.5, 7.0, 60.0, 110.0),
    "ragi": (40, 75, 25, 45, 20, 35, 22.0, 32.0, 50.0, 75.0, 5.0, 7.5, 50.0, 100.0),
    "jowar": (50, 90, 25, 50, 20, 40, 25.0, 35.0, 40.0, 65.0, 6.0, 8.2, 40.0, 90.0),
    "bajra": (40, 80, 20, 45, 15, 35, 26.0, 36.0, 35.0, 60.0, 6.0, 8.0, 30.0, 70.0),
    "wheat": (80, 120, 40, 65, 30, 50, 12.0, 22.0, 45.0, 68.0, 6.0, 7.8, 45.0, 90.0),
    "chickpea": (20, 60, 55, 80, 75, 85, 17.0, 21.0, 14.0, 20.0, 6.0, 8.8, 65.0, 95.0),
    "kidneybeans": (0, 40, 55, 80, 15, 25, 15.0, 24.5, 18.0, 25.0, 5.5, 6.0, 60.0, 150.0),
    "pigeonpeas": (0, 40, 55, 80, 15, 25, 18.0, 37.0, 30.0, 70.0, 4.5, 7.5, 90.0, 200.0),
    "mothbeans": (0, 40, 35, 60, 15, 25, 24.0, 32.0, 40.0, 65.0, 3.5, 9.9, 30.0, 75.0),
    "mungbean": (0, 40, 35, 60, 15, 25, 27.0, 30.0, 80.0, 90.0, 6.2, 7.2, 36.0, 60.0),
    "blackgram": (20, 60, 55, 80, 15, 25, 25.0, 35.0, 60.0, 70.0, 6.5, 7.8, 60.0, 75.0),
    "lentil": (0, 40, 55, 80, 15, 25, 18.0, 30.0, 60.0, 70.0, 5.9, 7.8, 35.0, 55.0),
    "groundnut": (15, 40, 40, 65, 30, 55, 24.0, 33.0, 50.0, 75.0, 5.8, 7.2, 50.0, 110.0),
    "soybean": (20, 50, 50, 80, 35, 60, 21.0, 30.0, 60.0, 80.0, 6.0, 7.2, 70.0, 130.0),
    "sunflower": (45, 80, 45, 70, 35, 55, 20.0, 30.0, 45.0, 68.0, 6.2, 7.8, 45.0, 85.0),
    "sesame": (25, 55, 20, 45, 20, 40, 25.0, 35.0, 40.0, 65.0, 5.5, 7.5, 35.0, 75.0),
    "mustard": (55, 95, 30, 55, 25, 45, 14.0, 24.0, 45.0, 70.0, 6.0, 7.6, 30.0, 65.0),
    "sugarcane": (100, 140, 50, 85, 75, 115, 24.0, 34.0, 65.0, 88.0, 6.0, 7.8, 110.0, 190.0),
    "cotton": (100, 140, 35, 60, 15, 25, 22.0, 26.0, 75.0, 85.0, 5.8, 8.0, 60.0, 100.0),
    "jute": (60, 100, 35, 60, 35, 45, 23.0, 27.0, 70.0, 90.0, 6.0, 7.5, 150.0, 200.0),
    "coffee": (80, 120, 15, 40, 25, 35, 23.0, 28.0, 50.0, 70.0, 6.0, 7.5, 115.0, 200.0),
    "arecanut": (70, 110, 30, 55, 90, 140, 22.0, 30.0, 75.0, 95.0, 5.2, 6.8, 175.0, 290.0),
    "coconut": (0, 40, 5, 30, 25, 35, 25.0, 30.0, 90.0, 100.0, 5.5, 6.5, 130.0, 225.0),
    "pepper": (50, 85, 30, 55, 80, 130, 20.0, 29.0, 75.0, 95.0, 5.0, 6.5, 180.0, 280.0),
    "cardamom": (45, 80, 35, 65, 90, 140, 16.0, 24.0, 78.0, 95.0, 4.8, 6.2, 190.0, 300.0),
    "turmeric": (75, 115, 45, 70, 80, 125, 22.0, 31.0, 70.0, 88.0, 5.5, 7.0, 120.0, 195.0),
    "chilli": (70, 110, 40, 65, 45, 75, 22.0, 32.0, 55.0, 78.0, 6.0, 7.4, 65.0, 115.0),
    "tomato": (75, 115, 50, 80, 50, 80, 19.0, 28.0, 55.0, 78.0, 6.0, 7.0, 55.0, 105.0),
    "onion": (65, 105, 40, 65, 50, 85, 18.0, 29.0, 50.0, 72.0, 6.0, 7.5, 45.0, 85.0),
    "potato": (85, 125, 60, 95, 80, 120, 14.0, 22.0, 65.0, 85.0, 5.2, 6.5, 60.0, 110.0),
    "pomegranate": (0, 40, 5, 30, 35, 45, 18.0, 25.0, 85.0, 95.0, 5.5, 7.2, 102.0, 112.0),
    "banana": (80, 120, 70, 95, 45, 55, 25.0, 30.0, 75.0, 85.0, 5.5, 6.5, 90.0, 120.0),
    "mango": (0, 40, 15, 40, 25, 35, 27.0, 36.0, 45.0, 55.0, 4.5, 7.0, 89.0, 101.0),
    "grapes": (0, 40, 120, 145, 195, 205, 8.8, 42.0, 80.0, 84.0, 5.5, 6.5, 65.0, 75.0),
    "watermelon": (80, 120, 5, 30, 45, 55, 24.0, 27.0, 80.0, 90.0, 6.0, 7.0, 40.0, 60.0),
    "muskmelon": (80, 120, 5, 30, 45, 55, 27.0, 30.0, 90.0, 95.0, 6.0, 6.8, 20.0, 30.0),
    "apple": (0, 40, 120, 145, 195, 205, 21.0, 24.0, 90.0, 95.0, 5.5, 6.5, 100.0, 125.0),
    "orange": (0, 40, 5, 30, 5, 15, 10.0, 35.0, 90.0, 95.0, 6.0, 8.0, 100.0, 120.0),
    "papaya": (30, 70, 45, 70, 45, 55, 23.0, 44.0, 90.0, 95.0, 6.5, 7.0, 40.0, 250.0),
}

# Base modal prices (INR/quintal), base monthly arrivals (tonnes), peak harvest month, volatility
CROP_MARKET_SPECS: dict[str, tuple[float, float, int, float]] = {
    "rice": (2350, 1450, 11, 0.06),
    "maize": (2120, 1200, 10, 0.08),
    "ragi": (3450, 890, 11, 0.07),
    "jowar": (3180, 740, 2, 0.08),
    "bajra": (2520, 610, 10, 0.09),
    "wheat": (2425, 1100, 4, 0.06),
    "chickpea": (5600, 520, 3, 0.10),
    "kidneybeans": (7800, 280, 10, 0.12),
    "pigeonpeas": (8900, 610, 1, 0.11),
    "mothbeans": (6400, 190, 10, 0.14),
    "mungbean": (7950, 340, 9, 0.11),
    "blackgram": (7400, 390, 10, 0.10),
    "lentil": (6250, 410, 3, 0.09),
    "groundnut": (6350, 820, 11, 0.09),
    "soybean": (4750, 940, 10, 0.09),
    "sunflower": (6650, 510, 2, 0.10),
    "sesame": (11800, 240, 10, 0.13),
    "mustard": (5650, 480, 3, 0.09),
    "sugarcane": (3400, 2400, 1, 0.05),
    "cotton": (7100, 920, 12, 0.09),
    "jute": (5100, 640, 8, 0.09),
    "coffee": (14800, 290, 2, 0.11),
    "arecanut": (44500, 410, 12, 0.08),
    "coconut": (3150, 1300, 6, 0.08),
    "pepper": (52000, 180, 3, 0.12),
    "cardamom": (135000, 95, 11, 0.15),
    "turmeric": (12400, 360, 3, 0.11),
    "chilli": (16200, 520, 2, 0.14),
    "tomato": (2200, 1350, 12, 0.24),
    "onion": (2450, 1550, 1, 0.22),
    "potato": (2150, 1250, 2, 0.16),
    "pomegranate": (9200, 310, 2, 0.16),
    "banana": (1950, 1600, 8, 0.13),
    "mango": (5400, 880, 5, 0.22),
    "grapes": (6800, 460, 3, 0.18),
    "watermelon": (1350, 950, 4, 0.19),
    "muskmelon": (1800, 540, 4, 0.18),
    "apple": (8600, 430, 9, 0.14),
    "orange": (4200, 680, 12, 0.15),
    "papaya": (2100, 720, 7, 0.14),
}

# 9 Karnataka/Indian regional cities with:
# - typical soil/weather profile (for city auto-preset or display)
# - strong regional market specialization crops (higher demand momentum & price stability)
CITY_PROFILES: dict[str, dict] = {
    "Davangere": {
        "state": "Karnataka",
        "price_mult": 1.00,
        "arrival_mult": 1.05,
        "climate": {"N": 82, "P": 48, "K": 40, "temperature": 26.0, "humidity": 72.0, "ph": 6.5, "rainfall": 95.0},
        "priority_crops": ["maize", "rice", "cotton", "arecanut", "tomato", "groundnut", "banana"],
        "low_demand_crops": ["apple", "jute", "cardamom", "wheat", "mustard"],
    },
    "Bengaluru": {
        "state": "Karnataka",
        "price_mult": 1.12,
        "arrival_mult": 1.35,
        "climate": {"N": 65, "P": 55, "K": 45, "temperature": 23.5, "humidity": 68.0, "ph": 6.3, "rainfall": 85.0},
        "priority_crops": ["ragi", "tomato", "grapes", "mango", "banana", "potato", "onion", "pomegranate"],
        "low_demand_crops": ["jute", "cotton", "mothbeans", "arecanut", "cardamom"],
    },
    "Hubballi": {
        "state": "Karnataka",
        "price_mult": 0.99,
        "arrival_mult": 1.00,
        "climate": {"N": 75, "P": 45, "K": 32, "temperature": 27.5, "humidity": 60.0, "ph": 7.0, "rainfall": 75.0},
        "priority_crops": ["cotton", "chilli", "jowar", "chickpea", "groundnut", "onion", "soybean", "wheat"],
        "low_demand_crops": ["coconut", "cardamom", "pepper", "apple", "jute"],
    },
    "Mysuru": {
        "state": "Karnataka",
        "price_mult": 1.03,
        "arrival_mult": 0.95,
        "climate": {"N": 70, "P": 45, "K": 55, "temperature": 24.5, "humidity": 74.0, "ph": 6.4, "rainfall": 115.0},
        "priority_crops": ["ragi", "sugarcane", "turmeric", "rice", "banana", "coconut", "coffee"],
        "low_demand_crops": ["apple", "mustard", "mothbeans", "jute", "wheat"],
    },
    "Belagavi": {
        "state": "Karnataka",
        "price_mult": 1.01,
        "arrival_mult": 1.10,
        "climate": {"N": 95, "P": 60, "K": 75, "temperature": 25.0, "humidity": 73.0, "ph": 6.6, "rainfall": 125.0},
        "priority_crops": ["sugarcane", "soybean", "potato", "maize", "groundnut", "jowar", "turmeric"],
        "low_demand_crops": ["coconut", "cardamom", "apple", "jute", "muskmelon"],
    },
    "Shivamogga": {
        "state": "Karnataka",
        "price_mult": 1.04,
        "arrival_mult": 0.95,
        "climate": {"N": 85, "P": 42, "K": 95, "temperature": 25.0, "humidity": 84.0, "ph": 5.8, "rainfall": 210.0},
        "priority_crops": ["arecanut", "rice", "pepper", "coffee", "banana", "turmeric", "maize"],
        "low_demand_crops": ["chickpea", "mothbeans", "mustard", "bajra", "apple"],
    },
    "Mangaluru": {
        "state": "Karnataka",
        "price_mult": 1.06,
        "arrival_mult": 0.90,
        "climate": {"N": 60, "P": 32, "K": 80, "temperature": 27.0, "humidity": 88.0, "ph": 5.6, "rainfall": 245.0},
        "priority_crops": ["coconut", "arecanut", "pepper", "rice", "cardamom", "papaya", "banana"],
        "low_demand_crops": ["wheat", "chickpea", "mustard", "apple", "bajra"],
    },
    "Kalaburagi": {
        "state": "Karnataka",
        "price_mult": 0.98,
        "arrival_mult": 1.00,
        "climate": {"N": 35, "P": 65, "K": 30, "temperature": 29.5, "humidity": 52.0, "ph": 7.2, "rainfall": 65.0},
        "priority_crops": ["pigeonpeas", "chickpea", "blackgram", "mungbean", "jowar", "bajra", "sunflower", "sesame"],
        "low_demand_crops": ["arecanut", "cardamom", "pepper", "apple", "coconut"],
    },
    "Mandya": {
        "state": "Karnataka",
        "price_mult": 1.01,
        "arrival_mult": 1.15,
        "climate": {"N": 105, "P": 60, "K": 80, "temperature": 25.5, "humidity": 76.0, "ph": 6.6, "rainfall": 140.0},
        "priority_crops": ["sugarcane", "rice", "ragi", "coconut", "banana", "watermelon"],
        "low_demand_crops": ["apple", "mustard", "mothbeans", "jute", "cardamom"],
    },
}


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def generate_agronomic_dataset(output_path: Path, samples_per_crop: int = 100) -> int:
    """Generate the 40-crop soil & weather dataset and write it to CSV."""
    rng = random.Random(RANDOM_SEED)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[list[object]] = []

    for crop, bounds in CROP_AGRONOMY_SPECS.items():
        (
            n_lo, n_hi,
            p_lo, p_hi,
            k_lo, k_hi,
            t_lo, t_hi,
            h_lo, h_hi,
            ph_lo, ph_hi,
            r_lo, r_hi,
        ) = bounds

        for _ in range(samples_per_crop):
            n_val = int(round(_clamp(rng.gauss((n_lo + n_hi) / 2, max(1.0, (n_hi - n_lo) / 3.5)), n_lo, n_hi)))
            p_val = int(round(_clamp(rng.gauss((p_lo + p_hi) / 2, max(1.0, (p_hi - p_lo) / 3.5)), p_lo, p_hi)))
            k_val = int(round(_clamp(rng.gauss((k_lo + k_hi) / 2, max(1.0, (k_hi - k_lo) / 3.5)), k_lo, k_hi)))
            temp = round(_clamp(rng.gauss((t_lo + t_hi) / 2, max(0.3, (t_hi - t_lo) / 3.5)), t_lo, t_hi), 2)
            hum = round(_clamp(rng.gauss((h_lo + h_hi) / 2, max(0.5, (h_hi - h_lo) / 3.5)), h_lo, h_hi), 2)
            ph = round(_clamp(rng.gauss((ph_lo + ph_hi) / 2, max(0.1, (ph_hi - ph_lo) / 3.5)), ph_lo, ph_hi), 2)
            rain = round(_clamp(rng.gauss((r_lo + r_hi) / 2, max(1.0, (r_hi - r_lo) / 3.5)), r_lo, r_hi), 2)
            rows.append([n_val, p_val, k_val, temp, hum, ph, rain, crop])

    rng.shuffle(rows)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"])
        writer.writerows(rows)

    return len(rows)


def generate_market_dataset(output_path: Path, start_year: int = 2024, num_months: int = 36) -> int:
    """Generate AGMARKNET-style monthly mandi records with strong city-level specialization."""
    rng = random.Random(RANDOM_SEED + 101)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[list[object]] = []

    for market, profile in CITY_PROFILES.items():
        state = profile["state"]
        price_mult = profile["price_mult"]
        arrival_mult = profile["arrival_mult"]
        priority_set = set(profile["priority_crops"])
        low_set = set(profile["low_demand_crops"])

        for commodity, (base_price, base_arrivals, harvest_month, vol) in CROP_MARKET_SPECS.items():
            # Regional specialization strongly shapes demand growth, arrivals, and price stability
            if commodity in priority_set:
                trend_slope = rng.uniform(0.004, 0.009)
                regional_price_boost = rng.uniform(1.06, 1.16)
                regional_arrival_boost = rng.uniform(1.30, 1.70)
                regional_vol = vol * 0.55
            elif commodity in low_set:
                trend_slope = rng.uniform(-0.005, -0.001)
                regional_price_boost = rng.uniform(0.86, 0.94)
                regional_arrival_boost = rng.uniform(0.35, 0.60)
                regional_vol = vol * 1.45
            else:
                trend_slope = rng.uniform(-0.001, 0.003)
                regional_price_boost = rng.uniform(0.96, 1.04)
                regional_arrival_boost = rng.uniform(0.85, 1.15)
                regional_vol = vol

            for m_idx in range(num_months):
                year = start_year + (m_idx // 12)
                month = (m_idx % 12) + 1
                rec_date = date(year, month, 15).isoformat()

                phase = 2.0 * math.pi * (month - harvest_month) / 12.0
                arrival_season = 1.0 + 0.30 * math.cos(phase)
                price_season = 1.0 - 0.10 * math.cos(phase)

                trend_factor = 1.0 + trend_slope * m_idx
                noise_p = rng.gauss(1.0, regional_vol * 0.40)
                noise_a = rng.gauss(1.0, 0.08)

                modal_price = round(
                    max(400.0, base_price * price_mult * regional_price_boost * price_season * trend_factor * noise_p),
                    2,
                )
                spread = modal_price * rng.uniform(0.05, 0.12)
                min_price = round(max(300.0, modal_price - spread), 2)
                max_price = round(modal_price + spread * rng.uniform(0.9, 1.3), 2)

                arr_growth = 1.0 + (trend_slope * 1.5 * m_idx)
                arrivals = round(
                    max(15.0, base_arrivals * arrival_mult * regional_arrival_boost * arrival_season * arr_growth * noise_a),
                    2,
                )

                rows.append([
                    rec_date,
                    state,
                    market,
                    commodity,
                    arrivals,
                    min_price,
                    max_price,
                    modal_price,
                ])

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "arrival_date",
            "state",
            "market",
            "commodity",
            "arrivals_tonnes",
            "min_price",
            "max_price",
            "modal_price",
        ])
        writer.writerows(rows)

    return len(rows)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    agro_path = root / "data" / "raw" / "crop_recommendation.csv"
    market_path = root / "data" / "raw" / "agmarknet_market_data.csv"

    n_agro = generate_agronomic_dataset(agro_path)
    n_market = generate_market_dataset(market_path)
    print(f"Generated {n_agro} agronomic rows ({len(CROP_AGRONOMY_SPECS)} crops) -> {agro_path}")
    print(f"Generated {n_market} market rows ({len(CITY_PROFILES)} cities) -> {market_path}")


if __name__ == "__main__":
    main()
