# 02｜正式run manifest容量修正 (2026-12-16 JST)

研究者直接指示「修正して」。基準固定SHA `772eb41f1d7c75ce6ccd5f19b39ed4fcda985091`、main基準 `65d0444e71c4204d728dc25a541300a908629d1f`。GitHub manifest 9,999,600 bytes、旧LocalStorageは10,000,000 bytesを超える全成果物を拒否。自宅Macのpoll→record_api_job→commit_batchで停止。個別失敗ファイルの実サイズは未確認だが、再現条件と一致。

- 正式runの正確なmanifest pathだけ80,000,000 bytesに拡張。他run・他成果物の10,000,000 bytes、path/型/不変チャンク/同期/所有者制約は維持。サイズ異常時にはパス・実サイズ・上限を明示。
- 承認済み耐障害性移行済みの固定SHAからだけ容量移行を許可、差分許可リスト・全チャンク検証・旧原応答/ジョブ/予算維持・移行履歴追記・同期。固定コード `98ca5564b31438bfbff59cce4d1b1427bdd0b056`、実行Notebookの取得ブランチ `agent/02-manifest-capacity-20261216`。同一の自宅MacはSTART。未同期DBを消去しない。
- 専用回帰13件成功（6.125秒）：実ローカルSQLite/bare Gitと模擬API、>10MB manifestの回収・同期・同一Mac復元・別端末引継ぎ、通常成果物サイズ拒否、移行時のID/予算/チャンク保全、旧writer競合・通信障害・重複送信防止。実行環境のrequests/openai未インストールにつき外部クライアントを呼べないテスト用stubで代替。実API送信・課金・実run操作は0。実GitHubへの大manifest push、実Macでの実行、全CIは未検証。
- リポジトリ内テスト: `python -m unittest discover -s main_experiment/tests -p test_production_resilience.py -v`。
- 実行時は固定Notebookを再取得し、既存所有者のMacからのみ再開。旧データ・正本run・研究品質基準は変更しない。MASTERレビュー用PR。
