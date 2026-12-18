# Phase 3｜08〜10 本実験準備

更新：2026-12-18。07は[研究者例外承認で正式終了](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)。ただし、05後半の独立確認・BH補正は未完了です。

| 工程 | 内容 | 状態 |
|---|---|---|
| 08 | [Colab Notebook](../reproducible_colab/08_main_hidden_states.ipynb)：Qwen2.5-0.5B-Instruct、Avoid/Neutral、Cueあり/なし、全24層Hidden State | **実装済み、GPU実走未検証** |
| 09 | Probe・Logit Lensの固定内部指標 | 未実行 |
| 10 | 各入力5反復の回答生成 | 未実行 |

## 08に引き渡せる07データ

- **[研究者例外承認・凍結Cue 912文](../../runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)**
- [新しいmanifest（データhash・免除理由）](../../runs/v0100-cue07-override-freeze-20261218/manifest.json)
- [正式終了記録（例外承認）](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)
- [ラボミーティング用の数値・制約](../../runs/v0100-cue07-override-freeze-20261218/LAB_MEETING_20261223.md)

このCueデータは38ペア×24文で数値条件を満たしますが、**独立AI品質・意味重複・人手監査を免除**して採択したものです。旧選定はv1.1では採用しない`max_gap`目的も含むため、通常のプロトコル完全適合と呼ばないでください。

### 08の現在の制約

現行08ノートブックは`ai_quality_audit_complete`等の通常監査合格フラグを要求し、`concept_pairs.csv`を含む通常凍結manifestを読み込む仕様です。**今回の07例外承認runを無変更で読み込む互換性はありません。** 08でラボ向けデータを収集するには、例外承認を認識する別の明示設定・概念ペア入力・品質フラグの継承を実装し、事前の小規模GPU検証をしてください。

05の独立確認とBH補正を完了していないため、現段階の08はラボ向け先行・探索的測定として区別し、正式な独立確認を経た最終測定と混同しないでください。
