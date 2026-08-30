import json
from pathlib import Path
import numpy as np

try:
    from vosk import Model, KaldiRecognizer
except Exception:
    Model = None
    KaldiRecognizer = None

from .utils import ensure_int16
from config import VOSK_MODEL_DIR, SAMPLE_RATE

class VoskSTT:
    def __init__(self, model_dir: Path = VOSK_MODEL_DIR):
        if Model is None:
            raise RuntimeError("Vosk not available. Install `vosk` and its dependencies.")
        if not model_dir.exists():
            raise RuntimeError(f"Vosk model not found at {model_dir}. Download and place a model there.")
        self.model = Model(str(model_dir))
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)
        self.recognizer.SetWords(True)

    def accept_audio(self, chunk_f32: np.ndarray):
        pcm = ensure_int16(chunk_f32)
        ok = self.recognizer.AcceptWaveform(pcm)
        if ok:
            res = json.loads(self.recognizer.Result())
            return res.get("text", ""), True
        else:
            res = json.loads(self.recognizer.PartialResult())
            return res.get("partial", ""), False

    def finalize(self):
        res = json.loads(self.recognizer.FinalResult())
        return res.get("text", "")
