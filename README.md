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

**本実験・準備：v0100-bg-main-001**　｜　**完了工程：1 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-16T17:44:54.461450+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

![フェーズ別の完了工程数](main_experiment/runs/phase_progress.svg)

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
| 01 X/Y候補・距離・順位 | CPU/API | 50 / 50 X候補 | 完了 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 実行中 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "家具": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "植物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "楽器": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "海洋動物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}}, "x&#95;generated": 100, "x&#95;ranked": 50, "y&#95;eligible": 767, "y&#95;ranked": 1000} ／ 再開位置 all ranked ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 2424, "generated": 2508, "human&#95;wait": 148, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 7, "status": "audit&#95;wait"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 6, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 9, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 15, "status": "audit&#95;wait"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 9, "status": "audit&#95;wait"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 32, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 12, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 59, "regenerated": 0, "rejected": 26}, "家具": {"approved": 0, "audited": 320, "generated": 396, "human&#95;wait": 13, "regenerated": 0, "rejected": 8}, "植物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 43, "regenerated": 0, "rejected": 29}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 33, "regenerated": 0, "rejected": 41}}, "regenerated": 0, "rejected": 104} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 2856707 |
| API費用 USD | 0.6861217300000007 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 59060476 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（1622ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,120,449 | 1,736,258 | 0.686122 | 0.115292 |

**Batch / Background：実行・送信確認中 42 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 1580**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-6183156e176235c28f800c147d6601b0 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0c458ffe838be2af006b22ce14a62887d0b7d87ff01afa7250 |
| 02&#95;probe&#95;text&#95;generation / bg-14cd2ad2d92d00028106c3df6662cee3 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0cdd35c900e5555e006b22cccb6f2c87d093b163b309b72c47 |
| 02&#95;probe&#95;text&#95;generation / bg-b23dc5a1eb8551691544eec99fba39f9 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0586c3ef48554376006b22ccbaf00087d0ac368afaf5f44a82 |
| 02&#95;probe&#95;text&#95;generation / bg-dae77c6ec60673626afc66222d42548e | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0e3b5c70fd8a7c87006b22cca9eb6087d096796f7ab7eacf80 |
| 02&#95;probe&#95;text&#95;generation / bg-30c37ab844a6af6301162725c5893683 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;05dc7e3c396d8103006b22cc6a22dc87d0aeab35390dba417f |
| 02&#95;probe&#95;text&#95;generation / bg-c9b9746b9c401001246b3ff1d5a60d98 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0e525e1d4fda9071006b22cc59c96c87d0833f8ca6566a40b0 |
| 02&#95;probe&#95;text&#95;generation / bg-be3036cf3a4fc5d9e71fcd08ef009039 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;014c34373563c7bf006b22cc48e60887d09b24d9033cbe0898 |
| 02&#95;probe&#95;text&#95;generation / bg-7f6089f7dd6d6cdd5355a6bb7d173818 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0477ff5dd4919bb9006b22ca63843087d08daaf79d13b425ca |
| 02&#95;probe&#95;text&#95;generation / bg-7a11c797afe32250aa4aa510f40fb6ed | background | collected | 1 | 1 / 0 / 0 | resp&#95;0abbe0891d3d5174006b22ca42338487d090ca2b46194e0210 |
| 02&#95;probe&#95;text&#95;generation / bg-ba27df318db860c778c63c17d5c01c6d | background | queued | 1 | 0 / 0 / 0 | resp&#95;019d313a3e5e4d1f006b22cdd3a0b487d09f61e8cac5ce1671 |
| 02&#95;probe&#95;text&#95;generation / bg-dbc6cc754b46e03e7982e403db3e2140 | background | queued | 1 | 0 / 0 / 0 | resp&#95;03f309543a0a1e21006b22cdc341d487d0a2bd976bd7c7eb2a |
| 02&#95;probe&#95;text&#95;generation / bg-226e05c5ebe3553370c70c923645cfdc | background | queued | 1 | 0 / 0 / 0 | resp&#95;0fa1e2f66bcb1ceb006b22cdb2ed3087d0825f6a7c4575a5d2 |
| 02&#95;probe&#95;text&#95;generation / bg-132758f8b38448bf34a64e232353f09d | background | queued | 1 | 0 / 0 / 0 | resp&#95;0384363e115f7a4d006b22cda2472087d0b50a4d4b9c3ed517 |
| 02&#95;probe&#95;text&#95;generation / bg-0ea37e6d32d4be342d1d5b049b284e2f | background | queued | 1 | 0 / 0 / 0 | resp&#95;07ec5ddb1ede138e006b22cd8ff68087d0aaccbb4d04388fc1 |
| 02&#95;probe&#95;text&#95;generation / bg-8d73eea8c3e6657910064a7e3f56decc | background | queued | 1 | 0 / 0 / 0 | resp&#95;04c7a0f46e62fb29006b22cd7fae4487d094539a83973ab67b |
| 02&#95;probe&#95;text&#95;generation / bg-4508250a2ef72ff3adc986900929e3e6 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;06988f953b83b2c6006b22cc37505487d0800a753d47f24c29 |
| 02&#95;probe&#95;text&#95;generation / bg-2d48bc3faf8daef6c96efd1c54892d4f | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;04ff07533b880a0a006b22cc25f9d887d081f6e8ccd8f0ee76 |
| 02&#95;probe&#95;text&#95;generation / bg-e19c61229927ac09d0537265c04346b5 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0a608007e74336af006b22cc1627d087d0a6c360cf3e21a791 |
| 02&#95;probe&#95;text&#95;generation / bg-860eb9c26a850f1884dc17a3f15cc227 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;02ae543fd58c0333006b22cc05f2ec87d0b14267720b92407b |
| 02&#95;probe&#95;text&#95;generation / bg-4956eddc8824a5eaa6916111bf391603 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;07875e3dccac981b006b22cbf4f2e487d0a11ac217ff0f0aea |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
