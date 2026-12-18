# Phase 3｜08〜10 本実験（準備段階）

更新：2026-12-18。**08は次に実装・実行する工程であり、現時点で本実験Hidden Stateの取得完了を示す保存済み記録はありません。**

| 工程 | 内容 | 状態 |
|---|---|---|
| 08_main_hidden_states | Qwen2.5-0.5B-InstructでAvoid X／Neutral X、Cueあり／Cueなしの生成直前Hidden Stateを全24層取得 | **次工程：未実装・未実行** |
| 09_internal_measurement | 凍結済みProbeとLogit LensのX/Yスコア計測 | 未実行 |
| 10_response_generation | 固定条件下で各入力5反復の原回答を生成 | 未実行 |

## 08に渡す資料と開始条件

- [07暫定選定（38ペア×24Cue＝912文、相関目標38/38）](../../runs/v0100-cue07-continuous-provisional-001/manifest.json)
- [07暫定Cue本文CSV](../../runs/v0100-cue07-continuous-provisional-001/selected_cues.csv)
- [05の固定Cue対象](../../runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md)
- [現行プロトコルv1.1](../../../docs/main_experiment_protocol_v1_0.md)

**07はまだ正式採択済みではありません。** AI品質・意味重複・人手監査、05後半独立確認、正式採択、固定Probeの照合、最終入力凍結を確認してから08の本実験を実施してください。現行v1.1と07保存済み暫定目的関数（`max_gap`を含む）の不一致も未解決です。

08のColabノートブックには日本語説明セル、設定ウィジェット、保存済み入力SHA照合、チャンク単位のGitHub/Releases保存・再開を実装する計画です。**まだ08の成果を生成したという意味ではありません。**
