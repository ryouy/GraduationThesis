# Phase 2｜03〜07 実行入口と進捗

**更新：2026-12-18。06の候補生成、06.5の追加生成、07の数値選定がGitHubへ保存済みです。** 次は07の正式監査・選定仕様の整合性確認、05後半の独立確認と正式採択、08の準備です。

## 確認できた成果（GitHub保存済み）

| 工程 | 保存結果 | 状態 |
|---|---|---|
| 03 | [全24層Hidden State](../../runs/v0100-gpu03-12b0d76aeee9793fc6d6a6ff/progress.md)、3,648文 | 探索完了 |
| 04 | [探索Probe](../../runs/v0100-cpu04-bdbbfea8e88e670c44643aaf/progress.md)、38ペア×24層＝912層 | 探索完了 |
| 05前半 | [Cue対象38ペア](../../runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md) | 引継ぎ完了、正式採択前 |
| 06 | [候補export manifest](../../runs/v0100-cue06-local-dbfaf57b4d62cb129aa29bd8/exports/manifest.json)：5,320件 | 生成・GitHub保存完了、未監査 |
| 06.5 | [追加候補report](../../runs/v0100-cue065-round01-001/augmentation/report.json)：1,140件 | 追加生成・GitHub保存完了、未監査 |
| 07 | [暫定選定manifest](../../runs/v0100-cue07-continuous-provisional-001/manifest.json)、[採択Cue 912文](../../runs/v0100-cue07-continuous-provisional-001/selected_cues.csv)、[診断](../../runs/v0100-cue07-continuous-provisional-001/diagnostics.csv) | **38ペア×24文、Spearman目標38/38達成。暫定数値選定完了** |
| 05後半・正式採択 | 未保存 | Cue正式監査、独立確認、BH補正、凍結が必要 |
| 08 | [次工程案内](../phase_03_inference/README.md) | まだ未着手 |

## 07完了の意味と残課題

07で**数値的なCue組合せの選定は完了し、GitHub上に成果物があります**。関連Cue20（4タイプ×各5）＋無関係4を38ペア分、計912文。全38ペアで記録上の `|Spearman(dX,dY)| ≤ 0.30` を満たしています。ただし、この成果物は`selection_status=provisional`、`formal_adopted=false`であり、manifestでも以下を明記しています。

- `ai_quality_audit_complete=false`
- `semantic_duplicate_audit_complete=false`
- `human_audit_complete=false`

また、この保存済みrunは `selection_method=continuous_dx_v1`、目的関数が `rho_penalty + coverage + max_gap` です。**現行プロトコルv1.1ではdXの最大ギャップを最適化しない方針**なので、今回の912文を「v1.1最終版」とする前にその差分の再照合が必要です。機械検査PASSのみをAI/人手承認と扱いません。

## 使用入口

- [01〜07 Colab再現版（新規7本）](../reproducible_colab/README.md)：日本語説明セル、設定ウィジェット、初期実行OFF。**全7工程の連続実走テストは未実施**。
- [03＋04 統合Colab固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb)：03/04の実績に対応。
- [05 固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb)：05前半の実績に対応。
- [06 の旧実行入口](06_cue_generation_local_github_v0100.ipynb)、[06.5 追加生成入口](06_5_cue_augmentation_colab_v0100_sync30.ipynb)、[07 連続dX選定入口](07_cue_selection_continuous_dx_v11_colab.ipynb)：開発・実験手順の履歴として保持。

**08実行前**に対象ペアの正式採択・Cue監査・入力凍結・固定Probe参照がそろっていることを確認し、そろわない場合は正式本実験を開始しません。

研究設計：[現行プロトコルv1.1](../../../docs/main_experiment_protocol_v1_0.md)。[02〜05の歴史的実績](../../COMPLETED_RUNS_02_05.md)も残しています。
