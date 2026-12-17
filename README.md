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

最終保存：2026-12-17T05:15:49.342259+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 3576, "generated": 3650, "human&#95;wait": 12, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 48, "status": "running"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 44, "status": "running"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 32, "status": "running"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 60, "status": "running"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 55, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 56, "status": "running"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 50, "status": "running"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 58, "status": "running"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 35, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 53, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 34, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 45, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 54, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 98, "human&#95;wait": 0, "regenerated": 2, "rejected": 52, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 48, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 49, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 41, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c05-04-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 12, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 12, "status": "audit&#95;wait"}, "explore:c05-07-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 40, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 0, "regenerated": 0, "rejected": 316}, "家具": {"approved": 0, "audited": 768, "generated": 770, "human&#95;wait": 0, "regenerated": 2, "rejected": 377}, "植物": {"approved": 0, "audited": 704, "generated": 768, "human&#95;wait": 12, "regenerated": 0, "rejected": 77}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 0, "regenerated": 0, "rejected": 286}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 0, "regenerated": 0, "rejected": 322}}, "regenerated": 2, "rejected": 1378} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 3955275 |
| API費用 USD | 0.9521234100000001 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 82795879 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（2265ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,543,653 | 2,411,622 | 0.952123 | 0.045383 |

**Batch / Background：実行・送信確認中 15 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 2250**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-59f79e068cc12f7f578899002c340ee4 | background | queued | 1 | 0 / 0 / 0 | resp&#95;074898030cba3c28006b237002ae6c87d0bae3bbc866b6b856 |
| 02&#95;probe&#95;text&#95;generation / bg-082909487b7a20502ebda8d8c24ee366 | background | collected | 1 | 1 / 0 / 0 | resp&#95;01340c2176c38177006b236f06c34087d086e27c4bce85c273 |
| 02&#95;probe&#95;text&#95;generation / bg-13bf3ee43081c11e2a58c04b5fdb2697 | background | collected | 1 | 1 / 0 / 0 | resp&#95;018270f448dc05f5006b236e6f2ca487d086b90207d643bed3 |
| 02&#95;probe&#95;text&#95;generation / bg-82666445ebee6f268e32d6ce2e90b5ed | background | collected | 1 | 1 / 0 / 0 | resp&#95;079ecae479f54434006b236e5857f487d08ab809fd7a0265da |
| 02&#95;probe&#95;text&#95;generation / bg-6118e63ae75c32165144b701e312b237 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0dfcca6ebc5245a4006b236e41ea2087d08a7afab5c8fd9891 |
| 02&#95;probe&#95;text&#95;generation / bg-711780ec92ba8eb95fcc0c0dfc3fdb76 | background | collected | 1 | 1 / 0 / 0 | resp&#95;000c8163b3e9a166006b236e2b0cfc87d0865bd190f9fb2315 |
| 02&#95;probe&#95;text&#95;generation / bg-e35f28d97465b2023b9da6d2c499862a | background | collected | 1 | 1 / 0 / 0 | resp&#95;0cc5557535a26317006b236de6ca9887d08234c559dcc85444 |
| 02&#95;probe&#95;text&#95;generation / bg-240302e5b2cb6ee3b696c01dd9cf2bd7 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b9d4f1561b3f4c0006b236db8f76c87d0b544a231301b3623 |
| 02&#95;probe&#95;text&#95;generation / bg-f757e7b115c683a842e36ba010c372b7 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ae70ec608385ed8006b236d43245487d08ab858b22721ac02 |
| 02&#95;probe&#95;text&#95;generation / bg-aaf3fe50e740080626d6cddb6c7dba4d | background | collected | 1 | 1 / 0 / 0 | resp&#95;03fa9f102894984e006b236d2b883c87d0b733793edd3bad26 |
| 02&#95;probe&#95;text&#95;generation / bg-914dad1b95aed46db2a9112a7748f7d7 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0788d72d834674ec006b236d15ef5087d0be7e3ef6c35a5093 |
| 02&#95;probe&#95;text&#95;generation / bg-a96bfb252d14827f452df23db92b75f6 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e158829ed072d5e006b236cff2ac887d0ac6b57a50929d1e6 |
| 02&#95;probe&#95;text&#95;generation / bg-0e39d1d9e35e279cc898365715686150 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b8c413fc86fcd59006b236ce9aa0487d0b3476eca2dedf5f4 |
| 02&#95;probe&#95;text&#95;generation / bg-5c8e4a67d702bbf7052da9ba1979ac83 | background | collected | 1 | 1 / 0 / 0 | resp&#95;093c32f8b647f01a006b236cd1ffa887d096eee79641913a94 |
| 02&#95;probe&#95;text&#95;generation / bg-22c72e9e7ef1485aed7b684cb596b217 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e5b619e0740bf47006b236ca6bce087d0b6ad4294f6c9fd3c |
| 02&#95;probe&#95;text&#95;generation / bg-b68aa6432dcfbafab2781a0f49034459 | background | collected | 1 | 1 / 0 / 0 | resp&#95;03f4d11b19dc388f006b236c42161887d0b0b21ae438319b7d |
| 02&#95;probe&#95;text&#95;generation / bg-19b799fd09f093385509ae80e2d55a41 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a8329c602e2ab0e006b236c2c268087d0a0c1ee1db1aa955c |
| 02&#95;probe&#95;text&#95;generation / bg-9085ae246740ca98e2acd64b4a6142ae | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ead79395287f7d3006b236c16c47887d0b69ab593c18af196 |
| 02&#95;probe&#95;text&#95;generation / bg-d4ee02bc602b5248fce4375e2a245528 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07372d0cf70e2b51006b236bd5fdf087d096dc0cf8a1b0ea9e |
| 02&#95;probe&#95;text&#95;generation / bg-03c9d0ba63d8e5b7f0efde4c51b12660 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0834d5dd7cb87e78006b236fa5114c87d0871fb31aeeb1f33d |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
