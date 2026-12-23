"""Browser Web Speech API component for AI Voice Output (TTS) and Voice Input (STT)."""

from __future__ import annotations

import json

import streamlit.components.v1 as components

LANG_LOCALE_MAP: dict[str, str] = {
    "en": "en-IN",
    "kn": "kn-IN",
    "hi": "hi-IN",
}


def render_ai_voice_widget(
    spoken_text: str,
    lang: str = "en",
    auto_speak: bool = False,
    speech_rate: float = 1.0,
    title: str = "AI Voice Assistant",
) -> None:
    """Render an interactive Text-to-Speech + Speech-to-Text widget inside Streamlit."""
    locale = LANG_LOCALE_MAP.get(lang, "en-IN")
    safe_text = json.dumps(spoken_text)
    safe_locale = json.dumps(locale)
    safe_title = json.dumps(title)
    safe_auto = "true" if auto_speak else "false"

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        * {{ box-sizing: border-box; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }}
        body {{ margin: 0; padding: 4px 0; background: transparent; }}
        .voice-card {{
          border: 1px solid #c8e6c9;
          background: linear-gradient(135deg, #f1f8e9 0%, #e8f5e9 100%);
          border-radius: 12px;
          padding: 14px 16px;
          color: #1b5e20;
        }}
        .voice-header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          flex-wrap: wrap;
          gap: 8px;
          margin-bottom: 10px;
        }}
        .voice-title {{
          font-weight: 700;
          font-size: 15px;
          display: flex;
          align-items: center;
          gap: 6px;
        }}
        .status-pill {{
          font-size: 12px;
          padding: 3px 10px;
          border-radius: 999px;
          background: #ffffff;
          border: 1px solid #a5d6a7;
          color: #2e7d32;
          font-weight: 600;
        }}
        .controls {{
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          align-items: center;
          margin-bottom: 10px;
        }}
        button {{
          border: none;
          border-radius: 8px;
          padding: 8px 14px;
          font-size: 13px;
          font-weight: 600;
          cursor: pointer;
          transition: opacity 0.15s ease;
        }}
        button:hover {{ opacity: 0.9; }}
        .btn-play {{ background: #2e7d32; color: #ffffff; }}
        .btn-stop {{ background: #c62828; color: #ffffff; }}
        .btn-mic {{ background: #1565c0; color: #ffffff; }}
        select {{
          border: 1px solid #a5d6a7;
          border-radius: 8px;
          padding: 7px 10px;
          font-size: 12px;
          background: #ffffff;
          color: #1b5e20;
          max-width: 240px;
        }}
        .script-box {{
          background: #ffffff;
          border: 1px solid #dcedc8;
          border-radius: 8px;
          padding: 10px 12px;
          font-size: 13px;
          line-height: 1.45;
          color: #263238;
        }}
        .mic-output {{
          margin-top: 8px;
          font-size: 12px;
          color: #0d47a1;
          background: #e3f2fd;
          border-radius: 6px;
          padding: 6px 10px;
          display: none;
        }}
      </style>
    </head>
    <body>
      <div class="voice-card">
        <div class="voice-header">
          <div class="voice-title">🎙️ <span id="titleSpan"></span></div>
          <span class="status-pill" id="statusPill">Ready</span>
        </div>

        <div class="controls">
          <button class="btn-play" onclick="speakSummary()">🔊 Speak Recommendation</button>
          <button class="btn-stop" onclick="stopSpeaking()">⏹ Stop</button>
          <button class="btn-mic" onclick="startListening()">🎤 Voice Search / City</button>
          <select id="voiceSelect" title="Select browser voice"></select>
        </div>

        <div class="script-box" id="scriptBox"></div>
        <div class="mic-output" id="micOutput"></div>
      </div>

      <script>
        const spokenText = {safe_text};
        const targetLocale = {safe_locale};
        const autoSpeak = {safe_auto};
        const speechRate = {speech_rate:.2f};

        document.getElementById("titleSpan").textContent = {safe_title};
        document.getElementById("scriptBox").textContent = spokenText;

        const statusPill = document.getElementById("statusPill");
        const voiceSelect = document.getElementById("voiceSelect");
        const micOutput = document.getElementById("micOutput");
        let availableVoices = [];

        function loadVoices() {{
          if (!("speechSynthesis" in window)) {{
            statusPill.textContent = "TTS unsupported in this browser";
            return;
          }}
          availableVoices = window.speechSynthesis.getVoices();
          voiceSelect.innerHTML = "";
          if (!availableVoices.length) return;

          const langPrefix = targetLocale.split("-")[0];
          let bestIndex = 0;
          let bestScore = -1;

          availableVoices.forEach((v, idx) => {{
            const opt = document.createElement("option");
            opt.value = idx;
            opt.textContent = `${{v.name}} (${{v.lang}})`;
            voiceSelect.appendChild(opt);

            let score = 0;
            if (v.lang.toLowerCase() === targetLocale.toLowerCase()) score = 3;
            else if (v.lang.toLowerCase().startsWith(langPrefix)) score = 2;
            else if (v.lang.toLowerCase().startsWith("en-in")) score = 1;
            if (score > bestScore) {{
              bestScore = score;
              bestIndex = idx;
            }}
          }});
          voiceSelect.value = bestIndex;
        }}

        if ("speechSynthesis" in window) {{
          loadVoices();
          window.speechSynthesis.onvoiceschanged = loadVoices;
        }}

        function speakSummary() {{
          if (!("speechSynthesis" in window)) {{
            statusPill.textContent = "Browser speech synthesis not supported";
            return;
          }}
          window.speechSynthesis.cancel();
          const utter = new SpeechSynthesisUtterance(spokenText);
          utter.lang = targetLocale;
          utter.rate = speechRate;

          if (availableVoices.length && voiceSelect.value !== "") {{
            const chosen = availableVoices[parseInt(voiceSelect.value, 10)];
            if (chosen) utter.voice = chosen;
          }}

          utter.onstart = () => {{ statusPill.textContent = "🔊 Speaking (" + targetLocale + ")"; }};
          utter.onend = () => {{ statusPill.textContent = "Finished"; }};
          utter.onerror = (e) => {{ statusPill.textContent = "Voice error: " + (e.error || "unavailable"); }};
          window.speechSynthesis.speak(utter);
        }}

        function stopSpeaking() {{
          if ("speechSynthesis" in window) {{
            window.speechSynthesis.cancel();
            statusPill.textContent = "Stopped";
          }}
        }}

        function startListening() {{
          const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
          if (!SpeechRec) {{
            micOutput.style.display = "block";
            micOutput.textContent = "Speech recognition requires Chrome or Edge.";
            return;
          }}
          const rec = new SpeechRec();
          rec.lang = targetLocale;
          rec.interimResults = false;
          rec.maxAlternatives = 1;
          statusPill.textContent = "🎤 Listening...";
          rec.onresult = (event) => {{
            const transcript = event.results[0][0].transcript;
            micOutput.style.display = "block";
            micOutput.textContent = 'Heard: "' + transcript + '" — paste or type this in the Voice Command box below to apply.';
            statusPill.textContent = "Captured voice input";
          }};
          rec.onerror = (event) => {{
            micOutput.style.display = "block";
            micOutput.textContent = "Microphone error: " + event.error;
            statusPill.textContent = "Mic error";
          }};
          rec.start();
        }}

        if (autoSpeak && spokenText.length > 0) {{
          setTimeout(speakSummary, 350);
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=205)
