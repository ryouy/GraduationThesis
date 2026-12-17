# Phase 2｜03〜07 実行入口と進捗

**現在地：03・04の探索完了、05前半完了。次は06 Cue候補生成。** 05後半・独立確認・正式採択は未実施です。

| 工程 | 固定実行入口 | 確認済み成果 |
|---|---|---|
| 03・04 | [統合Colab（成功版）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb) | 3,648文のHidden State、38ペア・全24層探索 |
| 05前半 | [05単独Colab（成功版）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb) | Cue対象38ペア、GitHub保存済み |
| 06 | 開発途中の旧ドラフトは[PR #34](https://github.com/ryouy/GraduationThesis/pull/34) | 本番Colab未完成、正式生成なし |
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
