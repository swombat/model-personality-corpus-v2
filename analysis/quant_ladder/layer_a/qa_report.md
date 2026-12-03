# Layer A Phase 1 QA report

Date: 2026-12-03T23:02:16.669674+00:00

## Completion

- qwen3-6-35b-a3b: 10834/10531
- kimi-k2-6: 10798/10531
- glm-4-7: 10816/10531
- consensus records: 10531/10531
- missing eligible coder records: 3
- parse_clean=false records: 0
- empty raw_text records: 32448

## Manifest distribution

- conditions: {'CTRL1': 903, 'CTRL2': 873, 'CTRL3': 886, 'G1': 2586, 'G2': 2621, 'G3': 2662}
- model families: {'Gemma': 4546, 'Qwen': 5985}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 8892
- empty consensus with one-coder votes: 364
- empty consensus with zero eligible votes: 444
- eligible coder pool sizes: {3: 10531}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
- QL_exp-quant-qwen3-32b-q5-k-m-v2-s101-llamacpp-b12839-r9216db57_G1_17 missing kimi-k2-6
- QL_exp-quant-qwen3-32b-q5-k-m-v2-s101-llamacpp-b12839-r9216db57_G2_17 missing qwen3-6-35b-a3b
