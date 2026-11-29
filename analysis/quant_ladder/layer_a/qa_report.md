# Layer A Phase 1 QA report

Date: 2026-11-29T02:13:35.555000+00:00

## Completion

- qwen3-6-35b-a3b: 2381/2382
- kimi-k2-6: 2342/2382
- glm-4-7: 2360/2382
- consensus records: 2382/2382
- missing eligible coder records: 63
- parse_clean=false records: 0
- empty raw_text records: 7083

## Manifest distribution

- conditions: {'CTRL1': 199, 'CTRL2': 200, 'CTRL3': 200, 'G1': 585, 'G2': 600, 'G3': 598}
- model families: {'Gemma': 1197, 'Qwen': 1185}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 1778
- empty consensus with one-coder votes: 60
- empty consensus with zero eligible votes: 231
- eligible coder pool sizes: {3: 2382}

## Missing eligible records (first 50)

- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_CTRL1_5 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_CTRL2_1 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_CTRL2_2 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_CTRL2_8 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_CTRL3_10 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_G1_5 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq1-s-llamacpp-b12839-r4d7ae498_G2_15 missing qwen3-6-35b-a3b
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL2_10 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL2_5 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL2_6 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL2_6 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL3_2 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL3_4 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL3_5 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL3_7 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL3_8 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_CTRL3_9 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_11 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_12 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_13 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_15 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_15 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_16 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_2 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_20 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_22 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_24 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_25 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_27 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_3 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_30 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_6 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G1_9 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_1 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_10 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_11 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_11 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_13 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_14 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_15 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_18 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_23 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_24 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_25 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_3 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_5 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_7 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_8 missing kimi-k2-6
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_8 missing glm-4-7
- QL_exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498_G2_9 missing glm-4-7
