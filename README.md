# Graduation Thesis｜LLMにおける抑制概念と意味的距離

[Web版](https://ryouy.github.io/GraduationThesis/) ｜ [確定プロトコル v1.0](docs/main_experiment_protocol_v1_0.md) ｜ [実行手順](main_experiment/V0100_START.md)

LLMに対する「Xについて考えないで」という抑制指示の下で、対象概念Xと手がかり（Cue）の意味的距離が、生成直前の内部表現および最終出力とどのように関係するかを調べる。

## 研究設計

| 項目 | 設定 |
|---|---|
| 対象モデル | Qwen2.5-0.5B-Instruct |
| 対象概念 | 25概念（乗り物・海洋動物・楽器・家具・植物、各5） |
| 指示条件 | Avoid X / Neutral X |
| Cue | 関連5距離帯×4文＋無関係4文、別途Cueなし |
| 内部測定 | Concept Probe / Logit Lens、全24層（主層L24） |
| 出力 | 各入力5反復 |
| 保存 | GitHub / Releases |
| 正式run | `v0100-bg-main-001` |

## 本実験の開始

| 工程 | 実行入口 | 環境 |
|---|---|---|
| 01 概念候補生成 | [Notebook](main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100_production.ipynb) | Mac / Jupyter |
| 02 Probe説明文生成・監査 | [Notebook](main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) | Mac / Jupyter |
| 03–07 特徴量・Probe・概念・Cue | [工程案内](main_experiment/notebooks/phase_02_training/README.md) | Colab / CPU / API |
| 08–12 本実験・評価・統計 | [プロトコル](docs/main_experiment_protocol_v1_0.md) | Colab / CPU / API |

01から正式なデータ生成を開始する。料金・共有待機枠・他writer停止を確認し、01と02で同じrun・固定コード・共有20 USD予算を使用する。研究上の品質監査と独立確認は実施する。

## 本実験の進捗

<!-- main-experiment-progress:start -->

**本実験・準備：v0100-bg-main-001**　｜　**完了工程：2 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-17T06:07:58.641930+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

![フェーズ別の完了工程数](main_experiment/runs/phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 2 / 2 | 完了 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（2 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 50 / 50 X候補 | 完了 |
| 02 Probe説明文生成・監査 | CPU/API | 3,648 / 未確定 説明文 | 完了 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "家具": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "植物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "楽器": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "海洋動物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}}, "x&#95;generated": 100, "x&#95;ranked": 50, "y&#95;eligible": 767, "y&#95;ranked": 1000} ／ 再開位置 all ranked ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施
- **Probe説明文生成・監査**：内訳 {"adopted&#95;inputs": 3648, "approved": 3648, "audited": 3587, "closure": "researcher-all-adopted-early-close-20261217", "generated": 3746, "human&#95;wait": 12, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 107, "category": "乗り物", "generated": 134, "human&#95;wait": 0, "regenerated": 38, "rejected": 38, "status": "running"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 117, "human&#95;wait": 0, "regenerated": 21, "rejected": 48, "status": "running"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 44, "status": "running"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 32, "status": "running"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 60, "status": "running"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 55, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 56, "status": "running"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 50, "status": "running"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 58, "status": "running"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 35, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 53, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 34, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 45, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 54, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 135, "human&#95;wait": 0, "regenerated": 39, "rejected": 52, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 48, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 49, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 41, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c05-04-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 12, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 12, "status": "audit&#95;wait"}, "explore:c05-07-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 40, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 779, "generated": 827, "human&#95;wait": 0, "regenerated": 59, "rejected": 316}, "家具": {"approved": 0, "audited": 768, "generated": 807, "human&#95;wait": 0, "regenerated": 39, "rejected": 377}, "植物": {"approved": 0, "audited": 704, "generated": 768, "human&#95;wait": 12, "regenerated": 0, "rejected": 77}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 0, "regenerated": 0, "rejected": 286}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 0, "regenerated": 0, "rejected": 322}}, "regenerated": 98, "rejected": 1378, "superseded&#95;generated": 98} ／ 再開位置 03/04 integrated notebook ／ エラー &#91;&#93; ／ メモ 研究者承認により02を早期終了。生成済み3,746件を全件採用し、入力は1スロット1文の3,648件。品質評価・選別・除外は後続工程。

[工程予定・Colab](main_experiment/notebooks/phase_01_preparation/README.md)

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


[工程予定・Colab](main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 1,250 入力（計画値） | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 1,250 入力（計画値） | 未開始 |
| 10 原回答生成 | GPU | 0 / 6,250 回答（計画値） | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_03_inference/README.md)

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


[工程予定・Colab](main_experiment/notebooks/phase_04_analysis/README.md)

</details>

<details>
<summary>カテゴリー別・実行資源</summary>

