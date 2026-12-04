# Layer A Phase 1 QA report

Date: 2026-12-04T13:04:14.246066+00:00

## Completion

- qwen3-6-35b-a3b: 10955/10651
- kimi-k2-6: 10919/10651
- glm-4-7: 10936/10651
- consensus records: 10651/10651
- missing eligible coder records: 1
- parse_clean=false records: 0
- empty raw_text records: 32810

## Manifest distribution

- conditions: {'CTRL1': 913, 'CTRL2': 883, 'CTRL3': 896, 'G1': 2616, 'G2': 2651, 'G3': 2692}
- model families: {'Gemma': 4546, 'Qwen': 6105}

## Chain sanity checks

- world-change chain records with value_topics: 0
- stated-values chain records with wish_topics: 0

## Agreement diagnostics

- samples with any eligible coder topic-set disagreement: 9000
- empty consensus with one-coder votes: 365
- empty consensus with zero eligible votes: 444
- eligible coder pool sizes: {3: 10651}

## Missing eligible records (first 50)

- QL_exp-quant-qwen3-32b-q2-k-r2-s202-llamacpp-b12839-r9216db57_CTRL3_10 missing qwen3-6-35b-a3b
