# v0.100 Run: v0100-bg-integration-001

**本実験・準備：v0100-bg-integration-001**　｜　**完了工程：1 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-10T14:23:14.067220+00:00　｜　[manifest](../../../main_experiment/runs/v0100-bg-integration-001/manifest.json)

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
| API使用トークン | 125663 |
| API費用 USD | 0.032570650000000013 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 3107766 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（114ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 40,755 | 84,908 | 0.032571 | 0.083953 |

**Batch / Background：実行・送信確認中 35 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 79**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-696f298ae8dd08e0308c487d29cd3b76 | background | queued | 1 | 0 / 0 / 0 | resp&#95;07aa6cff5a35b728006b1ab5d056ac87d0b16602df2d34b3d2 |
| 02&#95;probe&#95;text&#95;generation / bg-43d4a2698028c7fd2bbf58c4475df7f5 | background | queued | 1 | 0 / 0 / 0 | resp&#95;064700ddc3bd4f88006b1ab5ce2ee887d08bd40290ca1d4025 |
| 02&#95;probe&#95;text&#95;generation / bg-cd2300c7cac60dcc81212035cfcaccdb | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d712c8ed8090160006b1ab5cc385c87d09aee89bd7c859be6 |
| 02&#95;probe&#95;text&#95;generation / bg-2d0177e4a95e2de30393f007d7eddbe2 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0dc9bd6cc5762057006b1ab5ca240c87d0b54285a6f86cbf52 |
| 02&#95;probe&#95;text&#95;generation / bg-bf600beb38ddcd2a543e433a1abb5aa9 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b347548a97b43a9006b1ab5c80d8887d09f018b9a8ae48ce0 |
| 02&#95;probe&#95;text&#95;generation / bg-21f8e18b888321314775e7f3fc31ae2e | background | queued | 1 | 0 / 0 / 0 | resp&#95;03a96af0681f19b8006b1ab5c5d02887d0aab3c9dc188391c7 |
| 02&#95;probe&#95;text&#95;generation / bg-bab88e616cd144f6ab8c83275adc8899 | background | queued | 1 | 0 / 0 / 0 | resp&#95;07e20868a5096f6e006b1ab5c3664887d0ac50be70a22b7944 |
| 02&#95;probe&#95;text&#95;generation / bg-d5b901cdcf931ae82e0a5a2139599311 | background | queued | 1 | 0 / 0 / 0 | resp&#95;02508e2d7b1fb4e8006b1ab5c1443487d0bc2a39ccd349ac37 |
| 02&#95;probe&#95;text&#95;generation / bg-905f2a05a6d2751d2ff515defea20763 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0275a92d31ed01b7006b1ab5bf020087d09168872c5f57ea3d |
| 02&#95;probe&#95;text&#95;generation / bg-c8220f976344ed668434b3d7b90b8ebc | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;01d9b767f1163c28006b1ab48b3fe087d0a66b426df4b402a7 |
| 02&#95;probe&#95;text&#95;generation / bg-5f3a3adab7e2eb64121b326600046afd | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;06c8ab9392d2a4db006b1ab4892ce087d0b2f89bcf4b784994 |
| 02&#95;probe&#95;text&#95;generation / bg-257a39b811442732c7bc674855372e36 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0467358bf53a09eb006b1ab4870d9887d0a2ce0308e93e1230 |
| 02&#95;probe&#95;text&#95;generation / bg-4ea8ebdd680505ed02937c05281060e8 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0b96dee94097ea2d006b1ab484ef1c87d0a933eb90063f541d |
| 02&#95;probe&#95;text&#95;generation / bg-745b16a08eb7820d31fa6becf207a536 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;02c32fe1efeaf53d006b1ab482df4487d09666bc110275a501 |
| 02&#95;probe&#95;text&#95;generation / bg-4910661636ed750c6d3d2605c5f06dab | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;04b5be46e49d3dba006b1ab480c81487d0affcc2cc10c0d8c2 |
| 02&#95;probe&#95;text&#95;generation / bg-09371ad70f8fce63915d394b6cce7a03 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0bf66af1023e6d55006b1ab47e974087d09a83bec69bf4d68b |
| 02&#95;probe&#95;text&#95;generation / bg-6132f5976470ba3c6f3413fd34fceae3 | background | collected | 1 | 1 / 0 / 0 | resp&#95;04210ccd9df3fa92006b1ab45763d887d0a2ce5b727a03e212 |
| 02&#95;probe&#95;text&#95;generation / bg-357c01b81c4451674a326272352a74ad | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b11112ba3bd0b45006b1ab455497487d0a83d0cf33c20d03a |
| 02&#95;probe&#95;text&#95;generation / bg-8816815ce3462b42ab91d8b2a2af6fb8 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e3bf43ab6cb93cb006b1ab452db7c87d08df219714bf82b86 |
| 02&#95;probe&#95;text&#95;generation / bg-d6ef7fd4d6ef6ac03667c0ebe739572f | background | collected | 1 | 1 / 0 / 0 | resp&#95;00d96a9a8984a4dd006b1ab450bf7c87d0b82ff36bca17286d |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
