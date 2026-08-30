from transformers import pipeline
from config import HF_MODEL, MAX_SUMMARY_TOKENS

class HFSummarizer:
    def __init__(self, model_name: str = HF_MODEL):
        self.pipe = pipeline("summarization", model=model_name)

    def summarize(self, text: str, max_tokens: int = MAX_SUMMARY_TOKENS) -> str:
        # Chunk text if too long for the model; naive chunking here
        max_chars = 3000
        chunks = [text[i:i+max_chars] for i in range(0, len(text), max_chars)]
        pieces = []
        for ch in chunks:
            out = self.pipe(ch, max_length=256, min_length=64, do_sample=False)[0]["summary_text"]
            pieces.append(out)
        # Join and (optionally) re-summarize
        joined = "\n".join(pieces)
        if len(pieces) > 1:
            out = self.pipe(joined, max_length=256, min_length=64, do_sample=False)[0]["summary_text"]
            return out
        return joined
