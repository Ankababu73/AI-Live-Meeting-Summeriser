from dataclasses import dataclass
from typing import List
from pathlib import Path

# Optional import: pyannote.audio
try:
    from pyannote.audio import Pipeline  # type: ignore
except Exception:
    Pipeline = None

@dataclass
class SpeakerTurn:
    speaker: str
    start: float
    end: float
    text: str = ""

class DiarizationEngine:
    '''Batch diarization on a WAV file. If pyannote is unavailable, returns a single-speaker turn.'''
    def __init__(self, model_name: str = "pyannote/speaker-diarization"):
        self.model_name = model_name
        self.pipeline = None
        if Pipeline is not None:
            try:
                self.pipeline = Pipeline.from_pretrained(self.model_name)
            except Exception:
                self.pipeline = None

    def run(self, wav_path: Path) -> List[SpeakerTurn]:
        if self.pipeline is None:
            # Fallback: single speaker covering the entire file
            return [SpeakerTurn("Speaker 1", 0.0, -1.0, "")]

        diarization = self.pipeline(wav_path)
        turns: List[SpeakerTurn] = []
        spk_map = {}
        idx = 1
        for segment, _, speaker in diarization.itertracks(yield_label=True):
            if speaker not in spk_map:
                spk_map[speaker] = f"Speaker {idx}"
                idx += 1
            turns.append(SpeakerTurn(spk_map[speaker], float(segment.start), float(segment.end), ""))
        return turns
