# 障害履歴・後続工程への引き継ぎ
2026-12-17 初版。未解決事項は [ISSUES](ISSUES.md)、復旧原則は [RECOVERY_PLAYBOOK](RECOVERY_PLAYBOOK.md)。研究条件を変更しない。状態は報告時点であり現在の稼働状態を保証しない。

| ID | 内容 | 証拠・状態 | 適用 |
|---|---|---|---|
| INC-001 | manifest 10 MB制限 | 80 MBへの変更報告、固定SHA下記。長期運用未検証 | 全工程 |
| INC-002 | manifest再肥大化 | 12/17 03:17 JST README記録 62,230,244 bytes。上限到達は未確認 | 全工程 |
| INC-003 | API server_error | 02担当報告、下記 | API工程 |
| INC-004 | 再試行後の停止条件残留 | 02担当の指摘、独立検証待ち | Scheduler |
| INC-005 | 送信結果不明・重複送信 | 既知リスク、発生実績とは区別 | API工程 |
| INC-006 | 同時writer | 既知リスク、発生実績とは区別 | 全工程 |

## INC-003 / INC-004
- 報告日 2026-12-17、担当02、run v0100-bg-main-001、固定SHA 98ca5564b31438bfbff59cce4d1b1427bdd0b056。
- Request ID: pt-explore-c04-05-20-r0-dup-0027
- Job ID: bg-41619b58fdea9a131782058e027bc8ed
- Provider terminal status failed、error server_error、local collected、retryable_ids 1、unknown_ids 0、記録費用 $0（請求照合未実施）。
- 担当報告では生成結果なし、実験条件不整合の証拠なし。ManagedAPI.retry_failed() が存在するとの報告。BackgroundScheduler.fill() が過去の retryable_ids を検査し再試行後も停止する可能性は仮説であり、独立検証未完了。
- 報告時点では復旧保留。以降の復旧状況・修正SHA・PR・CI・実機結果は未照合。失敗履歴を保持し、同一条件の再試行系統と停止条件を検証する。既存run・成果物・実験条件を維持。
- 後続06・11を含むAPI工程は再試行・不明状態・復元の回帰テスト対象とする。

## 追記様式
ID、発生日時、工程、run、固定SHA、request/job ID、状態、エラー、証拠リンク、影響、確定原因と仮説、対処、検証結果、残課題、担当、承認・PR・SHA、後続適用範囲を記録する。秘密情報は記載しない。解決時も履歴を消さない。
