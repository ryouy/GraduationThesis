# Probe学習・概念採択・Cue準備（未作成）

- 03_probe_hidden_states — Probe用全層特徴量（GPU）
- 04_probe_training — Probe学習・探索・独立確認（CPU）
- 05_concept_selection — 正式概念選定（CPU）
- 06_cue_generation — Cue候補・追加生成（CPU/API）
- 07_cue_selection — 距離・品質・joint選定（CPU/API）

ここに後日、バージョン付き.ipynbを追加します。

## OpenAI APIの方式

06の大量Cue生成、07の品質・意味重複監査はBatch優先。追加生成・逐次判断は通常API優先。03–05のGPU/CPU処理はOpenAI API不要。 [併用運用方針](../../../docs/main_experiment_batch_api_policy_20261203.md)
