from pathlib import Path

APP_TITLE = "AI Live Meeting Summarizer"
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "models"
VOSK_MODEL_DIR = MODELS_DIR / "vosk"
SESSIONS_DIR = BASE_DIR / "sessions"
SESSIONS_DIR.mkdir(exist_ok=True, parents=True)

SAMPLE_RATE = 16000
CHANNELS = 1
FRAME_SECONDS = 0.8  # duration per audio frame for STT

# Summarization
HF_MODEL = "sshleifer/distilbart-cnn-12-6"
MAX_SUMMARY_TOKENS = 512

# UI refresh
UI_REFRESH_MS = 300
