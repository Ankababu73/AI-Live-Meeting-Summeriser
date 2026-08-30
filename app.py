import time
import threading
from pathlib import Path

import streamlit as st
import numpy as np

from config import APP_TITLE, SESSIONS_DIR, VOSK_MODEL_DIR, UI_REFRESH_MS, SAMPLE_RATE, FRAME_SECONDS
from stt.audio_capture import AudioCapture
from stt.vosk_engine import VoskSTT
from diarization.pyannote_engine import DiarizationEngine
from summarization.hf_summarizer import HFSummarizer
from summarization.prompts import build_prompt
from utils.export_md import export_markdown
from utils.export_pdf import export_pdf
from utils.emailer import send_email
from utils.storage import session_dir

st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title(APP_TITLE)

if "state" not in st.session_state:
    st.session_state.state = "IDLE"
    st.session_state.live_text = ""
    st.session_state.frames = []
    st.session_state.session_path = None

status = st.empty()
live_col, out_col = st.columns([1,1])

def set_status(msg): status.info(msg)

def run_live_stt():
    ac = AudioCapture(FRAME_SECONDS)
    st.session_state.ac = ac
    st.session_state.frames = []

    st.session_state.stt = VoskSTT(VOSK_MODEL_DIR)

    ac.start()
    st.session_state.state = "RECORDING"
    set_status("🎙️ Recording… (live STT running)")

    try:
        while st.session_state.state == "RECORDING":
            chunk = ac.read(timeout=0.5)
            if chunk is None:
                continue
            st.session_state.frames.append(chunk)
            text, is_final = st.session_state.stt.accept_audio(chunk)
            if text:
                if is_final:
                    st.session_state.live_text = (st.session_state.live_text + " " + text).strip()
            time.sleep(0.01)
    finally:
        ac.stop()

def stop_and_process():
    set_status("⏳ Processing (saving audio → diarization → summary)…")
    sess = session_dir(SESSIONS_DIR)
    st.session_state.session_path = sess

    # Save WAV using soundfile
    import soundfile as sf
    import numpy as np
    frames = st.session_state.frames
    audio = np.concatenate(frames, axis=0) if frames else np.array([], dtype=np.float32)
    wav_path = sess / "audio.wav"
    sf.write(wav_path, audio, SAMPLE_RATE, subtype='PCM_16')

    # Finalize STT
    final_tail = st.session_state.stt.finalize()
    if final_tail:
        st.session_state.live_text = (st.session_state.live_text + " " + final_tail).strip()

    # Diarization
    diar = DiarizationEngine()
    turns = diar.run(wav_path)

    # Build simple speaker-tagged transcript (placeholder alignment)
    if len(turns) == 1 and turns[0].end == -1.0:
        diar_text = f"[{turns[0].speaker}]: {st.session_state.live_text}".strip()
    else:
        # Proper alignment to timestamps omitted in starter
        diar_text = st.session_state.live_text

    # Summarize
    summarizer = HFSummarizer()
    prompt = build_prompt(diar_text)
    summary = summarizer.summarize(prompt)

    # Save artifacts
    (sess / "diarized.txt").write_text(diar_text, encoding="utf-8")
    (sess / "summary.md").write_text(summary, encoding="utf-8")

    st.session_state.diar_text = diar_text
    st.session_state.summary = summary
    st.session_state.state = "READY"
    set_status("✅ Ready")

col1, col2, col3 = st.columns(3)
with col1:
    if st.session_state.state in ["IDLE", "READY"]:
        if st.button("Start"):
            threading.Thread(target=run_live_stt, daemon=True).start()
with col2:
    if st.session_state.state == "RECORDING":
        if st.button("Stop"):
            st.session_state.state = "PROCESSING"
            threading.Thread(target=stop_and_process, daemon=True).start()
with col3:
    if st.session_state.state == "READY":
        if st.button("Reset"):
            st.session_state.state = "IDLE"
            st.session_state.live_text = ""
            st.session_state.frames = []
            st.session_state.diar_text = ""
            st.session_state.summary = ""
            set_status("Reset.")

with live_col:
    st.subheader("Live Transcript")
    st.write(st.session_state.live_text)
with out_col:
    st.subheader("Output")
    if st.session_state.state == "READY":
        tabs = st.tabs(["Diarized Transcript", "Summary", "Export / Email"])
        with tabs[0]:
            st.code(getattr(st.session_state, "diar_text", "") or "(empty)")
        with tabs[1]:
            st.markdown(getattr(st.session_state, "summary", "") or "(empty)")
        with tabs[2]:
            sess = st.session_state.session_path or SESSIONS_DIR
            md_path = sess / "summary.md"
            pdf_path = sess / "summary.pdf"
            if st.button("Export Markdown (.md)"):
                export_markdown(getattr(st.session_state, "summary", ""), md_path)
                st.success(f"Saved: {md_path}")
            if st.button("Export PDF (.pdf)"):
                export_pdf(getattr(st.session_state, "summary", ""), pdf_path, title="Meeting Summary")
                st.success(f"Saved: {pdf_path}")
            if st.button("Send Email"):
                ok, msg = send_email("Meeting Summary", f"<pre>{getattr(st.session_state, 'summary', '')}</pre>")
                if ok:
                    st.success("Email sent")
                else:
                    st.error(f"Email failed: {msg}")
