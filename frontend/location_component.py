"""One-tap, voice-guided live GPS location component designed for low-literacy farmers.

Uses Streamlit's `st.components.v2.component` (runs directly in the page DOM so browser
`navigator.geolocation` works natively with no iframe permission blocks and no full-page
reloads that would reset login state).
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from backend.i18n import t, translate_market
from backend.location import CITY_COORDINATES

_LOCATOR_HTML = """
<div class="loc-card">
  <div class="loc-header">
    <div class="loc-title-wrap">
      <div class="loc-icon-circle" aria-hidden="true">📍</div>
      <div>
        <div class="loc-title" id="locTitle"></div>
        <div class="loc-hint" id="locHint"></div>
      </div>
    </div>
    <span class="loc-privacy-pill" id="locPrivacy"></span>
  </div>

  <div class="loc-actions">
    <button type="button" class="btn-gps" id="btnDetect">
      <span class="btn-emoji" aria-hidden="true">📡</span>
      <span id="btnDetectText"></span>
    </button>
    <button type="button" class="btn-speak" id="btnSpeak">
      <span class="btn-emoji" aria-hidden="true">🔊</span>
      <span id="btnSpeakText"></span>
    </button>
  </div>

  <div class="loc-status" id="locStatus" role="status" aria-live="polite"></div>
