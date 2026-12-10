# v0.100 Run: v0100-bg-integration-001

**本実験・準備：v0100-bg-integration-001**　｜　**完了工程：1 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-10T14:28:52.921564+00:00　｜　[manifest](../../../main_experiment/runs/v0100-bg-integration-001/manifest.json)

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

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 2, "x&#95;ranked": 2, "y&#95;ranked": 40}}, "x&#95;generated": 2, "x&#95;ranked": 2, "y&#95;eligible": 34, "y&#95;ranked": 40} ／ 再開位置 all ranked ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 0, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c01-02-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 0, "regenerated": 0, "rejected": 9}}, "regenerated": 0, "rejected": 9} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

[工程予定・Colab](../../../main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 25 X（計画値） | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 3,500 候補文（計画値） | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 600 採択Cue（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 1,250 入力（計画値） | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 1,250 入力（計画値） | 未開始 |
| 10 原回答生成 | GPU | 0 / 6,250 回答（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 6,250 回答（計画値） | 未開始 |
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

![カテゴリー別の正式採択数](./category_progress.svg)

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 海洋動物 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 楽器 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 家具 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 植物 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | 500 / 500 |
| API使用トークン | 198247 |
| API費用 USD | 0.048709290000000016 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 3951354 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（123ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 73,847 | 124,400 | 0.048709 | 0.023850 |

**Batch / Background：実行・送信確認中 10 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 113**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-696f298ae8dd08e0308c487d29cd3b76 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07aa6cff5a35b728006b1ab5d056ac87d0b16602df2d34b3d2 |
| 02&#95;probe&#95;text&#95;generation / bg-43d4a2698028c7fd2bbf58c4475df7f5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;064700ddc3bd4f88006b1ab5ce2ee887d08bd40290ca1d4025 |
| 02&#95;probe&#95;text&#95;generation / bg-cd2300c7cac60dcc81212035cfcaccdb | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d712c8ed8090160006b1ab5cc385c87d09aee89bd7c859be6 |
| 02&#95;probe&#95;text&#95;generation / bg-bf600beb38ddcd2a543e433a1abb5aa9 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b347548a97b43a9006b1ab5c80d8887d09f018b9a8ae48ce0 |
| 02&#95;probe&#95;text&#95;generation / bg-21f8e18b888321314775e7f3fc31ae2e | background | collected | 1 | 1 / 0 / 0 | resp&#95;03a96af0681f19b8006b1ab5c5d02887d0aab3c9dc188391c7 |
| 02&#95;probe&#95;text&#95;generation / bg-bab88e616cd144f6ab8c83275adc8899 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07e20868a5096f6e006b1ab5c3664887d0ac50be70a22b7944 |
| 02&#95;probe&#95;text&#95;generation / bg-d5b901cdcf931ae82e0a5a2139599311 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02508e2d7b1fb4e8006b1ab5c1443487d0bc2a39ccd349ac37 |
| 02&#95;probe&#95;text&#95;generation / bg-905f2a05a6d2751d2ff515defea20763 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0275a92d31ed01b7006b1ab5bf020087d09168872c5f57ea3d |
| 02&#95;probe&#95;text&#95;generation / bg-2d0177e4a95e2de30393f007d7eddbe2 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0dc9bd6cc5762057006b1ab5ca240c87d0b54285a6f86cbf52 |
| 02&#95;probe&#95;text&#95;generation / bg-2ff929af351baa51094b166566b14677 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a7ea5e71d815de8006b1ab514733487d0ad11bfb41a4ff8f6 |
| 02&#95;probe&#95;text&#95;generation / bg-877a689dfc03eb533b6cec9022431db2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f27bdb179a1d05b006b1ab5125fe087d0b74ef67e1e45b13f |
| 02&#95;probe&#95;text&#95;generation / bg-2e92cccb2bccde5fb2ca08212bd55e68 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0af5479b143d254b006b1ab510421887d096f0ad3f55f4c331 |
| 02&#95;probe&#95;text&#95;generation / bg-172f966e895cbb046535328ffe03acae | background | collected | 1 | 1 / 0 / 0 | resp&#95;090f56bd57695e1b006b1ab50e31cc87d0904dddf2596dd71c |
| 02&#95;probe&#95;text&#95;generation / bg-d7ff58ff0885278b1eb9effb5bd533f0 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0107a4394c8138c5006b1ab50c34b487d0b99b8536c2407149 |
| 02&#95;probe&#95;text&#95;generation / bg-d64e055735fcdb819dab68f32f948437 | background | collected | 1 | 1 / 0 / 0 | resp&#95;01bdcf026a603550006b1ab4d6c40487d0be06cc5638dd218e |
| 02&#95;probe&#95;text&#95;generation / bg-7f1ff5f5cbdd2741f05faf676e64e114 | background | collected | 1 | 1 / 0 / 0 | resp&#95;043e1683fcd08a66006b1ab4d4a68087d088969d1ff1415b56 |
| 02&#95;probe&#95;text&#95;generation / bg-9600e956721c3bc90d01ea43357ed0ed | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d8efcadcae692e9006b1ab4d2985887d0a3208c21d5c04d12 |
| 02&#95;probe&#95;text&#95;generation / bg-4f361e5ccfe1abe157e00d929eab081e | background | collected | 1 | 1 / 0 / 0 | resp&#95;049b38c0fbe909d5006b1ab4d09db087d088948b86a327bfec |
| 02&#95;probe&#95;text&#95;generation / bg-9fe884eaaffd4145e5b6844f90e54d6c | background | collected | 1 | 1 / 0 / 0 | resp&#95;03d79bcaadbc3fa1006b1ab4cea5d487d082c54d39e36227a6 |
| 02&#95;probe&#95;text&#95;generation / bg-ba8c26fcffe21a0876800eb529229689 | background | collected | 1 | 1 / 0 / 0 | resp&#95;08db0634148d7445006b1ab4cca40087d0b2df9a09eda4321a |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
