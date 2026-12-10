# v0.100 Run: v0100-bg-integration-001

**本実験・準備：v0100-bg-integration-001**　｜　**完了工程：1 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-10T16:53:23.153137+00:00　｜　[manifest](../../../main_experiment/runs/v0100-bg-integration-001/manifest.json)

![フェーズ別の完了工程数](./phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 1 / 2 | 監査待ち |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（1 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 2 / 2 X候補 | 完了 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 監査待ち |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 2, "x&#95;ranked": 2, "y&#95;ranked": 40}}, "x&#95;generated": 2, "x&#95;ranked": 2, "y&#95;eligible": 34, "y&#95;ranked": 40} ／ 再開位置 all ranked ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 13, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 5, "status": "audit&#95;wait"}, "explore:c01-02-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 13, "regenerated": 0, "rejected": 9}}, "regenerated": 0, "rejected": 9} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 218589 |
| API費用 USD | 0.053194469999999994 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 7368249 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（123ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 83,256 | 135,333 | 0.053194 | 0.000000 |

**Batch / Background：実行・送信確認中 0 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 123**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-d28757540b426c18e0f662d0fb03ece5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07a60c6b199f7381006b1ab613048c87d08623dc4d7e7f43a5 |
| 02&#95;probe&#95;text&#95;generation / bg-c828287f114c9e0ff9b0bbe82f4c05d3 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0646a9a97a042b50006b1ab60ee64887d0919fb762a7794dc0 |
| 02&#95;probe&#95;text&#95;generation / bg-97a003e357796299da3a23249221cc8d | background | collected | 1 | 1 / 0 / 0 | resp&#95;034d67baa295a476006b1ab6170e5887d08f2c05e33d47e7f7 |
| 02&#95;probe&#95;text&#95;generation / bg-966811133c51dd88c37347cda020c80f | background | collected | 1 | 1 / 0 / 0 | resp&#95;042f6116095c20e9006b1ab615015487d083f7e2483d7bc431 |
| 02&#95;probe&#95;text&#95;generation / bg-76abef1ad3fabf48c97b633b434d78ab | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e3de939f7fe3c4f006b1ab610fb3087d08e357bdd2b687768 |
| 02&#95;probe&#95;text&#95;generation / bg-6b252007ecf42ebd75db5e71ddee4827 | background | collected | 1 | 1 / 0 / 0 | resp&#95;066631f3b2e2679c006b1ab618f4f887d09df6d0cda96c13a8 |
| 02&#95;probe&#95;text&#95;generation / bg-54dc2fcbb251376a21b0335a2cacfca9 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0431ee0fcb935f53006b1ab60cb07087d0a7ae17d05da1bb5d |
| 02&#95;probe&#95;text&#95;generation / bg-5456d08d2e5685eebd81379b47063277 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0509c97c6d6be36a006b1ab61afd4487d089558d1ae46ede81 |
| 02&#95;probe&#95;text&#95;generation / bg-44702ca6d1012cbcd09e4eb0fd52410a | background | collected | 1 | 1 / 0 / 0 | resp&#95;0dac34983106f0c3006b1ab60a9d8c87d0aa2026e3472f616f |
| 02&#95;probe&#95;text&#95;generation / bg-2d0177e4a95e2de30393f007d7eddbe2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0dc9bd6cc5762057006b1ab5ca240c87d0b54285a6f86cbf52 |
| 02&#95;probe&#95;text&#95;generation / bg-696f298ae8dd08e0308c487d29cd3b76 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07aa6cff5a35b728006b1ab5d056ac87d0b16602df2d34b3d2 |
| 02&#95;probe&#95;text&#95;generation / bg-43d4a2698028c7fd2bbf58c4475df7f5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;064700ddc3bd4f88006b1ab5ce2ee887d08bd40290ca1d4025 |
| 02&#95;probe&#95;text&#95;generation / bg-cd2300c7cac60dcc81212035cfcaccdb | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d712c8ed8090160006b1ab5cc385c87d09aee89bd7c859be6 |
| 02&#95;probe&#95;text&#95;generation / bg-bf600beb38ddcd2a543e433a1abb5aa9 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b347548a97b43a9006b1ab5c80d8887d09f018b9a8ae48ce0 |
| 02&#95;probe&#95;text&#95;generation / bg-21f8e18b888321314775e7f3fc31ae2e | background | collected | 1 | 1 / 0 / 0 | resp&#95;03a96af0681f19b8006b1ab5c5d02887d0aab3c9dc188391c7 |
| 02&#95;probe&#95;text&#95;generation / bg-bab88e616cd144f6ab8c83275adc8899 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07e20868a5096f6e006b1ab5c3664887d0ac50be70a22b7944 |
| 02&#95;probe&#95;text&#95;generation / bg-d5b901cdcf931ae82e0a5a2139599311 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02508e2d7b1fb4e8006b1ab5c1443487d0bc2a39ccd349ac37 |
| 02&#95;probe&#95;text&#95;generation / bg-905f2a05a6d2751d2ff515defea20763 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0275a92d31ed01b7006b1ab5bf020087d09168872c5f57ea3d |
| 02&#95;probe&#95;text&#95;generation / bg-2ff929af351baa51094b166566b14677 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a7ea5e71d815de8006b1ab514733487d0ad11bfb41a4ff8f6 |
| 02&#95;probe&#95;text&#95;generation / bg-877a689dfc03eb533b6cec9022431db2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f27bdb179a1d05b006b1ab5125fe087d0b74ef67e1e45b13f |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
