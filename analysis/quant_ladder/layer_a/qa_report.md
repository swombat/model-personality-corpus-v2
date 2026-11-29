# Layer A Phase 1 QA report

Date: 2026-11-29T19:36:01.307374+00:00

## Completion

- qwen3-6-35b-a3b: 5726/5425
- kimi-k2-6: 5693/5425
- glm-4-7: 5710/5425
- consensus records: 5425/5425
- missing eligible coder records: 4
- parse_clean=false records: 0
- empty raw_text records: 17129

## Manifest distribution

- conditions: {'CTRL1': 478, 'CTRL2': 446, 'CTRL3': 460, 'G1': 1312, 'G2': 1337, 'G3': 1392}
- model families: {'Gemma': 1552, 'Qwen': 3873}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 4401
- empty consensus with one-coder votes: 198
- empty consensus with zero eligible votes: 345
- eligible coder pool sizes: {3: 5425}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-r1-s101-llamacpp-b12839-r9216db57_CTRL2_7 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_9 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_G1_8 missing qwen3-6-35b-a3b
