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

最終保存：2026-12-16T16:01:59.223373+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 1976, "generated": 2116, "human&#95;wait": 121, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 7, "status": "audit&#95;wait"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 6, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 9, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 15, "status": "audit&#95;wait"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 9, "status": "audit&#95;wait"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 48, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 8, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 4, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 59, "regenerated": 0, "rejected": 26}, "家具": {"approved": 0, "audited": 0, "generated": 4, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "植物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "楽器": {"approved": 0, "audited": 632, "generated": 768, "human&#95;wait": 29, "regenerated": 0, "rejected": 18}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 33, "regenerated": 0, "rejected": 41}}, "regenerated": 0, "rejected": 85} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 2470538 |
| API費用 USD | 0.59242442 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 51329402 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（1374ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 972,371 | 1,498,167 | 0.592424 | 0.090148 |

**Batch / Background：実行・送信確認中 29 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 1345**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-f540620eba462f8ed6c2600dc54235bd | background | queued | 1 | 0 / 0 / 0 | resp&#95;027f4365f2fd347e006b22b5f589f087d096c8db57e83209d8 |
| 02&#95;probe&#95;text&#95;generation / bg-2e7e19f438fbc33ccc44362abb062eca | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0ceef8a51f4c0019006b22b4a66ec487d09f688f82c66657ed |
| 02&#95;probe&#95;text&#95;generation / bg-3feca6f2cdda2f112219961adf1440dd | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0c1d66eda7f260fd006b22b493e03c87d084b74314982cbcad |
| 02&#95;probe&#95;text&#95;generation / bg-37c9ffbbbbb7071a040db2ad103bf0a3 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0aba1e3c682bddf2006b22b4832c3087d0ad9be5dc48064377 |
| 02&#95;probe&#95;text&#95;generation / bg-2dda398cd394640c5684d8bae2ed21d9 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;059f83ae31aea142006b22b471a55c87d08c361d96737b6f20 |
| 02&#95;probe&#95;text&#95;generation / bg-b394ad483630cf2b9c4ddbdb485384e4 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;082a9da6b4730c9d006b22b460ca8c87d0b49c83b421d48b3c |
| 02&#95;probe&#95;text&#95;generation / bg-dd4b89f62475e34c13de777ab50c2bf8 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0a2590daf59f3cc4006b22b44db05487d0b794de08ff74e3f7 |
| 02&#95;probe&#95;text&#95;generation / bg-31d9e9bfe41e9c90574790d34f72bbde | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;01dd4a41a720083c006b22b43c382887d0af7e0ee73b735a8b |
| 02&#95;probe&#95;text&#95;generation / bg-405bd8e56ebbde4f640d6e5a341378d6 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;08688ae238e71180006b22b42b84e487d090316d7be2106dbe |
| 02&#95;probe&#95;text&#95;generation / bg-86bdab1cedb8a0a49ce63a5d1d6eec66 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02c3b5098cb6faf8006b22b3ec9e8087d0afd66ef9595e76fc |
| 02&#95;probe&#95;text&#95;generation / bg-8df96ba84ade75ca0680c3af67d4b822 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0c168b083a5bbac9006b22b3c8605087d0bc4a10e2c6a1b224 |
| 02&#95;probe&#95;text&#95;generation / bg-5036589e96005db41c2a1facda8064bd | background | collected | 1 | 1 / 0 / 0 | resp&#95;035f78c1fed574c5006b22b380f3d887d083f43b0b78d1da87 |
| 02&#95;probe&#95;text&#95;generation / bg-3a6ef01bc47cab1bd0415fa7bf613703 | background | collected | 1 | 1 / 0 / 0 | resp&#95;067ae8f62d3ec3d9006b22b30c350887d092563559fe070860 |
| 02&#95;probe&#95;text&#95;generation / bg-2274970b612e28a75b280df40f0cb126 | background | collected | 1 | 1 / 0 / 0 | resp&#95;06489a7484386afc006b22b2f98edc87d0a3ad4b104c67a055 |
| 02&#95;probe&#95;text&#95;generation / bg-6381a5fe2c534c3d37960c5be1909b7f | background | collected | 1 | 1 / 0 / 0 | resp&#95;050fd5bc5eda164a006b22b2e70ca887d09227fd6e26866666 |
| 02&#95;probe&#95;text&#95;generation / bg-a50eb53926601935f99b6e804226cfd6 | background | collected | 1 | 1 / 0 / 0 | resp&#95;01d047cb191feee7006b22b2d526fc87d0b1c43cc80391ff84 |
| 02&#95;probe&#95;text&#95;generation / bg-a484cb97f0123b10f8af208543dd15cc | background | collected | 1 | 1 / 0 / 0 | resp&#95;02dc30987e676e31006b22b2c4555c87d0b77bd0b82c712083 |
| 02&#95;probe&#95;text&#95;generation / bg-f539a3b52b3dc8a2fa06e5401d478362 | background | collected | 1 | 1 / 0 / 0 | resp&#95;06ad3328dffc6704006b22b2a19d2087d0a9d5bc1ace100c98 |
| 02&#95;probe&#95;text&#95;generation / bg-f225d9a555ae0fcd5715246ea65d49cf | background | collected | 1 | 1 / 0 / 0 | resp&#95;041c2e5559d2350a006b22b28f001887d0b2037bc786cf3dfb |
| 02&#95;probe&#95;text&#95;generation / bg-109d30712b9960faf99da5d8961daa8e | background | collected | 1 | 1 / 0 / 0 | resp&#95;061a3f6f7ec4ab49006b22b27b08d087d0ba7bc37d0674c952 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
