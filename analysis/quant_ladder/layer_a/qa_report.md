# Layer A Phase 1 QA report

Date: 2026-11-30T22:02:34.162595+00:00

## Completion

- qwen3-6-35b-a3b: 8554/8251
- kimi-k2-6: 8519/8251
- glm-4-7: 8536/8251
- consensus records: 8251/8251
- missing eligible coder records: 2
- parse_clean=false records: 0
- empty raw_text records: 25609

## Manifest distribution

- conditions: {'CTRL1': 713, 'CTRL2': 683, 'CTRL3': 696, 'G1': 2016, 'G2': 2051, 'G3': 2092}
- model families: {'Gemma': 3346, 'Qwen': 4905}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 6867
- empty consensus with one-coder votes: 308
- empty consensus with zero eligible votes: 432
- eligible coder pool sizes: {3: 8251}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-r1-s101-llamacpp-b12839-r9216db57_CTRL2_7 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