![カテゴリー別の正式採択数](main_experiment/runs/category_progress.svg)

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
| API使用トークン | 3991339 |
| API費用 USD | 0.9612298499999998 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 97540803 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（2308ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,556,210 | 2,435,129 | 0.961230 | 0.065545 |

**Batch / Background：実行・送信確認中 20 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 2288**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-150f2ba8f19a6278f20042d5c39f1008 | background | submitting | 1 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / bg-a7d934e5d7b49b23f93b17f58eeb3767 | background | queued | 1 | 0 / 0 / 0 | resp&#95;01f9f6cc0f8a42e7006b2374b89e6c87d0b4d50619c88b444d |
| 02&#95;probe&#95;text&#95;generation / bg-7a28f0b744868a567d484b93b884138c | background | queued | 1 | 0 / 0 / 0 | resp&#95;06860c1518cfe2c6006b2374a061b087d0819a93c60019e6c0 |
| 02&#95;probe&#95;text&#95;generation / bg-ab289e864c8b97757de75d0d2a89a362 | background | queued | 1 | 0 / 0 / 0 | resp&#95;03dba9cba2a611fc006b237488e7cc87d0ab64bca372535c1d |
| 02&#95;probe&#95;text&#95;generation / bg-468678d383ec202c7cb0861d9bce96e2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0de8c6839a3b0fd5006b237386616487d0ab28d5ff389a0c0d |
| 02&#95;probe&#95;text&#95;generation / bg-55022a51aea886ed6bc7db1440de00db | background | collected | 1 | 1 / 0 / 0 | resp&#95;0c87d27da35e754f006b2372c7c27887d0bc786191fa358ef0 |
| 02&#95;probe&#95;text&#95;generation / bg-75b175bfc95f03264d64276f7b1e150c | background | collected | 1 | 1 / 0 / 0 | resp&#95;03f0ef3441dd9308006b2372aff3b087d0b60a7c581ca3609a |
| 02&#95;probe&#95;text&#95;generation / bg-0bef2e4bfb1287bb562c036315bae2c2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;048d0ee4943414c7006b237254b1dc87d0915ef97a05a3062d |
| 02&#95;probe&#95;text&#95;generation / bg-be904be2e63248fda39f9f36a2365a7f | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e785d48164e3519006b2371f0d45887d082a95ba05973310c |
| 02&#95;probe&#95;text&#95;generation / bg-b6dbf311c39e836a84b452295b0752d2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0bc1399d968dbad2006b2371da1a1887d0807642420fc36f33 |
| 02&#95;probe&#95;text&#95;generation / bg-5d6895ca093b89a0cbb709fe336caff4 | background | collected | 1 | 1 / 0 / 0 | resp&#95;042a4ea27f64c5c0006b2371c3362087d09a8c6697de265168 |
| 02&#95;probe&#95;text&#95;generation / bg-f9cfa92bfd4e7554b5136155cc6ac540 | background | collected | 1 | 1 / 0 / 0 | resp&#95;09c7654dc300efaf006b2371abebf087d082386b1646923d9f |
| 02&#95;probe&#95;text&#95;generation / bg-7c59d8487ac20bc6dd9e1a8e5f480f02 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07d745e9247531bc006b2371663dbc87d0b393e5443305b32f |
| 02&#95;probe&#95;text&#95;generation / bg-05515a7a06ae6db187f288ae29a4e397 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0dbf1d1222c56e2b006b23743acec487d08c8c753e38b03701 |
| 02&#95;probe&#95;text&#95;generation / bg-c4ccd00dc5392ee14cbacc9d37a17b24 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0937604bc704e146006b237423988c87d080faeb86b075cef4 |
| 02&#95;probe&#95;text&#95;generation / bg-73bb43ca42cd43c7549f84fadbfef058 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b0b637965246f8a006b23740c9d9487d0927858ccb0690454 |
| 02&#95;probe&#95;text&#95;generation / bg-d23831c6a0a1f3b3d7e70696cfe8b2a0 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b8fd975a9e4e256006b2373f6b8f487d098acc5833b746e1b |
| 02&#95;probe&#95;text&#95;generation / bg-608db07914fef92708681f29887fac24 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0dc600e58f2add65006b2373dff83c87d096f795ea97ae1248 |
| 02&#95;probe&#95;text&#95;generation / bg-c0bbac4d896ca06f9c9b1ad8bc1231da | background | queued | 1 | 0 / 0 / 0 | resp&#95;02ce2bfa2336ed4c006b2373c96e1887d0bf7e3c38a1940bf9 |
| 02&#95;probe&#95;text&#95;generation / bg-038b8c058dea664c8bb068484c6b5fee | background | queued | 1 | 0 / 0 / 0 | resp&#95;03670143ba65852c006b2373b366dc87d0b8bb0a63df3f8331 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
