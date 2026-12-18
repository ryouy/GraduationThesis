> **新規：01〜07のColab再現版（2026-12-18、初版）**
> [7本の実行入口と注意事項](reproducible_colab/README.md) を参照してください。既存の確定実験入口・固定成果物は保全しています。新規7本は構造検査済みですが、全工程の実走検証はまだです。

# 本実験ノートブック索引

**現行の正式実験記録は [02〜05の成果物・固定版](../COMPLETED_RUNS_02_05.md) を参照。**

| フェーズ | 使用入口 | 状態 |
|---|---|---|
| 01 概念候補 | [正式ノートブック](phase_01_preparation/01_concept_candidates_v0100_production.ipynb) | 完了 |
| 02 説明文 | [正式ノートブック](phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) | 完了 |
| 03・04 GPU特徴量＋CPU Probe（新規再現版では個別） | [成功したColab固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb) | 探索完了 |
| 05 概念ペア選定（再現版は独立確認・BHまで必須） | [成功したColab固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb) | 探索前半完了・正式採択待ち |
| 06 Cue候補生成 | [06＋06.5の生成成果](phase_02_training/README.md) | 5,320＋1,140＝6,460候補を保存 |
| 07 Cue選定 | [選定ノートブック](phase_02_training/07_cue_selection_continuous_dx_v11_colab.ipynb)／[例外承認済み確定run](../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md) | **912文、38/38相関達成。研究者例外承認で正式終了（監査免除）** |
| 08〜10 | [08 Colab実装と本実験案内](phase_03_inference/README.md) | 08のColab入口あり・GPU実走未確認、09〜10未実施 |
| 11〜12 | [分析工程](phase_04_analysis/README.md) | 未実施 |

## ディレクトリ

- [`phase_01_preparation/`](phase_01_preparation/)：01・02の正式入口と旧版。
- [`phase_02_training/`](phase_02_training/)：03〜07の正式入口・試作品・実行状態。
- [`phase_03_inference/`](phase_03_inference/)：08〜10（未実行）。
- [`phase_04_analysis/`](phase_04_analysis/)：11〜12（未実行）。

**旧07の暫定manifestには`max_gap`が残ります。** [2026-12-18の研究者例外承認](../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)により差異を明示した上で07を終了扱いにしました。監査未実施を「監査合格」とは記載しません。

**旧版・単体版Notebookは、旧データや固定コミットの再現性のため残しています。** 現行の本実験再開時に、無印・古いバージョンを誤って実行しないでください。研究成果物そのものは`../runs/`およびGitHub Releasesにあります。
