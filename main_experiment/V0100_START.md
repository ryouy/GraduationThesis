# v0.100 初期生成（MASTER暫定入口）

旧runは再開しない。旧ジョブの取消は未確認、操作しない。実験記録は保持。
新版専用 config_v0100 と run ID v0100-preparation-001 を使用する。
5カテゴリー各20 Xを生成・監査、初期10 XのみY候補20件の生成・順位付け。予備Xは固定保存するが、予備のY生成は05実装後。
02は各ペア学習32+探索16文/ラベル（計96文）、旧品質監査を維持。独立確認は未開放。
旧Batch fallback（24h、最大10、16万入力枠から外部予約を差し引く）。2h Background未実装。外部予約4万は推定ではなく暫定の安全余白であり、実枠の保証ではない。プロバイダが拒否した場合は停止・確認。旧ジョブの取消・課金状況は不明。
価格は12/3の旧記録。実料金を確認してから --confirm-prices を指定。予算はrun全体、20 USD以下。
独立無料テストはユーザー指示で省略。動作・実API・正式採択は未検証。固定SHA、SQLite、単一writer、raw response、保守的入力予約、Git非force同期を利用。
新規送信は20hでレビュー待ち、24hで停止。既送信回収は継続する設計だが未検証。正式本実験は不可。

## ローカル起動
旧Notebook/CLIは使わない。PRがレビュー・マージされた後、固定SHAの別checkoutで実行する。既存 ~/.graduation_thesis/.env を使用。キーを共有しない。
```sh
python -m main_experiment.run_v0100_phase1 --step 01 --paid --budget 20 --confirm-prices
# 01完了後、同じcheckout・run ID・予算
python -m main_experiment.run_v0100_phase1 --step 02 --paid --budget 20 --confirm-prices --pair-window 40
```
--paid なしは送信しない。02の人手監査と03/04/05判定を飛ばさない。
進捗は main_experiment/runs/v0100-preparation-001/progress.md。旧README集計を上書きしない。

後工程の新コードを同一runに接続するための固定SHA移行手続きは未実装。01/02の再開には同一checkoutを使用し、他工程のコードを無断で切り替えない。
