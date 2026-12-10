# v0.100 Run: v0100-bg-integration-001

**本実験・準備：v0100-bg-integration-001**　｜　**完了工程：1 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-10T14:07:11.343945+00:00　｜　[manifest](../../../main_experiment/runs/v0100-bg-integration-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 0, "generated": 20, "human&#95;wait": 0, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 20, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-02-10": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 0, "generated": 20, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}}, "regenerated": 0, "rejected": 0} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 22183 |
| API費用 USD | 0.005706050000000001 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 781663 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（43ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 7,350 | 14,833 | 0.005706 | 0.100205 |

**Batch / Background：実行・送信確認中 32 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 11**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-17173754450c30d16c2a36da3f65134b | background | queued | 1 | 0 / 0 / 0 | resp&#95;049bd5d7595511b4006b1ab20db24487d09e9f539912bd9117 |
| 02&#95;probe&#95;text&#95;generation / bg-7a7c123a54ae9e73b0e47245d7f079b9 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b4dbd1b10c509fb006b1ab20badcc87d0871e96b7c69f111b |
| 02&#95;probe&#95;text&#95;generation / bg-ee9c21a7f258f5cf842183e6b0c2569d | background | queued | 1 | 0 / 0 / 0 | resp&#95;0559433c69a05a06006b1ab209823487d08127dca7b9cb0390 |
| 02&#95;probe&#95;text&#95;generation / bg-95075dd4ca213cb91ba1e47afd3c037a | background | queued | 1 | 0 / 0 / 0 | resp&#95;08923b65d9792045006b1ab207168887d0aad08a5b590b6065 |
| 02&#95;probe&#95;text&#95;generation / bg-9f82ead498b07c86fb9043b4ecc9ecc4 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0038034ee6b6436d006b1ab204b34c87d0b925b763e7bb2eb8 |
| 02&#95;probe&#95;text&#95;generation / bg-c32ebff9de69891d6554874c65b2a56d | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0272b468fe236f96006b1ab0c685bc87d0aa2a5a319543e94f |
| 02&#95;probe&#95;text&#95;generation / bg-4b2b9adc4cd2df2b04667025e3955ed0 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0788b6ad4f44bdf9006b1ab0c4a1b887d0ba300e517ce0e64c |
| 02&#95;probe&#95;text&#95;generation / bg-edb365497141da0a850458c34c7d4522 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b3ff23af793db69006b1ab0c2b28887d0a417a01da1fd9d48 |
| 02&#95;probe&#95;text&#95;generation / bg-ffa9cc7c6147416d003299406b45eb84 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;072397892ef2033d006b1ab0c0ab1487d084ee0a29a0966ffd |
| 02&#95;probe&#95;text&#95;generation / bg-da711d198587af6ea0b5dd3e2121e500 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;062a47b30c630a19006b1ab0beadd887d0b50f29f8d3cefd90 |
| 02&#95;probe&#95;text&#95;generation / bg-6eea6ff69a913c9b32984c50f58f7e23 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;01674841d3a71745006b1ab0bc769087d0bdac342fd9aa0279 |
| 02&#95;probe&#95;text&#95;generation / bg-ab58d5467e2192842bd0ac57f0f4dbd8 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b7da46dd4fa5abd006b1ab0ba97cc87d0a98203c5e670e0a3 |
| 02&#95;probe&#95;text&#95;generation / bg-2d61fc778eb024c7293bdcfb379cd236 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f9da9ffc098990b006b1ab0b8643087d0a366c3d058bba328 |
| 02&#95;probe&#95;text&#95;generation / bg-e03481fde789006aa0911680f2c0bfd7 | background | collected | 1 | 1 / 0 / 0 | resp&#95;09bd3e304585f5ee006b1ab0b62afc87d08c906edaac47b1df |
| 02&#95;probe&#95;text&#95;generation / bg-76ae0f09b63ea7b585914c1859d1e4a3 | background | collected | 1 | 1 / 0 / 0 | resp&#95;08ff597ce9cf4d02006b1ab0b3bd1887d09da21587a1cf788f |
| 02&#95;probe&#95;text&#95;generation / bg-89d95e573a88ed028306330df7674228 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0bb31cf5ea6c08be006b1ab16003d887d09221e29cc90e6120 |
| 02&#95;probe&#95;text&#95;generation / bg-d7ff643df914f9071d1a62a36732ef03 | background | queued | 1 | 0 / 0 / 0 | resp&#95;05113be669e53b48006b1ab15e0e1487d0a5683ffc32f36d06 |
| 02&#95;probe&#95;text&#95;generation / bg-67e1d4a9c343b589381726a46657f9c2 | background | queued | 1 | 0 / 0 / 0 | resp&#95;00a8f0681e20b518006b1ab13530d487d0bd5f8ec6cf21994f |
| 02&#95;probe&#95;text&#95;generation / bg-5cf4b9290c51d1a0a9b7b0f140e328fe | background | queued | 1 | 0 / 0 / 0 | resp&#95;07b88a20ece612ba006b1ab1332a7887d0a41d781d2dd6cc6b |
| 02&#95;probe&#95;text&#95;generation / bg-cddab98425c9323303b3f1aaf5b870e7 | background | queued | 1 | 0 / 0 / 0 | resp&#95;094c11f71a46d33d006b1ab1312fa487d09708fd51eec88ac7 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
