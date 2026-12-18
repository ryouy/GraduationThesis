# Graduation Thesis｜LLMにおける抑制概念と意味的距離

[Web版](https://ryouy.github.io/GraduationThesis/) ｜ [現行プロトコル v1.1](docs/main_experiment_protocol_v1_0.md) ｜ [02〜05 実行記録・再現ガイド](main_experiment/COMPLETED_RUNS_02_05.md)

LLMへの抑制指示（Avoid X）とCueの意味的距離が、生成直前の内部表現および出力にどう関連するかを検証する卒業研究。

## 本実験｜現在の実績（2026-12-18）

| 工程 | 確認された成果 | 状態 |
|---|---|---|
| 01 | X/Y候補の順位固定 | 完了 |
| 02 | 探索入力3,648文（生成3,746文のうち固定スロットに対応） | 完了 |
| 03 | Qwen2.5-0.5B、全24層Hidden State、3,648/3,648文 | 完了 |
| 04 | 探索38ペア・24層＝912層のProbe結果 | 探索完了 |
| 05 | 探索Probeを照合しCue対象38ペアをGitHubへ引き継ぎ | 前半完了 |
| 06 | 06初期5,320件＋06.5追加1,140件＝Cue候補6,460件をGitHubに保存 | 候補生成・保存完了（品質未承認） |
| 07 | 38ペア×24文＝912文、関連20＋無関係4/ペア、Spearman目標38/38 | **正式終了（研究者による監査免除・仕様例外承認）** |
| 08 | 本実験用Hidden State取得 | **Colab入口を実装済み、GPU実行・正式入力の検証は未完了** |
| 05後半 | Cue結果による候補凍結・独立確認後の正式採択 | 未実施 |

**07は2026-12-18に研究者の明示的な例外承認で正式終了しました。** [07確定runのmanifest](main_experiment/runs/v0100-cue07-override-freeze-20261218/manifest.json)と[終了承認記録](main_experiment/runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)に、AI品質・意味重複・人手監査を**未実施のまま免除した**こと、および旧選定目的`max_gap`の仕様差異を例外容認したことを記録しています。これは品質監査に合格したことを意味しません。08へ渡す[例外採択済み912文CSV](main_experiment/runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)は凍結済みですが、05後半の独立確認・BH補正は未完了であり、08を通常の確認済み本実験として扱う前に別途判断が必要です。

**38ペアは正式採択38概念を意味しません。** 主解析は事前指定の最大25概念、追加の合格ペアは別途探索・感度分析として保持します。

## 使用した実行入口・正式データ

| 工程 | 実行入口 | 実行環境 |
|---|---|---|
| 01 | [正式候補ノートブック](main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100_production.ipynb) | Mac/Jupyter |
| 02 | [正式文章生成ノートブック](main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) | Mac/Jupyter |
| 03・04 | [成功した統合Colabの固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb) | Colab GPU＋CPU |
| 05前半 | [成功した05専用Colabの固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb) | Colab CPU |

現在の実行入口は[01〜07のColab再現版7本](main_experiment/notebooks/reproducible_colab/README.md)に整理しています（7本全体の実走検証は未完了）。06・07で実際に作成されたデータは[06/06.5/07の進捗案内](main_experiment/notebooks/phase_02_training/README.md)を参照してください。

詳細なrun ID、固定コミット、研究上の未確定事項は[02〜05 実行記録](main_experiment/COMPLETED_RUNS_02_05.md)へ。その他の試験・旧版Notebookは削除せず、[Notebook索引](main_experiment/notebooks/README.md)から用途を確認できます。

## 概念ペアとGitHubの整理

- **[05で選定した全38ペア（X / Y）](main_experiment/PHASE05_CUE_CANDIDATE_PAIRS.md)**：Probe探索通過。07 Cueは例外採択済みだが、05の独立確認・BH補正による正式概念採択は未完了。
- [GitHubブランチ管理表](management/BRANCH_INVENTORY_20261217.md)：未完了PR・重要コード・マージ済み旧ブランチを区分。

## 自動進捗欄

以下は保存済みmanifestから作られる表示です。**正式な元データ・API要求履歴・監査証跡はREADMEではなく各runのmanifest/checkpointsに保管**しています。

<!-- main-experiment-progress:start -->

本実験の正式元run：[`v0100-bg-main-001`](main_experiment/runs/v0100-bg-main-001/progress.md)。02までの保存記録は同runにあります。03〜05はそれぞれ独立runで保存されるため、この自動欄の工程数だけで進捗を判断しないでください。

- [02の保存・監査記録](main_experiment/runs/v0100-bg-main-001/PHASE02_CLOSURE.md)
- [03の保存済み特徴量](main_experiment/runs/v0100-gpu03-12b0d76aeee9793fc6d6a6ff/progress.md)
- [04の保存済みProbe](main_experiment/runs/v0100-cpu04-bdbbfea8e88e670c44643aaf/progress.md)
- [05のCue引き継ぎ](main_experiment/runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md)
- [06の5,320候補のexport manifest](main_experiment/runs/v0100-cue06-local-dbfaf57b4d62cb129aa29bd8/exports/manifest.json)
- [06.5の1,140追加候補のreport](main_experiment/runs/v0100-cue065-round01-001/augmentation/report.json)
- [07の暫定912文・元の選定診断](main_experiment/runs/v0100-cue07-continuous-provisional-001/manifest.json)
- [07の研究者例外承認による正式終了・凍結912文](main_experiment/runs/v0100-cue07-override-freeze-20261218/manifest.json)
- [12月23日（水）ラボミーティング向けの説明](main_experiment/runs/v0100-cue07-override-freeze-20261218/LAB_MEETING_20261223.md)

全APIジョブ・ハッシュ検証・旧版実験の根拠は元のmanifest、progress_index.json、Git履歴に保持します。

<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・探索Probe（済） → Cue生成（済） → **07 Cue選定（研究者例外承認で終了・凍結）** → 05後半・独立確認・BH補正（未完了） → **08 Hidden State取得（ラボ向け先行分析は監査免除を明示）** → 09内部測定・10回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
