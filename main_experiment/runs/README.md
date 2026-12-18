# 本実験run保存領域（研究データ・削除禁止）

このフォルダは**実験データの正本**です。単なる一時ファイルではありません。manifest、checkpoints、raw responses、監査とGitHub Releasesの資産は破棄しないでください。

## 01〜05の保存済みrun

| 工程 | run |
|---|---|
| 01・02 | [`v0100-bg-main-001`](v0100-bg-main-001/progress.md) |
| 03 | [`v0100-gpu03-12b0d76aeee9793fc6d6a6ff`](v0100-gpu03-12b0d76aeee9793fc6d6a6ff/progress.md) |
| 04 | [`v0100-cpu04-bdbbfea8e88e670c44643aaf`](v0100-cpu04-bdbbfea8e88e670c44643aaf/progress.md) |
| 05前半 | [`v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e`](v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md) |

## 06〜07の生成候補と暫定成果

| 工程 | run | 確認済み件数 | 扱い |
|---|---|---:|---|
| 06 | [初期Cue export](v0100-cue06-local-dbfaf57b4d62cb129aa29bd8/exports/manifest.json) | 5,320候補 | 生成済み・未承認 |
| 06.5 | [追加Cue](v0100-cue065-round01-001/augmentation/report.json) | 1,140候補 | 生成済み・未承認 |
| 07 | [連続dX暫定選定](v0100-cue07-continuous-provisional-001/manifest.json) | 38ペア、912Cue | 数値選定完了・監査/凍結未完了 |

07の保存済み目的関数は `rho_penalty + coverage + max_gap` であり、v1.1の距離分布を選定条件にしない原則との照合が残ります。08の正式入力として使うには別途承認が必要です。

[固定コミットと継承方法](../COMPLETED_RUNS_02_05.md)

`phase1-tech-*`、`effort-tech-*`、`v0100-provisional-*`などは技術試験・暫定結果です。正式結果と混同しないでください。ただし復旧・比較・監査で参照される可能性があるため、この整理では削除していません。
