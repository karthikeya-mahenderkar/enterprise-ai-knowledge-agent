# Evaluation Report

## Retrieval Precision@k

Track whether the expected source document appears in the top retrieved chunks.

## Citation Coverage

Track whether final answers cite retrieved source chunks.

## Groundedness Check

Flag answers that make claims without citations or without sufficient evidence.

## Latency

Record API latency from `/ask`, `/summarize`, `/compare`, and `/decision-brief`.

## Failure Cases

Document cases where retrieval returns irrelevant evidence, Gemini refuses, quota is exceeded, or answers are under-cited.
