# Phase 3｜08〜10 本実験準備

更新：2026-12-18。07は[研究者例外承認で正式終了](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)。ただし、05後半の独立確認・BH補正は未完了です。

| 工程 | 内容 | 状態 |
|---|---|---|
| 08 | [Colab Notebook](../reproducible_colab/08_main_hidden_states.ipynb)：Qwen2.5-0.5B-Instruct、Avoid/Neutral、Cueあり/なし、全24層Hidden State | **1,900入力・24層・Releases全8チャンク保存済み（07例外採択の先行実験）** |
| 09 | [Probe・Logit Lens Colab](../reproducible_colab/09_probe_logit_lens.ipynb) | **Notebook実装済み、GPU本番実走・正式Probe結果未確認** |
| 10 | 各入力5反復の回答生成 | 未実行 |

## 08に引き渡せる07データ

- **[研究者例外承認・凍結Cue 912文](../../runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)**
- [新しいmanifest（データhash・免除理由）](../../runs/v0100-cue07-override-freeze-20261218/manifest.json)
- [正式終了記録（例外承認）](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)
- [ラボミーティング用の数値・制約](../../runs/v0100-cue07-override-freeze-20261218/LAB_MEETING_20261223.md)

このCueデータは38ペア×24文で数値条件を満たし、08の先行Hidden State実験に使用されましたが、**独立AI品質・意味重複・人手監査を免除**して採択したものです。旧選定はv1.1では採用しない`max_gap`目的も含むため、通常のプロトコル完全適合と呼ばないでください。

### 08の保存結果と注意事項

2026-12-18、[GitHub Releases](https://github.com/ryouy/GraduationThesis/releases/tag/phase08-v011-08-main-20261218)に`v011-08-main-20261218`の全8チャンクが保存され、各NPZのSHA-256がReleases assetに付いていることを確認しました。08 Notebookは1,900入力・24層の完了を記録しています。ただしこの測定は**07の研究者例外採択を入力とする先行実験**であり、05独立確認・BH補正済みの最終Probe主解析と同一視しません。

05の独立確認とBH補正を完了していないため、現段階の08はラボ向け先行・探索的測定として区別し、正式な独立確認を経た最終測定と混同しないでください。
