# MASTER｜正式本実験の管理

研究者の2026-12-15指示に従い、[確定プロトコル v1.0](../docs/main_experiment_protocol_v1_0.md)と[実行手順](../main_experiment/V0100_START.md)を優先する。正式runは `v0100-bg-main-001`。独立した試験runの再開・完了・追加試験を開始条件にしない。

- 01/02の正式生成を最優先。API予算20 USD、実単価・枠・他writer停止を実行者が確認。
- 03〜07、08〜12は不足実装のみ担当に委任し、入出力・既存品質・固定コード・保存契約を維持。
- 承認済み文・Cue・独立評価・全候補BH・凍結を通過してから主実験を実行。技術的な不整合は該当箇所だけ修正。
- 旧runの再開や再送・削除・上書きは禁止。別runの記録を正式進捗に混ぜない。
- [STATUS](STATUS.md) と [DEPENDENCIES](DEPENDENCIES.md)、担当PR、正式manifestを照合。開発完了と実測結果は区別する。
- 担当PRは差分を確認してマージ。共有契約の変更はMASTER承認を得る。mainへの直接push・force pushを避ける。
- 有料APIは明示的開始操作、GPU/CPUの正式実行は必要入力が保存された後に行う。
