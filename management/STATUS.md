# MASTER｜全20工程の進捗ダッシュボード

初期確認：2026-12-09、基準main `7484339a2bdbe772138d5613a367348f9de4364b`。[プロトコル](../docs/main_experiment_protocol_v0_100.md)に対する新runの開発進捗。旧ノートブック存在は新版完成を意味しない。実験の実測進捗は[既存run表示](../README.md#本実験の進捗)と区別する。

**新版実装レビュー済み 0/20｜新版無料テスト確認済み 0/20｜新版実データ検証済み 0/20｜正式実験 0/20**

共通基盤：PR #2（724e9a09248413aca3c8736eb1f50d73eb821334）をマージ。01/02暫定実装・実データ未開始。独立無料テストは研究者指示により省略。新版Notebookは通常Colab＋GitHub直接保存（固定コード 7c9d8f5bd9ba844bb7797ce6eb5d21e664124d13）。実行・復元未検証。03以降の契約は未完。2h Background・ローカルNotebookを追加実装（固定コード dc1ee2cdc97aa312654ead404b2fb60509b43370）。別run統合試験・実API未検証。暫定実装2/20は不変。

| ID | 工程 | 既存ファイル | 新版実装 | 無料テスト | 実データ | 正式実験 | 証拠・報告 |
|---|---|---|---|---|---|---|---|
| 01 | 概念候補生成 | [旧版あり](../main_experiment/notebooks/phase_01_preparation/01_concept_candidates.ipynb) | 暫定実装 [PR #2](https://github.com/ryouy/GraduationThesis/pull/2) | 省略 | 未実施 | 未実施 | [新版Notebook](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb)・[報告](reports/01.md) |
| 02 | Probe説明文生成・監査 | [旧版あり](../main_experiment/notebooks/phase_01_preparation/02_probe_text_generation.ipynb) | 暫定実装 [PR #2](https://github.com/ryouy/GraduationThesis/pull/2) | 省略 | 未実施 | 未実施 | [新版Notebook](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb)・[報告](reports/02.md) |
| 03 | Probe用Hidden State抽出 | [旧版あり](../main_experiment/notebooks/phase_02_training/03_probe_hidden_states.ipynb) | 移行待ち | 未確認 | 未実施 | 未実施 | [報告](reports/03.md) |
| 04 | Probe学習・評価 | [旧版あり](../main_experiment/notebooks/phase_02_training/04_probe_training.ipynb) | 移行待ち | 未確認 | 未実施 | 未実施 | [報告](reports/04.md) |
| 05 | 概念ペア選定・正式確認 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/05.md) |
| 06 | Cue候補生成 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/06.md) |
| 07 | Cue選定・監査 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/07.md) |
| 08 | 本実験Hidden State | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/08.md) |
| 09 | 内部表現測定 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/09.md) |
| 10 | 原回答生成 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/10.md) |
| 11 | 最終回答評価 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/11.md) |
| 12a | 概念別分析 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12a.md) |
| 12b | 混合効果モデル | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12b.md) |
| 12c | 指示条件間比較 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12c.md) |
| 12d | 層別分析 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12d.md) |
| 12e | カテゴリー別分析 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12e.md) |
| 12f | Probe/Lens比較 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12f.md) |
| 12g | 内部表現・出力対応 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12g.md) |
| 12h | 感度・頑健性分析 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12h.md) |
| 12i | 図表・報告書 | 未実装 | 未着手 | 未確認 | 未実施 | 未実施 | [報告](reports/12i.md) |

更新者はMASTERのみ。報告・PR差分・テスト証拠・manifest確認後に更新し、SHA/PR、日時、残り問題を記録する。担当チャットの作業中表示は実験完了数ではない。表示はGitHubに保存された時点の静的な表であり自動同期ではない。


研究者の指示により生成・API監査はローカルJupyter優先。[新版ローカル実行ガイド](../main_experiment/V0100_START.md#推奨ローカルjupyter-notebook2h-background新版)。01/02用の実行入口は [01 local](../main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100_local.ipynb)・[02 local](../main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100_local.ipynb)。統合試験待ち、正式採択なし。


2026-12-10: PR #10をCI成功後マージ。01のclaim順序障害の回帰検証済み。固定実行SHA候補 `39c18be410369d2aa29a5599a079e1d06f811d6f` を01/02共通で設定。実環境復元・有料統合試験・担当別レビュー未完了。詳細は[実行ガイド](../main_experiment/V0100_START.md)。


2026-12-10: M013、01担当PR #12・共通移行PR #13はCI成功・マージ済。新固定実行SHA `acd719e9e380a566301e59ce70166c1a8d6a0ac6` を01/02に設定。統合試験保存記録はX 2/2、Y生成40/40、順位0/40、API 5/6回収（残りqueued、現在の実状態未確認）。実環境移行・再開・02接続・正式採択は未確認。[実行ガイド](../main_experiment/V0100_START.md)。


2026-12-10: 01統合試験完了、X 2/2・Y順位40/40・適格34・正式採択0、API6/6回収・推定$0.00466935。M013移行成功。PR #15/#16はCI成功・マージ済み。02は予防的修正採用、M014移行用固定SHA `71416993cffa6882e25bb405d4b88624cc259082` を設定。02実環境開始・正式実験は未確認。[実行ガイド](../main_experiment/V0100_START.md)。


2026-12-10: 02統合試験、初回192文生成・192文品質監査、承認0文。意味重複監査末尾文字列で停止。M014移行成功。PR #18/#19 CI成功・マージ済み、M015固定SHA `bfc1845ae58d6ffefdf29411f8c99af4ab89764c`。承認基準snapshot cb727eac は123 APIジョブ・792チャンク、推定消費$0.04870929、予約$0.02384950。実環境再開・人手監査未確認。[実行ガイド](../main_experiment/V0100_START.md)。
