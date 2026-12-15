# Phase 1｜正式データ準備

[実行手順](../../V0100_START.md) ｜ [確定プロトコル](../../../docs/main_experiment_protocol_v1_0.md)

| 工程 | Notebook |
|---|---|
| 01 概念候補・順位固定 | [Mac/Jupyter](01_concept_candidates_v0100_production.ipynb) |
| 02 Probe説明文生成・監査 | [Mac/Jupyter](02_probe_text_generation_v0100_production.ipynb) |

01→02の順に、同一run `v0100-bg-main-001`、同一コードSHA、共有20 USDで実行。学習32＋探索16文/ラベル（計96文/ペア）。独立確認は別の32文/ラベル。人手監査と品質判定を省略しない。

成果物は `main_experiment/runs/{run_id}/checkpoints/` のmanifest参照付きチャンク。候補順位・文ID・品質・重複・人手判定・再生成履歴を記録する。[工程間契約](../../../management/DEPENDENCIES.md)
