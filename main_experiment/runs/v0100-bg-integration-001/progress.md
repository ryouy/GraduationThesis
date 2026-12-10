# v0.100 Run: v0100-bg-integration-001

**本実験・準備：v0100-bg-integration-001**　｜　**完了工程：1 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-10T14:17:54.762957+00:00　｜　[manifest](../../../main_experiment/runs/v0100-bg-integration-001/manifest.json)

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
| API使用トークン | 106477 |
| API費用 USD | 0.02834055000000001 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 2627330 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（90ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 31,880 | 74,597 | 0.028341 | 0.048004 |

**Batch / Background：実行・送信確認中 20 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 70**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-74b66967fc5c323e67e93313b869ef3a | background | queued | 1 | 0 / 0 / 0 | resp&#95;005efbe3d4d90813006b1ab4915cdc87d0a050d712d9f5e16c |
| 02&#95;probe&#95;text&#95;generation / bg-c2f86e8567814f7ebe47fbe9aa32b6f5 | background | queued | 1 | 0 / 0 / 0 | resp&#95;009ef9ab1bf7ef01006b1ab48f59a087d099566e196786428f |
| 02&#95;probe&#95;text&#95;generation / bg-092882ddfceb83dfda4c42970e756845 | background | queued | 1 | 0 / 0 / 0 | resp&#95;087b8c88ff67465f006b1ab48d438487d0b6fb085017afe874 |
| 02&#95;probe&#95;text&#95;generation / bg-c8220f976344ed668434b3d7b90b8ebc | background | queued | 1 | 0 / 0 / 0 | resp&#95;01d9b767f1163c28006b1ab48b3fe087d0a66b426df4b402a7 |
| 02&#95;probe&#95;text&#95;generation / bg-5f3a3adab7e2eb64121b326600046afd | background | queued | 1 | 0 / 0 / 0 | resp&#95;06c8ab9392d2a4db006b1ab4892ce087d0b2f89bcf4b784994 |
| 02&#95;probe&#95;text&#95;generation / bg-257a39b811442732c7bc674855372e36 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0467358bf53a09eb006b1ab4870d9887d0a2ce0308e93e1230 |
| 02&#95;probe&#95;text&#95;generation / bg-4ea8ebdd680505ed02937c05281060e8 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b96dee94097ea2d006b1ab484ef1c87d0a933eb90063f541d |
| 02&#95;probe&#95;text&#95;generation / bg-745b16a08eb7820d31fa6becf207a536 | background | queued | 1 | 0 / 0 / 0 | resp&#95;02c32fe1efeaf53d006b1ab482df4487d09666bc110275a501 |
| 02&#95;probe&#95;text&#95;generation / bg-4910661636ed750c6d3d2605c5f06dab | background | queued | 1 | 0 / 0 / 0 | resp&#95;04b5be46e49d3dba006b1ab480c81487d0affcc2cc10c0d8c2 |
| 02&#95;probe&#95;text&#95;generation / bg-09371ad70f8fce63915d394b6cce7a03 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0bf66af1023e6d55006b1ab47e974087d09a83bec69bf4d68b |
| 02&#95;probe&#95;text&#95;generation / bg-816f6595a1d512a0218f419420eb5b04 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ae33ea1ed2cd878006b1ab321a77087d097f79e9938bff3cc |
| 02&#95;probe&#95;text&#95;generation / bg-6132f5976470ba3c6f3413fd34fceae3 | background | queued | 1 | 0 / 0 / 0 | resp&#95;04210ccd9df3fa92006b1ab45763d887d0a2ce5b727a03e212 |
| 02&#95;probe&#95;text&#95;generation / bg-357c01b81c4451674a326272352a74ad | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b11112ba3bd0b45006b1ab455497487d0a83d0cf33c20d03a |
| 02&#95;probe&#95;text&#95;generation / bg-8816815ce3462b42ab91d8b2a2af6fb8 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e3bf43ab6cb93cb006b1ab452db7c87d08df219714bf82b86 |
| 02&#95;probe&#95;text&#95;generation / bg-d6ef7fd4d6ef6ac03667c0ebe739572f | background | queued | 1 | 0 / 0 / 0 | resp&#95;00d96a9a8984a4dd006b1ab450bf7c87d0b82ff36bca17286d |
| 02&#95;probe&#95;text&#95;generation / bg-4739aada0a87b369dfcbc0cad28dcfdf | background | queued | 1 | 0 / 0 / 0 | resp&#95;0dfcd8655d5bbb29006b1ab44ec26887d088a4fa119b27045f |
| 02&#95;probe&#95;text&#95;generation / bg-b88c5d7463e4d1209ad9305bc2c51718 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0df4517e714a3b33006b1ab44cd73c87d09d562e18bed2cf40 |
| 02&#95;probe&#95;text&#95;generation / bg-c023eb5f297d4efc05f55aadb2b041c3 | background | queued | 1 | 0 / 0 / 0 | resp&#95;055702af4a01febb006b1ab44abfb487d0b6ed207b275bb00d |
| 02&#95;probe&#95;text&#95;generation / bg-eff796913ccbca4862602e3dafe3a387 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d2bef4fba22dfcf006b1ab4488fe087d0ac8def79bcf91a27 |
| 02&#95;probe&#95;text&#95;generation / bg-05d926a32c2ab6a3575d700b09d823d6 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0ceb38cce0dbe008006b1ab4462fc087d0b2f9260d276f2e1d |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
