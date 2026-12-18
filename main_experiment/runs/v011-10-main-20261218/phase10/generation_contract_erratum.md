# Phase10 生成契約の訂正記録

対象: `v011-10-main-20261218`（1,900入力、9,500回答）。

保存済みNotebookの実装と実行ログを確認した結果、Transformers 4.57.6 が `generator` 引数を受け付けなかったため、各回答の生成直前に `torch.manual_seed(seed)` と `torch.cuda.manual_seed_all(seed)` を実行し、`generator` 引数を渡さない方式で本実験が完了したことが確認できる。固定seedは101, 211, 307, 401, 503。その他の生成パラメータは変更なし。

旧manifestの `one_generator_per_input_seed: true` は実装と不一致。正しい記述は `one_generator_per_input_seed: false`、`rng_policy: torch_global_reseed_per_input_repeat`。これは記録の訂正であり、回答の再生成や既存manifest・チャンク・契約SHAの変更は行わない。旧契約SHAは保存済み成果物の識別子として維持する。

各入力で同じ5 seedを再利用するため、入力間の統計的独立性を保証するものではない。Notebookの保存済み実行ログは過去の実行記録として保持する。独立した全回答の再展開検証は未実施。
