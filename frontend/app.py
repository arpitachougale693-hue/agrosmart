"""AGROSMART Multilingual, City-Reactive & AI-Voice Streamlit Frontend."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.auth import init_db
from backend.i18n import (
    LANGUAGES,
    build_location_voice_message,
    build_voice_summary,
    t,
    translate_crop,
    translate_feature,
    translate_market,
)
from backend.location import find_nearest_city
from backend.recommender import AgroSmartRecommender
from frontend.auth_ui import perform_logout, render_login_page, render_logout_page
from frontend.location_component import render_live_location_widget
from frontend.voice_component import render_ai_voice_widget

st.set_page_config(
    page_title="AGROSMART | AI Crop Recommendation",
    page_icon="🌱",
    layout="wide",
)


@st.cache_resource
def load_recommender() -> AgroSmartRecommender:
    return AgroSmartRecommender()


@st.cache_data
def load_datasets() -> tuple[pd.DataFrame, pd.DataFrame]:
    agro_df = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "crop_recommendation.csv")
    market_df = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "agmarknet_market_data.csv")
    return agro_df, market_df


def _sync_city_climate(recommender: AgroSmartRecommender, city: str) -> None:
    """Update soil/weather slider values in session_state to match the selected city's typical climate."""
    climate = recommender.get_city_climate(city)
    st.session_state["input_N"] = int(climate["N"])
    st.session_state["input_P"] = int(climate["P"])
    st.session_state["input_K"] = int(climate["K"])
    st.session_state["input_ph"] = float(climate["ph"])
    st.session_state["input_temp"] = float(climate["temperature"])
    st.session_state["input_hum"] = float(climate["humidity"])
    st.session_state["input_rain"] = float(climate["rainfall"])


def _apply_voice_command(cmd: str, markets: list[str], recommender: AgroSmartRecommender) -> str | None:
    """Parse spoken/typed city or language command and update session state."""
    lowered = cmd.strip().lower()
    if not lowered:
        return None
    for m in markets:
        if m.lower() in lowered:
            st.session_state["selected_city"] = m
            if st.session_state.get("auto_city_climate", True):
                _sync_city_climate(recommender, m)
            return f"City switched to {m}"
    if "kannada" in lowered or "ಕನ್ನಡ" in lowered:
        st.session_state["selected_lang"] = "kn"
        return "Language switched to Kannada"
    if "hindi" in lowered or "हिन्दी" in lowered:
        st.session_state["selected_lang"] = "hi"
        return "Language switched to Hindi"
    if "english" in lowered:
        st.session_state["selected_lang"] = "en"
        return "Language switched to English"
    return None


def fetch_recommendations(
    recommender: AgroSmartRecommender,
    payload: dict,
) -> dict:
    return recommender.recommend(
        soil_weather={
            "N": payload["N"],
            "P": payload["P"],
            "K": payload["K"],
            "temperature": payload["temperature"],
            "humidity": payload["humidity"],
            "ph": payload["ph"],
            "rainfall": payload["rainfall"],
        },
        market=payload["market"],
        model_choice=payload["model_choice"],
        top_n=payload["top_n"],
        agro_weight=payload["agro_weight"],
        lang=payload["lang"],
    )


