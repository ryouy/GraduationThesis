# 正式本実験｜工程管理

更新：2026-12-18。保存済みrunと現行[プロトコルv1.1](../docs/main_experiment_protocol_v1_0.md)を照合。[01〜07のノートブック案内](../main_experiment/notebooks/README.md)も参照。

| 工程 | GitHubで確認できた現在の状態 | 次の作業 |
|---|---|---|
| 01 | 候補・順位固定、完了 | 固定元データ保全 |
| 02 | Probe説明文：固定探索入力3,648文、完了 | 監査履歴を保全 |
| 03 | 3,648文×24層の探索Hidden State取得、完了 | 固定特徴量を参照 |
| 04 | 探索Probe：38ペア×24層＝912層、完了 | 独立確認が別途必要 |
| 05前半 | Cue対象38ペア引継ぎ済み | 05後半の正式採択待ち |
| 06 | Cue初期5,320候補をGitHub保存済み | 既存生成原文・manifestを保全 |
| 06.5 | 追加Cue1,140候補をGitHub保存済み | 監査・重複判定 |
| 07 | [38ペア×24文＝912文の暫定選定、Spearman目標38/38](../main_experiment/runs/v0100-cue07-continuous-provisional-001/manifest.json) | **AI品質・意味重複・人手監査、v1.1との差分確認** |
| 05後半・独立確認 | 未完了、正式採択・データ凍結なし | 凍結→新規独立確認→BH |
| 08 | 次工程、Hidden State本実験未実行 | **開始条件の確認とColab実装** |
| 09〜10 | 未実行 | 08保存後 |
| 11〜12i | 未実行 | 正式出力と内部指標の取得後 |

**「07完了」は数値的な暫定Cue選定が保存されたという意味です。** 07 manifestでは`ai_quality_audit_complete=false`、`semantic_duplicate_audit_complete=false`、`human_audit_complete=false`、`formal_adopted=false`。また、保存済み`objective`には`max_gap`を含むため、v1.1の最終仕様に完全適合したと断定できません。

元の生成/監査/障害時のログ・GitHub Releases資産・過去のrunは削除/改変しません。最大25概念の主解析と38候補ペアは区別してください。
