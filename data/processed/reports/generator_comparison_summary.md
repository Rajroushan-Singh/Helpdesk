# NeuraDesk Generator Comparison

## Dataset

- Answer cases: 35
- Generators: Groq baseline and DSPy
- Both generators receive the same retrieved context per case.

## Automatic Results

| Metric | Groq | DSPy |
|---|---:|---:|
| Successful answers | 33 | 34 |
| Empty answers | 2 | 1 |
| Success rate (%) | 94.29 | 97.14 |
| Average latency (seconds) | 8.063 | 26.189 |
| Median latency (seconds) | 8.073 | 11.945 |

## Manually Evaluated Quality

| Metric | Groq | DSPy |
|---|---:|---:|
| Faithfulness (%) | 66.67 | 100.0 |
| Completeness (%) | 66.67 | 100.0 |
| Unsupported claim rate (%) | 33.33 | 0.0 |
| Abstention accuracy (%) | 100.0 | 100.0 |

## Retrieval Context

- Expected-document Recall@5: 81.82%
- Cases retrieving all expected documents: 28/35

## Paired Latency

Cases with two successful answers: 33
DSPy latency change: 219.7%

Note: Positive DSPy latency change means DSPy was slower. Quality scores are calculated only from manually entered labels. Null values mean no labels were available.