def main() -> None:
    init_db()

    if st.session_state.get("logged_out"):
        render_logout_page()
        return

    if not st.session_state.get("authenticated"):
        render_login_page()
        return

    recommender = load_recommender()
    agro_df, market_df = load_datasets()
    markets = recommender.get_available_markets()

    # Initialize persistent state defaults
    if "selected_city" not in st.session_state:
        st.session_state["selected_city"] = "Davangere" if "Davangere" in markets else markets[0]
    if "selected_lang" not in st.session_state:
        st.session_state["selected_lang"] = "en"
    if "auto_city_climate" not in st.session_state:
        st.session_state["auto_city_climate"] = True
    if "input_N" not in st.session_state:
        _sync_city_climate(recommender, st.session_state["selected_city"])

    lang = st.session_state["selected_lang"]

    # Top Header: Title + Language Selector
    col_title, col_lang = st.columns([4.2, 1.4])
    with col_lang:
        lang = st.selectbox(
            "Language / ಭಾಷೆ / भाषा",
            options=list(LANGUAGES.keys()),
            key="selected_lang",
            format_func=lambda code: LANGUAGES[code],
        )

    with col_title:
        st.title(f"🌱 {t('app_title', lang)}")
        st.caption(t("app_subtitle", lang))

    # One-tap Live GPS Locator (runs BEFORE city/slider widgets so updates never trigger Streamlit errors)
    gps_payload = render_live_location_widget(
        lang=lang,
        last_location_info=st.session_state.get("live_location_info"),
    )
    if gps_payload is not None and gps_payload.get("ts") != st.session_state.get("last_gps_ts"):
        try:
            nearest = find_nearest_city(gps_payload["lat"], gps_payload["lon"])
            st.session_state["last_gps_ts"] = gps_payload.get("ts")
            st.session_state["selected_city"] = nearest["city"]
            if st.session_state.get("auto_city_climate", True):
                _sync_city_climate(recommender, nearest["city"])
            st.session_state["live_location_info"] = {
                **nearest,
                "accuracy_m": int(gps_payload.get("accuracy") or 0),
            }
            st.toast(
                f"📍 {t('loc_status_found', lang)}: {translate_market(nearest['city'], lang)} "
                f"(~{round(nearest['distance_km'])} {t('loc_distance_unit', lang)})"
            )
        except ValueError as exc:
            st.warning(str(exc))

    loc_info = st.session_state.get("live_location_info")
    if loc_info:
        with st.expander(f"🗺️ {t('loc_map_expander', lang)}", expanded=False):
            map_df = pd.DataFrame([
                {"lat": loc_info["user_lat"], "lon": loc_info["user_lon"]},
                {"lat": loc_info["city_lat"], "lon": loc_info["city_lon"]},
            ])
            st.map(map_df, zoom=7)
            st.caption(
                f"📍 **{t('loc_status_found', lang)}:** {translate_market(loc_info['city'], lang)} "
                f"(~{round(loc_info['distance_km'])} {t('loc_distance_unit', lang)}) · "
                f"{t('loc_accuracy_label', lang)}: ±{loc_info.get('accuracy_m', 0)} m"
            )
            st.info(build_location_voice_message(loc_info["city"], loc_info["distance_km"], lang=lang))

    def _pick_city(chosen_city: str) -> None:
        st.session_state["selected_city"] = chosen_city
        if st.session_state.get("auto_city_climate", True):
            _sync_city_climate(recommender, chosen_city)

    with st.expander(f"🏙️ {t('loc_quick_pick_title', lang)}", expanded=False):
        q_cols = st.columns(3)
        for idx, city_name in enumerate(markets):
            with q_cols[idx % 3]:
                is_active = st.session_state["selected_city"] == city_name
                st.button(
                    f"{'✅ ' if is_active else '📍 '}{translate_market(city_name, lang)}",
                    key=f"quick_city_btn_{city_name}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    on_click=_pick_city,
                    args=(city_name,),
                )

    def _on_city_change() -> None:
        if st.session_state.get("auto_city_climate", True):
            _sync_city_climate(recommender, st.session_state["selected_city"])

    market = st.selectbox(
        t("market_label", lang),
        options=markets,
        key="selected_city",
        format_func=lambda m: translate_market(m, lang),
        on_change=_on_city_change,
    )

    # Sidebar: User Account, Soil, Weather, Ranking & AI Voice Controls
    with st.sidebar:
        user = st.session_state.get("user") or {}
        st.markdown(f"**👤 {user.get('full_name', 'Farmer')}**")
        st.caption(f"{t('auth_welcome_user', lang)}: `@{user.get('username', 'farmer')}`")
        if st.button(f"🚪 {t('auth_logout_btn', lang)}", use_container_width=True, key="sidebar_logout_btn"):
            perform_logout()
        st.divider()

        st.checkbox(
            t("auto_city_climate", lang),
            key="auto_city_climate",
            help="When enabled, selecting a city updates typical regional soil & weather parameters automatically.",
        )

        st.header(t("sidebar_soil", lang))
        n_val = st.slider(translate_feature("N", lang), 0, 140, key="input_N")
        p_val = st.slider(translate_feature("P", lang), 0, 145, key="input_P")
        k_val = st.slider(translate_feature("K", lang), 0, 205, key="input_K")
        ph_val = st.slider(translate_feature("ph", lang), 3.5, 9.5, step=0.1, key="input_ph")

        st.header(t("sidebar_weather", lang))
        temp_val = st.slider(translate_feature("temperature", lang), 8.0, 44.0, step=0.5, key="input_temp")
        hum_val = st.slider(translate_feature("humidity", lang), 10.0, 100.0, step=1.0, key="input_hum")
        rain_val = st.slider(translate_feature("rainfall", lang), 15.0, 300.0, step=5.0, key="input_rain")

        st.header(t("sidebar_market_model", lang))
        model_choice = st.selectbox(
            t("model_label", lang),
            options=["xgboost", "random_forest", "ensemble"],
            format_func=lambda m: {"xgboost": "XGBoost", "random_forest": "Random Forest", "ensemble": "RF + XGBoost Ensemble"}[m],
        )
        top_n = st.slider(t("top_n_label", lang), 2, 6, 3)
        agro_weight = st.slider(t("agro_weight_label", lang), 0.30, 0.90, 0.55, step=0.05)

        st.header("🎙️ AI Voice Settings")
        auto_speak = st.checkbox("Auto-speak when city or crop updates", value=False)
        speech_rate = st.slider("Voice Speed", 0.75, 1.35, 1.0, step=0.05)

        run_btn = st.button(t("recommend_btn", lang), type="primary", use_container_width=True)

    payload = {
        "N": float(n_val),
        "P": float(p_val),
        "K": float(k_val),
        "temperature": float(temp_val),
        "humidity": float(hum_val),
        "ph": float(ph_val),
        "rainfall": float(rain_val),
        "market": market,
        "model_choice": model_choice,
        "top_n": int(top_n),
        "agro_weight": float(agro_weight),
        "lang": lang,
    }

    tab_rec, tab_mkt, tab_eval, tab_data = st.tabs([
        t("tab_recommend", lang),
        t("tab_market", lang),
        t("tab_eval", lang),
        t("tab_data", lang),
    ])

    if run_btn or "last_result" not in st.session_state or st.session_state.get("last_payload") != payload:
        try:
            st.session_state["last_result"] = fetch_recommendations(recommender, payload)
            st.session_state["last_payload"] = payload
        except Exception as exc:
            st.error(f"Recommendation error: {exc}")
            st.stop()

    result = st.session_state["last_result"]
    recs = result["recommendations"]

    with tab_rec:
        st.caption(f"📍 **{translate_market(market, lang)}** — Showing top {len(recs)} crops out of 40 supported crops")

        cols = st.columns(len(recs))
        for col, rec in zip(cols, recs):
            with col:
                st.subheader(f"#{rec['rank']} {rec['crop_name']}")
                if rec.get("is_regional_specialty"):
                    st.caption(f"⭐ {t('regional_badge', lang)}")
                st.metric(t("final_score", lang), f"{rec['combined_score'] * 100:.1f}%")
                st.metric(t("agro_prob", lang), f"{rec['agronomic_probability'] * 100:.1f}%")
                st.metric(
                    t("market_index", lang),
                    f"{rec['market_demand_index']:.2f} / 1.00",
                    delta=t(rec["volatility_key"], lang),
                    delta_color="off",
                )
                st.metric(
                    t("expected_price", lang),
                    f"₹{rec['forecast_modal_price']:,.0f} / qtl",
                    delta=f"{rec['price_change_pct']:+.1f}%",
                )

        st.divider()

        # AI Voice Assistant Section
        spoken_script = build_voice_summary(market=market, recommendations=recs, lang=lang)
        render_ai_voice_widget(
            spoken_text=spoken_script,
            lang=lang,
            auto_speak=auto_speak,
            speech_rate=speech_rate,
            title=t("voice_panel_title", lang),
        )

        def _handle_voice_command() -> None:
            cmd = st.session_state.get("voice_cmd_input", "")
            msg = _apply_voice_command(cmd, markets, recommender)
            if msg:
                st.session_state["voice_cmd_feedback"] = ("success", msg)
            else:
                st.session_state["voice_cmd_feedback"] = (
                    "warning",
                    "Try a city name like Bengaluru, Davangere, Kalaburagi, or a language like Kannada/Hindi.",
                )

        vc_col1, vc_col2 = st.columns([3, 1])
        with vc_col1:
            st.text_input(
                "Quick Voice / City Command (e.g., 'Mangaluru', 'Kalaburagi', 'Kannada', 'Hindi')",
                placeholder="Type or paste spoken city/language command...",
                key="voice_cmd_input",
            )
        with vc_col2:
            st.write("")
            st.write("")
            st.button(
                "Apply Command",
                use_container_width=True,
                key="apply_voice_cmd_btn",
                on_click=_handle_voice_command,
            )

        feedback = st.session_state.pop("voice_cmd_feedback", None)
        if feedback:
            level, text = feedback
            if level == "success":
                st.success(text)
            else:
                st.warning(text)

        st.divider()

        # Plain-language explanations and tips
        st.subheader(t("why_recommended", lang))
        for rec in recs:
            with st.expander(f"#{rec['rank']} {rec['crop_name']} — {rec['combined_score'] * 100:.1f}%", expanded=(rec["rank"] == 1)):
                st.info(rec["explanation"])
                st.success(f"**{t('farming_tip', lang)}:** {rec['farming_tip']}")

        # Plotly visual breakdown
        c1, c2 = st.columns(2)
        with c1:
            score_df = pd.DataFrame([
                {
                    "Crop": rec["crop_name"],
                    t("agro_prob", lang): rec["agronomic_probability"] * 100,
                    t("market_index", lang): rec["market_demand_index"] * 100,
                    t("final_score", lang): rec["combined_score"] * 100,
                }
                for rec in recs
            ])
            fig_scores = px.bar(
                score_df,
                x="Crop",
                y=[t("agro_prob", lang), t("market_index", lang), t("final_score", lang)],
                barmode="group",
                title=t("chart_scores", lang),
            )
            fig_scores.update_layout(yaxis_title="Score (%)", legend_title="")
            st.plotly_chart(fig_scores, use_container_width=True)

        with c2:
            top_rec = recs[0]
            shap_df = pd.DataFrame(top_rec["shap_attributions"]).head(8)
            shap_df = shap_df.sort_values("shap_value")
            colors = ["#2e7d32" if v >= 0 else "#c62828" for v in shap_df["shap_value"]]
            fig_shap = go.Figure(
                go.Bar(
                    x=shap_df["shap_value"],
                    y=shap_df["feature_label"],
                    orientation="h",
                    marker_color=colors,
                )
            )
            fig_shap.update_layout(
                title=f"{t('chart_shap', lang)}: {top_rec['crop_name']}",
                xaxis_title="SHAP Impact",
                yaxis_title="",
            )
            st.plotly_chart(fig_shap, use_container_width=True)

    with tab_mkt:
        sel_col1, sel_col2 = st.columns(2)
        with sel_col1:
            mkt_choice = st.selectbox(
                t("market_label", lang),
                options=markets,
                index=markets.index(market),
                format_func=lambda m: translate_market(m, lang),
                key="mkt_tab_market",
            )
        with sel_col2:
            crops_list = sorted(market_df["commodity"].unique().tolist())
            default_crop = recs[0]["crop_id"] if recs else "rice"
            crop_choice = st.selectbox(
                "Crop / Commodity (40 Crops)",
                options=crops_list,
                index=crops_list.index(default_crop) if default_crop in crops_list else 0,
                format_func=lambda c: translate_crop(c, lang),
                key="mkt_tab_crop",
            )

        trend = recommender.get_market_trend(mkt_choice, crop_choice)
        hist_df = pd.DataFrame(trend["history"])
        if not hist_df.empty:
            fig_mkt = make_subplots(specs=[[{"secondary_y": True}]])
            fig_mkt.add_trace(
                go.Bar(
                    x=hist_df["date"],
                    y=hist_df["arrivals_tonnes"],
                    name="Arrivals (Tonnes)",
                    opacity=0.35,
                    marker_color="#64b5f6",
                ),
                secondary_y=True,
            )
            fig_mkt.add_trace(
                go.Scatter(
                    x=hist_df["date"],
                    y=hist_df["modal_price"],
                    name="Historical Modal Price (₹/qtl)",
                    mode="lines+markers",
                    line=dict(color="#1b5e20", width=2.5),
                ),
                secondary_y=False,
            )
            if trend["forecast_modal_price"] is not None:
                last_dt = pd.to_datetime(hist_df["date"].iloc[-1]) + pd.DateOffset(months=1)
                fig_mkt.add_trace(
                    go.Scatter(
                        x=[hist_df["date"].iloc[-1], last_dt.strftime("%Y-%m-%d")],
                        y=[hist_df["modal_price"].iloc[-1], trend["forecast_modal_price"]],
                        name="Forecasted Modal Price (₹/qtl)",
                        mode="lines+markers",
                        line=dict(color="#ef6c00", width=3, dash="dash"),
                        marker=dict(size=10, symbol="diamond"),
                    ),
                    secondary_y=False,
                )
            fig_mkt.update_layout(
                title=f"{t('chart_market_trend', lang)} — {translate_crop(crop_choice, lang)} ({translate_market(mkt_choice, lang)})",
                hovermode="x unified",
            )
            fig_mkt.update_yaxes(title_text="Modal Price (₹/quintal)", secondary_y=False)
            fig_mkt.update_yaxes(title_text="Arrivals (Tonnes)", secondary_y=True)
            st.plotly_chart(fig_mkt, use_container_width=True)

        mkt_rows = [
            {
                "Crop": translate_crop(c_id, lang),
                "Latest Price (₹/qtl)": info["latest_modal_price"],
                "Forecast Price (₹/qtl)": info["forecast_modal_price"],
                "Trend (%)": info["price_change_pct"],
                "Arrivals (t)": info["latest_arrivals_tonnes"],
                "Demand Index": info["demand_stability_index"],
                "Stability": t(info["volatility_key"], lang),
            }
            for c_id, info in recommender.market_summary[mkt_choice].items()
        ]
        st.dataframe(
            pd.DataFrame(mkt_rows).sort_values("Demand Index", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

    with tab_eval:
        agro_m = recommender.agronomic_metrics
        mkt_m = recommender.market_metrics

        st.subheader("Agronomic Classification Performance (40 Crops, Stratified Held-Out Test Set)")
        eval_table = pd.DataFrame([
            {
                "Model": "Random Forest",
                "Accuracy": agro_m["random_forest"]["accuracy"],
                "Precision (Weighted)": agro_m["random_forest"]["precision_weighted"],
                "Recall (Weighted)": agro_m["random_forest"]["recall_weighted"],
                "F1-Score (Weighted)": agro_m["random_forest"]["f1_weighted"],
            },
            {
                "Model": "XGBoost",
                "Accuracy": agro_m["xgboost"]["accuracy"],
                "Precision (Weighted)": agro_m["xgboost"]["precision_weighted"],
                "Recall (Weighted)": agro_m["xgboost"]["recall_weighted"],
                "F1-Score (Weighted)": agro_m["xgboost"]["f1_weighted"],
            },
        ])
        st.dataframe(eval_table, use_container_width=True, hide_index=True)

        cm_model = st.radio("Confusion Matrix Model", ["xgboost", "random_forest"], horizontal=True)
        cm = agro_m[cm_model]["confusion_matrix"]
        classes = [translate_crop(c, lang) for c in agro_m["classes"]]
        fig_cm = px.imshow(
            cm,
            x=classes,
            y=classes,
            color_continuous_scale="Greens",
            title=f"Confusion Matrix ({cm_model.replace('_', ' ').title()})",
            labels={"x": "Predicted", "y": "Actual"},
        )
        fig_cm.update_layout(height=760)
        st.plotly_chart(fig_cm, use_container_width=True)

        st.subheader("Market Price Forecasting Performance (Chronological Test Split)")
        m_c1, m_c2, m_c3 = st.columns(3)
        m_c1.metric("Cutoff Date", mkt_m["cutoff_date"])
        m_c2.metric("Mean Absolute Error (MAE)", f"₹{mkt_m['mae_inr']:,.2f}")
        m_c3.metric("Root Mean Squared Error (RMSE)", f"₹{mkt_m['rmse_inr']:,.2f}")

    with tab_data:
        d1, d2 = st.tabs(["Agronomic Soil & Weather Dataset", "AGMARKNET Market Dataset"])
        with d1:
            crop_filter = st.multiselect("Filter by Crop", sorted(agro_df["label"].unique()))
            view_agro = agro_df[agro_df["label"].isin(crop_filter)] if crop_filter else agro_df
            st.caption(f"Total rows: {len(view_agro)} ({agro_df['label'].nunique()} crops)")
            st.dataframe(view_agro.head(200), use_container_width=True, hide_index=True)
            st.download_button(
                "Download Agronomic CSV",
                data=agro_df.to_csv(index=False).encode("utf-8"),
                file_name="crop_recommendation.csv",
                mime="text/csv",
            )
        with d2:
            m_filter = st.multiselect("Filter by City / Market", sorted(market_df["market"].unique()))
            view_mkt = market_df[market_df["market"].isin(m_filter)] if m_filter else market_df
            st.caption(f"Total rows: {len(view_mkt)} ({market_df['market'].nunique()} cities)")
            st.dataframe(view_mkt.head(200), use_container_width=True, hide_index=True)
            st.download_button(
                "Download Market CSV",
                data=market_df.to_csv(index=False).encode("utf-8"),
                file_name="agmarknet_market_data.csv",
                mime="text/csv",
            )

    st.divider()
    st.caption(t("privacy_notice", lang))


if __name__ == "__main__":
    main()
