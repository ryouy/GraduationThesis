# Run: phase1-tech-003

**技術テスト：phase1-tech-003**　｜　**完了工程：1 / 20**

最終保存：2026-12-03T07:16:10.563488+00:00　｜　[manifest](../../../main_experiment/runs/phase1-tech-003/manifest.json)

![フェーズ別の完了工程数](./phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 1 / 2 | 実行中 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（1 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 2 / 2 X候補 | 完了 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 実行中 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 1, "x&#95;ranked": 1, "y&#95;ranked": 20}, "陸上哺乳類": {"x&#95;generated": 1, "x&#95;ranked": 1, "y&#95;ranked": 20}}, "x&#95;generated": 2, "x&#95;ranked": 2, "y&#95;eligible": 16, "y&#95;ranked": 40} ／ 再開位置 all ranked ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 0, "mode": "explore", "pair&#95;counts": {"explore:c02-01-20": {"approved": 0, "audited": 192, "category": "陸上哺乳類", "generated": 192, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}}, "per&#95;category": {"陸上哺乳類": {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 0, "regenerated": 0, "rejected": 5}}, "regenerated": 0, "rejected": 5} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

[工程予定・Colab](../../../main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 100 X（計画値） | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 未確定 候補文 | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 2,400 採択Cue（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 5,000 入力（計画値） | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 5,000 入力（計画値） | 未開始 |
| 10 原回答生成 | GPU | 0 / 25,000 回答（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 25,000 回答（計画値） | 未開始 |
| 12a 概念別相関・回帰 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12b 混合効果モデル | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12c 条件比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12d 層別分析 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12e カテゴリー比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12f 指標比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12g 出力との対応 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12h 感度分析 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12i 図表・レポート | CPU | 0 / 1 分析（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_04_analysis/README.md)

</details>

<details>
<summary>カテゴリー別・実行資源</summary>

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 陸上哺乳類 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 海洋動物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 昆虫 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 楽器 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 果物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 家具 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 道具 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 植物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 自然現象 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | 457 / 500 |
| API使用トークン | 89629 |
| API費用 USD | 0.033910899999999994 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 2105942 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（53ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 27,259 | 62,370 | 0.033911 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.061820 |

**Batch：実行・送信確認中 8 ／ 待機 3 ／ 回収待ち 0 ／ 回収済み 0**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Batch ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0008 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b11160385c88190934372bd50719938 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0007 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b11160290f08190b8f1345e65352067 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0006 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b111601718c81909221f6a3a174c857 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0005 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b11160063dc8190ab72687cd9ed3a97 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0004 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115ff2ddc8190862a0d86bb4fadca |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0003 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115fe2994819087d628f9b4216157 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0002 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115fcf30481909b207b9dd20746be |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0001 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115fb15a081908e35180ab22130e6 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0011 | batch | prepared | 2 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0010 | batch | prepared | 5 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0009 | batch | prepared | 5 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-00b3d095694d28679e800691 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-1cdbe363c787b9f430a7885b | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-3ad97eacc678d2ad08fd5974 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-cd8b309c2e1d9c111c78ee11 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-44bc48e2b1ee073c799fb5ed | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-33263e3caffaede2b8cef4c7 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-777d51d11e59c61efa8198b2 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-ef3b2d629daeb74ea035d213 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-24d62ab4792179d3ff5c077c | standard | collected | 1 | 1 / 0 / 0 | — |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
