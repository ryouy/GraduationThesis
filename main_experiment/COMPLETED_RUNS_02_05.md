# 正式02〜05｜実験実績と再現・保全ガイド

更新：2026-12-17。以下は正式runの保存記録とColab実行時に確認された成果を整理した索引です。**02〜05前半の終了と、05最終採択の完了は区別**します。

**[05で選定した概念ペア38件の読みやすい一覧](PHASE05_CUE_CANDIDATE_PAIRS.md)**

## 正式データの保全対象

| 工程 | 保存run | 根拠・用途 |
|---|---|---|
| 01・02 | `v0100-bg-main-001` | X/Y順位、02の文章・監査・早期終了。生成3,746件、固定探索入力3,648文。 |
| 03 | `v0100-gpu03-12b0d76aeee9793fc6d6a6ff` | 3,648/3,648文の全24層特徴量。 |
| 04 | `v0100-cpu04-bdbbfea8e88e670c44643aaf` | 38ペア、912層の探索Probe。 |
| 05前半 | `v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e` | 探索結果を照合してCue対象38ペアを引き渡し。 |

- 02の固定入力snapshot commit：`ba63ea6a5f7a05c7c86ec5fee9063155eec8b34b`
- 04の結果として05が読み込んだcommit：`5dfb2d16c1b6914d1a75d852de986c6e8d5ae883`
- 05の結果commit：`ce3fc4f5fe3dd7735cc2ed2e710bda6aff0ce17d`
- 05のCue引き継ぎchunk：`05-cue-targets-ee7d0c2f0ef16928971bac33`
- 05の実行コード：`d6565eee48a7b6f2eb71b69a0a0e3c3b1501e4cc`（既存05 runのidentity codeは`30a84a4485494b86ab71fbf3560c57e33c7f84e8`）。

各snapshotの**manifest、checkpoints、GitHub Releases資産、元のResponse ID、監査記録は削除・移動・再生成しない**。08以降の再現性と、03・04・05の再開や検証に必要です。不要に見える失敗時のAPIジョブ記録も研究上の監査証跡です。

## 実行に使ったノートブック（固定リンク）

| 工程 | 使った入口・固定版 |
|---|---|
| 01 | [`01_concept_candidates_v0100_production.ipynb`](notebooks/phase_01_preparation/01_concept_candidates_v0100_production.ipynb) |
| 02 | [`02_probe_text_generation_v0100_production.ipynb`](notebooks/phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) |
| 03＋04 | [実行成功版・ZIP読出修正コミット `6be7f8b`](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb) |
| 05前半 | [実行成功版・復元修正コミット `704f60f`](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb) |

過去の試作・修正途中のノートブックは実行正本ではありません。Git履歴や過去実験を守るため、無差別に削除せず用途別索引で整理します。

## 次工程への引き継ぎ（2026-12-18追記）

1. 06および06.5で**6,460件の候補生成・保存済み**。[保存先と実行入口](notebooks/phase_02_training/README.md)を参照。
2. 07で**38ペア×24Cue＝912文の暫定数値選定を保存**。相関目標38/38達成。ただし[manifest](runs/v0100-cue07-continuous-provisional-001/manifest.json)に未監査・未承認を明記。選定目的に`max_gap`を含むため現行v1.1との再照合が必要。
3. 07のAI品質・意味重複・人手監査を完了し、05後半で候補を凍結する。
4. 候補固定後、新しいProbe独立確認文で03・04を実行して05でBH補正を含む正式採択を確定する。
5. 正式入力凍結後に[08本実験Hidden State工程](notebooks/phase_03_inference/README.md)へ進む。

**38ペアはCue候補であり、正式採択38概念ではありません。** 主解析の事前計画は5カテゴリ×5＝最大25概念で、追加の合格候補は別途探索・感度分析に保存する方針です。

## READMEとデータの役割

- ルートの`README.md`：現在地、成功したNotebook、runリンクのみ。
- `main_experiment/notebooks/`：実行入口と旧版の索引。
- `main_experiment/runs/`：不変の結果・チェックポイント・監査・復元情報。
- `docs/`、`management/`：プロトコルと決定履歴。古い記述も歴史資料として保持。
- `archive/`、`experiments/`：過去の実験。今の本実験と混同せず、削除しない。

保存済みrunの`progress.md`は生成当時のスナップショットであり、03〜05の完了が02のREADME内の集計欄へ自動反映されるとは限りません。現在地は本ファイルと固定成果物を優先してください。
