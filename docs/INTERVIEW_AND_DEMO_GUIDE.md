# Technical Interview & Demo Guide (20-Minute Mock)

## Core Talking Points (Person A)
1. **Why Hybrid RRF instead of dense-only?** Dense vectors miss exact acronyms/numbers; BM25/FTS catch lexical precision while RRF merges both ranks robustly.
2. **Why Union-Find for independence weighting?** Prevents 10 syndicated copies of one wire story from acting like 10 independent confirmations.
3. **Why algorithmic confidence + Cohen's Kappa?** Avoids trusting LLM self-reported confidence and corrects annotator agreement for random chance ($P_e$).
4. **How do you prevent hallucinations in multimodal inputs?** Magic-byte checks, `no_speech_prob` / `avg_logprob` Whisper guards, `observation_not_conclusion` labels, and strict verbatim substring provenance.

## 3 Demo Scenarios (< 5 Minutes Total)
1. **URL Investigation:** Show hybrid retrieval, independent source clustering, headline-vs-body check, and cited findings.
2. **Screenshot Investigation:** Upload an edited-headline screenshot; show OpenCV+Tesseract OCR word boxes, `dHash` match, and fuzzy+NLI edit flag.
3. **Video Investigation:** Show `ffprobe` validation, timestamped Whisper transcript (music-only guard), scene-sampled frames, and aligned claims (`#t=start-end&frame=i@ts`).