</div>
"""

_LOCATOR_CSS = """
.loc-card {
  font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  border: 2px solid #81c784;
  background: linear-gradient(135deg, #f1f8e9 0%, #e8f5e9 100%);
  border-radius: 16px;
  padding: 16px 18px;
  color: #1b5e20;
  margin-bottom: 6px;
  box-shadow: 0 2px 8px rgba(46, 125, 50, 0.10);
}
.loc-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
}
.loc-title-wrap {
  display: flex;
  align-items: center;
  gap: 12px;
}
.loc-icon-circle {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: #ffffff;
  border: 2px solid #66bb6a;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  flex-shrink: 0;
}
.loc-title {
  font-size: 18px;
  font-weight: 800;
  line-height: 1.25;
  color: #1b5e20;
}
.loc-hint {
  font-size: 14px;
  color: #2e7d32;
  margin-top: 2px;
}
.loc-privacy-pill {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  background: #ffffff;
  border: 1px solid #a5d6a7;
  color: #2e7d32;
  font-weight: 600;
}
.loc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: stretch;
}
.btn-gps, .btn-speak {
  border: none;
  border-radius: 12px;
  padding: 14px 20px;
  min-height: 54px;
  font-size: 16px;
  font-weight: 700;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  transition: transform 0.08s ease, opacity 0.15s ease;
}
.btn-gps:active, .btn-speak:active { transform: scale(0.98); }
.btn-gps:disabled { opacity: 0.72; cursor: wait; }
.btn-gps {
  background: #2e7d32;
  color: #ffffff;
  flex: 2 1 240px;
  box-shadow: 0 3px 6px rgba(27, 94, 32, 0.25);
}
.btn-gps:hover { background: #1b5e20; }
.btn-speak {
  background: #1565c0;
  color: #ffffff;
  flex: 1 1 160px;
  box-shadow: 0 3px 6px rgba(21, 101, 192, 0.22);
}
.btn-speak:hover { background: #0d47a1; }
.btn-emoji { font-size: 20px; line-height: 1; }
.loc-status {
  display: none;
  margin-top: 12px;
  border-radius: 10px;
  padding: 10px 14px;
  font-size: 14px;
  font-weight: 600;
  line-height: 1.4;
}
.loc-status.ok {
  display: block;
  background: #ffffff;
  border: 1.5px solid #43a047;
  color: #1b5e20;
}
.loc-status.err {
  display: block;
  background: #fff3e0;
  border: 1.5px solid #fb8c00;
  color: #e65100;
}
.loc-status.busy {
  display: block;
  background: #e3f2fd;
  border: 1.5px solid #42a5f5;
  color: #0d47a1;
}
"""

_LOCATOR_JS = """
export default function(component) {
  const { data, setTriggerValue, parentElement } = component;
  const cfg = data || {};
  const root = parentElement;

  const titleEl = root.querySelector("#locTitle");
  const hintEl = root.querySelector("#locHint");
  const privacyEl = root.querySelector("#locPrivacy");
  const btnDetect = root.querySelector("#btnDetect");
  const btnDetectText = root.querySelector("#btnDetectText");
  const btnSpeak = root.querySelector("#btnSpeak");
  const btnSpeakText = root.querySelector("#btnSpeakText");
  const statusEl = root.querySelector("#locStatus");

  titleEl.textContent = cfg.title || "Easy Live Location";
  hintEl.textContent = cfg.hint || "";
  privacyEl.textContent = cfg.privacy || "";
  btnDetectText.textContent = cfg.btnDetect || "Find My Live Location";
  btnSpeakText.textContent = cfg.btnSpeak || "Listen Guide";

  const locale = cfg.locale || "en-IN";
  const cities = cfg.cities || [];

  function speakText(text) {
    if (!text || !("speechSynthesis" in window)) return;
    try {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = locale;
      utter.rate = cfg.speechRate || 0.95;
      const voices = window.speechSynthesis.getVoices();
      const prefix = locale.split("-")[0].toLowerCase();
      const best =
        voices.find((v) => v.lang.toLowerCase() === locale.toLowerCase()) ||
        voices.find((v) => v.lang.toLowerCase().startsWith(prefix)) ||
        voices.find((v) => v.lang.toLowerCase().startsWith("en-in"));
      if (best) utter.voice = best;
      window.speechSynthesis.speak(utter);
    } catch (_err) {
      // Ignore speech synthesis errors on restricted devices
    }
  }

  function showStatus(mode, text) {
    statusEl.className = "loc-status " + mode;
    statusEl.textContent = text;
  }

  function haversineKm(lat1, lon1, lat2, lon2) {
    const toRad = (deg) => (deg * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a =
      Math.sin(dLat / 2) ** 2 +
      Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
    return 6371.0088 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(Math.max(0, 1 - a)));
  }

  function findNearest(lat, lon) {
    let best = null;
    for (const c of cities) {
      const dist = haversineKm(lat, lon, c.lat, c.lon);
      if (!best || dist < best.dist) {
        best = { ...c, dist };
      }
    }
    return best;
  }

  if (cfg.lastStatusText) {
    showStatus("ok", cfg.lastStatusText);
  }

  btnSpeak.onclick = () => {
    speakText(cfg.guideVoiceText || cfg.hint || "");
  };

  btnDetect.onclick = () => {
    if (!("geolocation" in navigator)) {
      const msg = cfg.errUnsupported || "GPS is not supported in this browser.";
      showStatus("err", "⚠️ " + msg);
      speakText(msg);
      return;
    }

    btnDetect.disabled = true;
    btnDetectText.textContent = cfg.btnDetecting || "Finding your location...";
    showStatus("busy", "📡 " + (cfg.btnDetecting || "Finding your location..."));
    speakText(cfg.btnDetecting || "Finding your location, please wait.");

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        btnDetect.disabled = false;
        btnDetectText.textContent = cfg.btnDetect || "Find My Live Location";

        const lat = pos.coords.latitude;
        const lon = pos.coords.longitude;
        const accuracy = Math.round(pos.coords.accuracy || 0);
        const nearest = findNearest(lat, lon);

        if (nearest) {
          const distRounded = Math.round(nearest.dist);
          const foundText =
            (cfg.statusFound || "Nearest Mandi") +
            ": " +
            nearest.label +
            " (~" +
            distRounded +
            " " +
            (cfg.distUnit || "km away") +
            ")";
          showStatus("ok", "✅ " + foundText);

          const spoken = (cfg.foundSpeechTemplate || "")
            .replace("{city}", nearest.label)
            .replace("{dist}", String(distRounded));
          speakText(spoken || foundText);
        }

        setTriggerValue("location", {
          lat: lat,
          lon: lon,
          accuracy: accuracy,
          ts: Date.now(),
        });
      },
      (err) => {
        btnDetect.disabled = false;
        btnDetectText.textContent = cfg.btnDetect || "Find My Live Location";

        let msg = cfg.errUnavailable || "GPS unavailable.";
        if (err && err.code === 1) msg = cfg.errDenied || msg;
        else if (err && err.code === 3) msg = cfg.errTimeout || msg;

        showStatus("err", "⚠️ " + msg);
        speakText(msg);
      },
      {
        enableHighAccuracy: true,
        timeout: 12000,
        maximumAge: 60000,
      }
    );
  };
}
"""

# Register once at import time as recommended by Streamlit components.v2 docs
_LIVE_LOCATOR_COMPONENT = st.components.v2.component(
    "agrosmart_live_gps_locator",
    html=_LOCATOR_HTML,
    css=_LOCATOR_CSS,
    js=_LOCATOR_JS,
)

_LANG_LOCALE_MAP = {
    "en": "en-IN",
    "kn": "kn-IN",
    "hi": "hi-IN",
}


def _found_speech_template(lang: str) -> str:
    if lang == "kn":
        return "ನಿಮ್ಮ ಹತ್ತಿರದ ಮಂಡಿ {city}, ಸುಮಾರು {dist} ಕಿಲೋಮೀಟರ್ ದೂರದಲ್ಲಿದೆ. ಶಿಫಾರಸುಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತಿದೆ."
    if lang == "hi":
        return "आपकी सबसे नज़दीकी मंडी {city} है, लगभग {dist} किलोमीटर दूर। फसल अनुशंसाएँ अपडेट की जा रही हैं।"
    return "Your nearest mandi is {city}, about {dist} kilometers away. Updating your crop recommendations."


def render_live_location_widget(
    lang: str = "en",
    last_location_info: dict[str, Any] | None = None,
    speech_rate: float = 0.95,
) -> dict[str, Any] | None:
    """Render the farmer-friendly live GPS locator and return any new trigger payload."""
    cities_payload = [
        {
            "id": city,
            "label": translate_market(city, lang),
            "lat": coords[0],
            "lon": coords[1],
        }
        for city, coords in CITY_COORDINATES.items()
    ]

    last_status_text = ""
    guide_voice_text = t("loc_card_hint", lang)
    if last_location_info:
        city_label = translate_market(last_location_info["city"], lang)
        dist_km = round(float(last_location_info["distance_km"]))
        last_status_text = (
            f"✅ {t('loc_status_found', lang)}: {city_label} "
            f"(~{dist_km} {t('loc_distance_unit', lang)})"
        )
        guide_voice_text = (
            _found_speech_template(lang)
            .replace("{city}", city_label)
            .replace("{dist}", str(dist_km))
        )

    result = _LIVE_LOCATOR_COMPONENT(
        key="live_gps_locator",
        data={
            "title": t("loc_card_title", lang),
            "hint": t("loc_card_hint", lang),
            "privacy": f"🔒 {t('loc_privacy_note', lang)}",
            "btnDetect": t("loc_btn_detect", lang),
            "btnDetecting": t("loc_btn_detecting", lang),
            "btnSpeak": t("loc_btn_speak", lang),
            "statusFound": t("loc_status_found", lang),
            "distUnit": t("loc_distance_unit", lang),
            "errDenied": t("loc_err_denied", lang),
            "errUnavailable": t("loc_err_unavailable", lang),
            "errTimeout": t("loc_err_timeout", lang),
            "errUnsupported": t("loc_err_unsupported", lang),
            "guideVoiceText": guide_voice_text,
            "foundSpeechTemplate": _found_speech_template(lang),
            "lastStatusText": last_status_text,
            "locale": _LANG_LOCALE_MAP.get(lang, "en-IN"),
            "speechRate": float(speech_rate),
            "cities": cities_payload,
        },
        on_location_change=lambda: None,
    )

    loc_val = result.get("location") if result is not None else None
    if isinstance(loc_val, dict) and "lat" in loc_val and "lon" in loc_val:
        return loc_val
    return None
