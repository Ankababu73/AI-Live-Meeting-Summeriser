import queue
import threading
import sounddevice as sd
import numpy as np
from .utils import ensure_int16
from config import SAMPLE_RATE, CHANNELS

class AudioCapture:
    def __init__(self, frame_seconds: float = 0.8):
        self.frame_samples = int(frame_seconds * SAMPLE_RATE)
        self.q = queue.Queue()
        self.stream = None
        self.running = threading.Event()
        self.running.clear()

    def _callback(self, indata, frames, time, status):
        if status:
            # You could log status to a file
            pass
        mono = indata[:, 0] if indata.ndim > 1 else indata
        self.q.put(mono.copy())

    def start(self):
        if self.running.is_set():
            return
        self.running.set()
        self.stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
            callback=self._callback,
            blocksize=self.frame_samples,
        )
        self.stream.start()

    def read(self, timeout=1.0):
        try:
            return self.q.get(timeout=timeout)
        except queue.Empty:
            return None

    def stop(self):
        self.running.clear()
        try:
            if self.stream is not None:
                self.stream.stop()
                self.stream.close()
        finally:
            self.stream = None

    def drain(self):
        # Pull remaining frames from queue
        chunks = []
        while not self.q.empty():
            chunks.append(self.q.get())
        if not chunks:
            return np.array([], dtype=np.float32)
        return np.concatenate(chunks, axis=0)
