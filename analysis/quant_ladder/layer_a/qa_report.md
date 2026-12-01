# Layer A Phase 1 QA report

Date: 2026-12-01T02:35:19.641741+00:00

## Completion

- qwen3-6-35b-a3b: 9274/8971
- kimi-k2-6: 9236/8971
- glm-4-7: 9256/8971
- consensus records: 8971/8971
- missing eligible coder records: 5
- parse_clean=false records: 0
- empty raw_text records: 27766

## Manifest distribution

- conditions: {'CTRL1': 773, 'CTRL2': 743, 'CTRL3': 756, 'G1': 2196, 'G2': 2231, 'G3': 2272}
- model families: {'Gemma': 4066, 'Qwen': 4905}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 7485
- empty consensus with one-coder votes: 309
- empty consensus with zero eligible votes: 432
- eligible coder pool sizes: {3: 8971}

## Missing eligible records (first 50)

- QL_exp-quant-gemma-4-26b-a4b-bf16-r1-v2-s101-llamacpp-b12839-r4d7ae498_G1_8 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-bf16-r2-v2-s202-llamacpp-b12839-r4d7ae498_G3_19 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-q4-k-m-r4-v2-s404-llamacpp-b12839-r4d7ae498_CTRL1_8 missing qwen3-6-35b-a3b
- QL_exp-quant-gemma-4-26b-a4b-q5-k-m-r4-v2-s404-llamacpp-b12839-r4d7ae498_G2_9 missing kimi-k2-6
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
