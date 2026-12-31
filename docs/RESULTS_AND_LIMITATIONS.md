# Research Results & Limitations

## 1. What "Bias" Means in FramingLens
FramingLens does **not** assign a single political label or declare absolute truth. It measures **verifiable framing divergence**, omission patterns, lexical choices, and cross-modal wording shifts across independent coverage of the same canonical event.

## 2. Reference-Source & Small-Sample Caveats
- **Reference-Source Limits:** Curated source registries can still share upstream wire agencies (mitigated via Union-Find clustering, though heavy rewrites can occasionally bypass hash checks).
- **Small-Sample Caveats:** The reference evaluation dataset uses 30 events (15 double-annotated for Cohen's Kappa). Bootstrap confidence intervals reflect sampling variance and should widen on rarer topics.

## 3. Concrete Failure Examples (from Day 14)
- **Syndication Leak (`F01`, `ev-003`):** Wire rewrite bypassed exact hash match, inflating entailment.
- **Sarcasm Framing (`F02`, `ev-007`):** Lexical indicator missed ironic praise (`contradiction` predicted as `entailment`).
- **OCR Font Noise (`F03`, `ev-011`):** Low-contrast screenshot dropped a negation word.
- **Whisper Music Bleed (`F04`, `ev-012`):** Background jingle produced borderline `avg_logprob`.
- **Temporal Timezone (`F05`, `ev-014`):** Missing TZ offset skewed `as-of` boundary by 5.5 hours.
