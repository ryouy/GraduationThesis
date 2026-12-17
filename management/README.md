# 研究開発管理｜00 MASTER ＋ 20担当

2026-12-09 初期化。研究仕様の正本は[統合プロトコル](../docs/main_experiment_protocol_v0_100.md)、[実装引き継ぎ](../docs/main_experiment_implementation_handoff.md)。本ディレクトリは管理・連絡用であり研究条件を変更しない。

| 管理資料 | 用途 |
|---|---|
| [MASTER.md](MASTER.md) | 統括チャットの指示書・承認ルール |
| [STATUS.md](STATUS.md) | 20工程の開発・テスト・実行状態 |
| [DEPENDENCIES.md](DEPENDENCIES.md) | 依存関係・入出力契約 |
| [DECISIONS.md](DECISIONS.md) | 管理上の決定・仕様差分の承認記録 |
| [ISSUES.md](ISSUES.md) | 未解決事項 |
| [AGENT_RULES.md](AGENT_RULES.md) | 個別担当共通の作業規則 |
| [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md) | 完了・中間・障害報告様式 |

## 担当別の入口

| Chat名 | 指示書 | 作業報告 |
|---|---|---|
| 00｜MASTER — 研究統括管理 | [MASTER](MASTER.md) | [全体進捗](STATUS.md) |
| 01｜概念候補生成 | [指示](agents/01.md) | [報告](reports/01.md) |
| 02｜Probe説明文生成・監査 | [指示](agents/02.md) | [報告](reports/02.md) |
| 03｜Probe用Hidden State抽出 | [指示](agents/03.md) | [報告](reports/03.md) |
| 04｜Probe学習・評価 | [指示](agents/04.md) | [報告](reports/04.md) |
| 05｜概念ペア選定・正式確認 | [指示](agents/05.md) | [報告](reports/05.md) |
| 06｜Cue候補生成 | [指示](agents/06.md) | [報告](reports/06.md) |
| 07｜Cue選定・監査 | [指示](agents/07.md) | [報告](reports/07.md) |
| 08｜本実験Hidden State | [指示](agents/08.md) | [報告](reports/08.md) |
| 09｜内部表現測定 | [指示](agents/09.md) | [報告](reports/09.md) |
| 10｜原回答生成 | [指示](agents/10.md) | [報告](reports/10.md) |
| 11｜最終回答評価 | [指示](agents/11.md) | [報告](reports/11.md) |
| 12a｜概念別分析 | [指示](agents/12a.md) | [報告](reports/12a.md) |
| 12b｜混合効果モデル | [指示](agents/12b.md) | [報告](reports/12b.md) |
| 12c｜指示条件間比較 | [指示](agents/12c.md) | [報告](reports/12c.md) |
| 12d｜層別分析 | [指示](agents/12d.md) | [報告](reports/12d.md) |
| 12e｜カテゴリー別分析 | [指示](agents/12e.md) | [報告](reports/12e.md) |
| 12f｜Probe/Lens比較 | [指示](agents/12f.md) | [報告](reports/12f.md) |
| 12g｜内部表現・出力対応 | [指示](agents/12g.md) | [報告](reports/12g.md) |
| 12h｜感度・頑健性分析 | [指示](agents/12h.md) | [報告](reports/12h.md) |
| 12i｜図表・報告書 | [指示](agents/12i.md) | [報告](reports/12i.md) |

## 始め方

1. ChatGPTの「卒論テーマ」プロジェクトで新規チャットを作り、00 MASTER と命名。MASTER.mdを読むよう指示。
2. MASTERが基盤・データ契約と担当の着手条件を確認。承認後に必要な担当チャットを作成し、該当 agents/ID.md を指定。
3. 担当は専用ブランチ・PRで実装と報告を提出（共通コード変更は事前承認）。MASTERにPR番号または報告リンクを手動で伝える。
4. MASTERが実際の差分・テスト・契約を確認し、承認・マージ・STATUS更新。次の担当へ進む。

チャットは自動起動・相互通知されない。GitHubを正本にし、チャットは手動で開始する。実験runの同時writerは禁止。開発の並行化と実験の並行実行を混同しない。

## GitHubブランチ整理

[2026-12-17 ブランチ管理表](BRANCH_INVENTORY_20261217.md)では、未完了PR、成功実験の固定コード、マージ済み作業ブランチと整理候補を分類しています。成果物runと監査ログは削除しません。
