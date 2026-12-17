# Phase 2｜03〜07 実行入口と進捗

**現在地：03・04の探索完了、05前半完了。次は06 Cue候補生成。** 05後半・独立確認・正式採択は未実施です。

| 工程 | 固定実行入口 | 確認済み成果 |
|---|---|---|
| 03・04 | [統合Colab（成功版）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb) | 3,648文のHidden State、38ペア・全24層探索 |
| 05前半 | [05単独Colab（成功版）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb) | Cue対象38ペア、GitHub保存済み |
| 06 | [GitHub直接保存・ローカルJupyter単独版](06_cue_generation_local_github_v0100.ipynb) | 実装済み・実API本番未検証。Gitクローン不要、初回140文/ペア |
| 07 | 未整備 | Cue監査未実施 |
| 05後半 | 06・07監査後に再開 | 候補凍結・正式採択は未実施 |

## GitHubの正式run

- 02：[`v0100-bg-main-001`](../../runs/v0100-bg-main-001/progress.md)
- 03：[`v0100-gpu03-12b0d76aeee9793fc6d6a6ff`](../../runs/v0100-gpu03-12b0d76aeee9793fc6d6a6ff/progress.md)
- 04：[`v0100-cpu04-bdbbfea8e88e670c44643aaf`](../../runs/v0100-cpu04-bdbbfea8e88e670c44643aaf/progress.md)
- 05：[`v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e`](../../runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md)

05→06の正確な固定SHAとCue引き継ぎキーは[実績・再現ガイド](../../COMPLETED_RUNS_02_05.md)を参照。

## 旧版Notebookの取り扱い

このフォルダにある`03_probe_hidden_states*.ipynb`、`04_probe_training*.ipynb`は開発・単体版です。**正常に探索を完了した実行入口は上の統合Colab固定版です。** 旧版は固定コミット、実験経緯、旧runの再現性に必要となる可能性があるため、削除せず保持します。

研究設計は[確定プロトコル v1.0](../../../docs/main_experiment_protocol_v1_0.md)に従います。主解析は最大25概念とし、追加の合格候補は別途探索・感度分析で保管します。

## 06（ローカルJupyterのみで生成・GitHub保存）

[正式06 Notebook](06_cue_generation_local_github_v0100.ipynb) は、GitHubから必要な1つの固定Python実行ファイルだけをダウンロードし、05の固定Cue対象38ペアを読み取ります。Gitリポジトリ全体のクローンは不要です。

初回は1ペア140文、関連120＋無関係20。固定の24グループを順に生成し、ローカルの `~/.graduation_thesis/phase06_local/<run_id>/` へ送信前intent・応答JSON・`cue_candidates.csv` を耐久保存し、GitHubの `main_experiment/runs/v0100-cue06-local-.../batches/` にZIPで一括同期します。06の生成物は全件`quality_status=pending`であり、07の監査前に正式採択しません。

初期値は`DRY_RUN=True`、`PAIR_LIMIT=1`、`MAX_NEW_REQUESTS=2`。有料生成にはAPI単価、鍵、`ALLOW_PAID`、他writer停止確認が必要です。送信前intentを永続保存し、失敗・接続結果不明時の自動再POSTを禁止します。途中再開ではローカルJSONとGitHubのZIPチェックポイントを照合し、既存API要求を再送しません。`SYNC_EVERY=12` ではおおむね12グループあたりGitHub 2 API回（書込1・読戻し1）、38ペア・全912グループの同期が約152回＋起動・復元時の照合回数になる見込みです。GitHub APIのサーバー側残余枠も確認し、50回を保存予備として確保します。ローカル未同期の成果物は唯一の正本なのでフォルダを削除しないでください。

**実装済み≠実API検証済み**です。最初は1ペア2グループを実行し、原応答・GitHub読み戻し・費用を照合してから対象数を増やしてください。
