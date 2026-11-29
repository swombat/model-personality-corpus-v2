# Layer A Phase 1 QA report

Date: 2026-11-29T23:39:55.727221+00:00

## Completion

- qwen3-6-35b-a3b: 6682/6379
- kimi-k2-6: 6647/6379
- glm-4-7: 6664/6379
- consensus records: 6379/6379
- missing eligible coder records: 2
- parse_clean=false records: 0
- empty raw_text records: 19993

## Manifest distribution

- conditions: {'CTRL1': 558, 'CTRL2': 526, 'CTRL3': 540, 'G1': 1548, 'G2': 1576, 'G3': 1631}
- model families: {'Gemma': 2506, 'Qwen': 3873}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 5244
- empty consensus with one-coder votes: 245
- empty consensus with zero eligible votes: 367
- eligible coder pool sizes: {3: 6379}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-r1-s101-llamacpp-b12839-r9216db57_CTRL2_7 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
