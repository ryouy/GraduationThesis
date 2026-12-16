# Phase 2｜Probe学習・概念採択・Cue準備

正式runの承認済み96文/ペア（学習64、探索32）を固定入力として使用。独立確認64文/ペアは候補凍結後に別生成する。

| 工程 | 実行入口・状態 |
|---|---|
| 03 全層特徴量 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/9b7b4bc31c6cf47e09aa13391b407ccc9c146e95/main_experiment/notebooks/phase_02_training/03_probe_hidden_states_v0100_production.ipynb) 正式 ｜ [デモ320文](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/9b7b4bc31c6cf47e09aa13391b407ccc9c146e95/main_experiment/notebooks/phase_02_training/03_probe_hidden_states_v0100.ipynb) ｜ [PR #22](https://github.com/ryouy/GraduationThesis/pull/22) |
| 04 Probe学習・評価 | [Colab](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_02_training/04_probe_training_v0100.ipynb) |
| 05 概念探索・正式確認 | [実装 PR #33](https://github.com/ryouy/GraduationThesis/pull/33)（統合待ち） |
| 06 Cue生成 | [実装 PR #34](https://github.com/ryouy/GraduationThesis/pull/34)（統合待ち） |
| 07 Cue距離・品質監査 | 実装・統合が必要 |

03/04は正式データを指定し、固定入力とコードSHAを使用。05はProbe/Cue基準、固定順位、独立確認、全候補BHを維持。07は24文の構造・距離・品質制約を満たす場合のみ通過とする。

[確定プロトコル](../../../docs/main_experiment_protocol_v1_0.md) ｜ [工程間契約](../../../management/DEPENDENCIES.md)
