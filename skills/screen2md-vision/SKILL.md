---
name: screen2md-vision
description: Extract scrolling subtitles and on-screen text from a recording or screenshots directly using multimodal vision, without conventional OCR. Use for Screen2MD, screen transcript extraction, or explicit direct-vision benchmark.
---
# Screen2MD Vision

## Shared workflow
1. Accept a user-provided recording or ordered screenshots; identify the subtitle panel, source title, and program timestamps (not recording timestamps). If already given cropped screenshots, skip video preparation.
2. For video, sample stable frames initially at 2 fps, increasing for fast scroll. Crop unrelated UI, stitch overlapping text using image alignment and deduplicate only confirmed overlap. Retain source coordinates and frame timestamps. Divide into readable ordered batches (3–6 images); do not downscale small text.
3. Read each cropped image directly with the multimodal model. Do not invoke conventional OCR, inspect previous OCR text, or reinterpret words from outside knowledge. Reinspect only ambiguous regions at native or enlarged resolution; write the result once per batch.
4. Preserve exact visible words, repetitions, names, numbers, and code-switching. Do not polish or fill unseen text. Use [待核] for ambiguous text and [缺失] for missing spans. Confirm order, overlap boundaries and coverage, not just first/last timestamps.
5. Save each batch with stable IDs and checkpoint manifest before proceeding. On timeout, resume the last saved batch, reduce batch size, preserve uncertainty. Report progress at 5–10-minute intervals during long operations; do not imply background operation after the turn ends.
6. Merge to UTF-8 Markdown, including source, coverage, verification status and available speaker/time headings. Save to requested destination and verify upload; if incomplete, clearly label partial. Never overwrite an original without authorization.

## Benchmark mode
When requested to benchmark, start a wall clock before reading this skill; record each phase separately, number/dimensions of input images, skill and prompt characters, intermediate input/output characters, output text, and actual token usage only if reported by the runtime. If unavailable, report token proxies, not fabricated billing. For fixed crops, return exact body text keyed by sample ID, no headers or extra prose; preserve line breaks if practical. Save result and elapsed time. Use the identical inputs and reference for both routes, ideally isolated runs.
