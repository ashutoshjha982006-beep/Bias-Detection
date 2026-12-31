# FramingLens Methodology & Architecture

## 1. End-to-End Pipeline
1. **Ingestion & Validation:** Secure async fetcher with SSRF guards, magic-byte image checks + EXIF stripping (`PNG`/`JPEG`/`WebP`), and `ffprobe`/`ffmpeg` validation with hard timeouts (max 5 min).
2. **Multimodal Extraction:** OpenCV + Tesseract word-box OCR, 64-bit `dHash` perceptual matching, `faster-whisper` (`int8`) transcription with silence/music hallucination guards, and scene-based frame sampling aligned by segment midpoint.
3. **Canonical Normalization:** All text, OCR, transcript, and vision-model observations normalize into `CanonicalEvidence` (`observation_not_conclusion` label on vision descriptions).
4. **Hybrid Retrieval & Verification:** BM25 + PostgreSQL FTS + `pgvector` RRF hybrid retrieval, NLI cross-encoder verification, and LLM-gated arbitration.

## 2. Five Framing Dimensions
- Lexical framing indicators (loaded language, attribution verbs, emotional density)
- Headline-vs-body NLI mismatch flagging
- Cross-source omission detection
- Nuanced framing comparison with strict sentence-level citation validation
- Cross-modal quote-vs-audio & caption-vs-claim wording comparison (with negation-flip XOR guard)

## 3. Independence-Adjusted Evidence Aggregation
Duplicate and syndicated wire articles are clustered via **Union-Find** so echoed copies do not inflate confidence. Each independent cluster contributes once, weighted by source role.

## 4. Validators & Guardrails
- **Strict Substring Provenance:** Extracted claims must match `verbatim_sentence` in the source.
- **Temporal Leakage Guard:** `as-of` mode filters out articles published after the cutoff timestamp.
- **Algorithmic Confidence:** Confidence and 90% CIs are computed via bootstrap resampling and signal metrics—never self-reported by an LLM.
