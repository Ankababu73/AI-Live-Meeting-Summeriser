import numpy as np

def ensure_int16(x: np.ndarray) -> bytes:
    if x.dtype != np.float32:
        x = x.astype(np.float32)
    x = np.clip(x, -1.0, 1.0)
    x_i16 = (x * 32767.0).astype(np.int16)
    return x_i16.tobytes()
