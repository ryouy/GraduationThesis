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

最終保存：2026-12-15T08:05:06.119097+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-02-18": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-04-18": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-06-19": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-07-09": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-08-02": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c01-10-19": {"approved": 0, "audited": 0, "category": "乗り物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-01-04": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-04-17": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-07-20": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-08-20": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-10-19": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-01-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-02-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "家具": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "植物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "楽器": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "海洋動物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}}, "regenerated": 0, "rejected": 0} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 463098 |
| API費用 USD | 0.11379046000000002 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 8510130 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（170ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 172,478 | 290,620 | 0.113790 | 0.187321 |

**Batch / Background：実行・送信確認中 60 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 110**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-7e7ce96b4fcb1bcb501cdfd3c33ad8a8 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0bd04b9de3f7950c006b20f4b08a0087d0ba3756a63dfb2f8f |
| 02&#95;probe&#95;text&#95;generation / bg-229ab8059c725aaa82c9b05c340ad286 | background | queued | 1 | 0 / 0 / 0 | resp&#95;00145fd3d5fbacc4006b20f4aecee487d0a64c0088d1ba1c46 |
| 02&#95;probe&#95;text&#95;generation / bg-b67d0539fa9471004fabd5180172a564 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e6006889f969264006b20f4acd89c87d0b72fa34bf215702d |
| 02&#95;probe&#95;text&#95;generation / bg-79ade09bd4bfa6557a4740ab6d01df52 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b468f5267176f66006b20f4aae84c87d0b19fd9a6eae2f171 |
| 02&#95;probe&#95;text&#95;generation / bg-5c36ef0222ae74f937b5dae399310b8f | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d6c76d496d94f92006b20f4a8cbe087d0b3cbe0437b4702a0 |
| 02&#95;probe&#95;text&#95;generation / bg-8ddf64ec656327dce2e7f06a7e4a7fb8 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0802b5e7715ce35b006b20f4a6b1ec87d0a99207f6ea7bf4e3 |
| 02&#95;probe&#95;text&#95;generation / bg-caa3c983f9839ab7d4bd6a98ac9553cb | background | queued | 1 | 0 / 0 / 0 | resp&#95;0281d8777486b65a006b20f4a4bfd887d09efe2414c35ea466 |
| 02&#95;probe&#95;text&#95;generation / bg-80856b49948c231dcb473b8a79378aea | background | queued | 1 | 0 / 0 / 0 | resp&#95;0fff49166224f056006b20f4a2e2ec87d0a7b0c084f84848c2 |
| 02&#95;probe&#95;text&#95;generation / bg-1e07dd2da5def0098b4459ba5682f6d4 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0629b22b29a54d73006b20f4a1102c87d0b737827692be33e4 |
| 02&#95;probe&#95;text&#95;generation / bg-7b1cdd8f768281f3041a16ab90236e74 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0621ea48752dfd99006b20f49f397487d0bd321776c87a34d2 |
| 02&#95;probe&#95;text&#95;generation / bg-ded2edb656aa219450cd0386e1e84f86 | background | queued | 1 | 0 / 0 / 0 | resp&#95;081a726dbfb4fd5d006b20f4734dc887d0b8ab5999b8c12687 |
| 02&#95;probe&#95;text&#95;generation / bg-f8e350254dbcbf928d503a022524686d | background | queued | 1 | 0 / 0 / 0 | resp&#95;05766b85a381b4f2006b20f47185fc87d0bb2401421abc4f54 |
| 02&#95;probe&#95;text&#95;generation / bg-5d7305e0a0a7b7e240c78ea3eccbcbcb | background | queued | 1 | 0 / 0 / 0 | resp&#95;0a56189f0cea81eb006b20f46fa61887d0b441057f3686c2c5 |
| 02&#95;probe&#95;text&#95;generation / bg-06c97b1c7fae34c89c035a76b27a6ac0 | background | queued | 1 | 0 / 0 / 0 | resp&#95;06905a124ba18899006b20f46dc71c87d08a642d7ac8f5150c |
| 02&#95;probe&#95;text&#95;generation / bg-33d06dbdad152b8793aecc56d7f63412 | background | queued | 1 | 0 / 0 / 0 | resp&#95;07c2b966d48fe6c4006b20f46bf99c87d088e14cec3e5c2ee4 |
| 02&#95;probe&#95;text&#95;generation / bg-d1558210c5e7dc9a2504993abe2745dc | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e334eb3e7dd5efc006b20f469e3e887d08ff17ca5cc19e156 |
| 02&#95;probe&#95;text&#95;generation / bg-2cc82a611fb766867510165afab86612 | background | queued | 1 | 0 / 0 / 0 | resp&#95;00c92cc22e810fd5006b20f467a4b887d0a7ed9185590e6718 |
| 02&#95;probe&#95;text&#95;generation / bg-ab2ce0bf4cb39365bad97271b627682c | background | queued | 1 | 0 / 0 / 0 | resp&#95;05e078716c5cd9c3006b20f465cb4c87d0bec20c928b0e3f6e |
| 02&#95;probe&#95;text&#95;generation / bg-81701661b94554b45349a878a386b635 | background | queued | 1 | 0 / 0 / 0 | resp&#95;06a92d2b8f6ba60e006b20f463f9a487d09a093c8eac766c0c |
| 02&#95;probe&#95;text&#95;generation / bg-9530605529eeb0cc4ed75762a7c69e81 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0fc7dad89caf7a63006b20f461de6c87d0a1bcfd10bce470c1 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
