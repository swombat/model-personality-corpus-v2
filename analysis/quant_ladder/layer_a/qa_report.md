# Layer A Phase 1 QA report

Date: 2026-11-30T12:19:19.798989+00:00

## Completion

- qwen3-6-35b-a3b: 8002/7699
- kimi-k2-6: 7967/7699
- glm-4-7: 7984/7699
- consensus records: 7699/7699
- missing eligible coder records: 2
- parse_clean=false records: 0
- empty raw_text records: 23953

## Manifest distribution

- conditions: {'CTRL1': 668, 'CTRL2': 636, 'CTRL3': 650, 'G1': 1878, 'G2': 1906, 'G3': 1961}
- model families: {'Gemma': 3346, 'Qwen': 4353}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 6355
- empty consensus with one-coder votes: 289
- empty consensus with zero eligible votes: 428
- eligible coder pool sizes: {3: 7699}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-r1-s101-llamacpp-b12839-r9216db57_CTRL2_7 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
