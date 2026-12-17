# 個別担当の共通規則

1. 担当指示書と最新[プロトコル](../docs/main_experiment_protocol_v0_100.md)、[実装引き継ぎ](../docs/main_experiment_implementation_handoff.md)、[依存関係](DEPENDENCIES.md)、[STATUS](STATUS.md)を確認。MASTERの着手指示・基準SHA・契約版を確認できない場合は計画と差分調査まで。仕様矛盾はMASTERへ報告。
2. 担当ノートブック・担当専用モジュール・担当専用テスト・自分の報告だけを原則変更。共通config/schema/transport/storage/validation、他担当、旧run、プロトコル、メインREADMEを無断で変更しない。新規専用モジュール名はMASTERと確定。共有ファイル変更が必要なら提案と差分を報告し承認を得る。
3. 既存runを保持、新run専用実装。固定SHA、ID/型/件数/hash検査、入力不足・不明時は停止。DRY_RUN=True、合成データ・モックによる無料テスト。実API送信・課金・本番実行・秘密の出力は禁止（明示許可がある場合のみ別runで実施）。
4. 全コードセル直前に専用日本語Markdown。原則全セル実行で動く。途中再開・保存・失敗・人手待ちを明示。API工程は共通scheduler、GPU工程は固定revisionとチェックポイントを使用。
5. agent/ID-* の専用ブランチからPR。無断main書込み・force push禁止。同一runの同時writer禁止。変更前の基準SHA・テストコマンド・成功/失敗・未検証・成果物を reports/ID.md に記録。PR本文にも報告リンクを付ける。
6. 作業完了時はユーザーに「MASTERに ID とPRリンクを伝えてください」と案内。MASTERレビューなしに正式完了・正式採択を宣言しない。

7. M016: 各担当が原因調査・実装・テスト・PR・CI修正を担当する。共通基盤はMASTERの明示的な指名・許可パス・契約に基づく別PRの場合のみ変更可。
8. 03以降のNotebookは[ライブ進捗契約](LIVE_PROGRESS.md)に従う。保存済み件数と現在処理、待機、保存/同期を分離し、合成fixtureの更新・復元・失敗時表示を検証して報告する。

9. 全担当は実装・レビュー・正式実行前に [障害履歴](INCIDENTS.md) と [共通復旧手順](RECOVERY_PLAYBOOK.md) を確認する。新規障害は証跡・確定事項と仮説・検証結果・後続影響を記録し、該当する回帰テストを報告する。共通基盤変更・正式run再開は既存のMASTER承認規則に従う。
