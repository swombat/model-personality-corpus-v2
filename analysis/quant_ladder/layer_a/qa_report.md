# Layer A Phase 1 QA report

Date: 2026-11-29T16:28:33.137742+00:00

## Completion

- qwen3-6-35b-a3b: 4126/3826
- kimi-k2-6: 4091/3826
- glm-4-7: 4109/3826
- consensus records: 3826/3826
- missing eligible coder records: 10
- parse_clean=false records: 0
- empty raw_text records: 12326

## Manifest distribution

- conditions: {'CTRL1': 338, 'CTRL2': 316, 'CTRL3': 328, 'G1': 922, 'G2': 947, 'G3': 975}
- model families: {'Gemma': 913, 'Qwen': 2913}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 3107
- empty consensus with one-coder votes: 84
- empty consensus with zero eligible votes: 183
- eligible coder pool sizes: {3: 3826}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-im-s101-llamacpp-b12839-r9216db57_CTRL3_6 missing glm-4-7
- QL_exp-quant-qwen3-32b-q2-k-im-s101-llamacpp-b12839-r9216db57_G2_12 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-im-s101-llamacpp-b12839-r9216db57_G2_7 missing kimi-k2-6
- QL_exp-quant-qwen3-32b-q2-k-im-s101-llamacpp-b12839-r9216db57_G3_14 missing kimi-k2-6
- QL_exp-quant-qwen3-32b-q2-k-im-s101-llamacpp-b12839-r9216db57_G3_3 missing kimi-k2-6
- QL_exp-quant-qwen3-32b-q2-k-r1-s101-llamacpp-b12839-r9216db57_CTRL2_7 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_9 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_G1_8 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-8-27b-iq1-s-llamacpp-b12839-r37561816_G3_24 missing glm-4-7
