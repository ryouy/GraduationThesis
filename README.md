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

最終保存：2026-12-17T05:04:51.861106+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 3576, "generated": 3648, "human&#95;wait": 213, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 7, "status": "audit&#95;wait"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 9, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 15, "status": "audit&#95;wait"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 9, "status": "audit&#95;wait"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c04-04-14": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c04-05-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c04-06-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c04-07-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c04-08-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c05-01-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c05-03-08": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 12, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 12, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 40, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 66, "regenerated": 0, "rejected": 26}, "家具": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 59, "regenerated": 0, "rejected": 29}, "植物": {"approved": 0, "audited": 704, "generated": 768, "human&#95;wait": 6, "regenerated": 0, "rejected": 38}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 43, "regenerated": 0, "rejected": 29}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 39, "regenerated": 0, "rejected": 41}}, "regenerated": 0, "rejected": 163} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 3888554 |
| API費用 USD | 0.9371548199999999 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 78150126 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（2244ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,513,711 | 2,374,843 | 0.937155 | 0.064318 |

**Batch / Background：実行・送信確認中 26 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 2218**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-1371d9e5f65b01a8e3f049798b003832 | background | queued | 1 | 0 / 0 / 0 | resp&#95;095a650c12f1edd3006b236d71a9a887d09b71a6219c512663 |
| 02&#95;probe&#95;text&#95;generation / bg-0c5e8a71bb80e38d8530fb085fe07029 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0ed40b6323fd1ab8006b236d5992ac87d08695a9a6dffe23a5 |
| 02&#95;probe&#95;text&#95;generation / bg-f757e7b115c683a842e36ba010c372b7 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0ae70ec608385ed8006b236d43245487d08ab858b22721ac02 |
| 02&#95;probe&#95;text&#95;generation / bg-aaf3fe50e740080626d6cddb6c7dba4d | background | queued | 1 | 0 / 0 / 0 | resp&#95;03fa9f102894984e006b236d2b883c87d0b733793edd3bad26 |
| 02&#95;probe&#95;text&#95;generation / bg-914dad1b95aed46db2a9112a7748f7d7 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0788d72d834674ec006b236d15ef5087d0be7e3ef6c35a5093 |
| 02&#95;probe&#95;text&#95;generation / bg-a96bfb252d14827f452df23db92b75f6 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e158829ed072d5e006b236cff2ac887d0ac6b57a50929d1e6 |
| 02&#95;probe&#95;text&#95;generation / bg-0e39d1d9e35e279cc898365715686150 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b8c413fc86fcd59006b236ce9aa0487d0b3476eca2dedf5f4 |
| 02&#95;probe&#95;text&#95;generation / bg-5c8e4a67d702bbf7052da9ba1979ac83 | background | queued | 1 | 0 / 0 / 0 | resp&#95;093c32f8b647f01a006b236cd1ffa887d096eee79641913a94 |
| 02&#95;probe&#95;text&#95;generation / bg-220a4e1c5e6a396360b2e9346afc7ce6 | background | queued | 1 | 0 / 0 / 0 | resp&#95;05ef1f51bcd857c8006b236cbce6e487d0938c44ac43bd39b9 |
| 02&#95;probe&#95;text&#95;generation / bg-22c72e9e7ef1485aed7b684cb596b217 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e5b619e0740bf47006b236ca6bce087d0b6ad4294f6c9fd3c |
| 02&#95;probe&#95;text&#95;generation / bg-244e2075ff2dc374bfbfbedbb41cea10 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07e8d01041bcd3af006b236b1c113487d093b5f516163407a1 |
| 02&#95;probe&#95;text&#95;generation / bg-c110d19e6836a93c6dc9d764ddef1eed | background | collected | 1 | 1 / 0 / 0 | resp&#95;0da0d04ba9373eca006b236aacc57c87d08d110898652da659 |
| 02&#95;probe&#95;text&#95;generation / bg-c3a777cd9970aeec81397ab33a4238c8 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0369a9a1c067ff98006b236a95e59887d0956b7a7d65e7c528 |
| 02&#95;probe&#95;text&#95;generation / bg-0cb1f659a634fd245906123f2940c4d5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;04d15801a53ba223006b236a765a0c87d095a9bb106ff3bf2c |
| 02&#95;probe&#95;text&#95;generation / bg-b863ed710641ea0bfd0b04c497d6c162 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0141472ceeed1962006b2369b54c4487d0aab2352a9f666a47 |
| 02&#95;probe&#95;text&#95;generation / bg-5b32ae3a581d0d8021f3e7f966b11610 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0dbd1d1af6d34256006b2369a018f087d0b29eb209798b50e1 |
| 02&#95;probe&#95;text&#95;generation / bg-55ee95d9ddf6ce7a8b24bea9f9f3d17d | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f2cbd9d06d28c40006b236974114087d09dfbed7c79811594 |
| 02&#95;probe&#95;text&#95;generation / bg-497619a6177bc3050d1c76c3bb55ed8f | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b43b56a4fddf5de006b23695c22d487d0a9086a19a76cdba3 |
| 02&#95;probe&#95;text&#95;generation / bg-c0f6f2892444afd89e70d2f2e24349d3 | background | collected | 1 | 1 / 0 / 0 | resp&#95;07022df23252ff11006b2369453bfc87d0a78b3f41441e637e |
| 02&#95;probe&#95;text&#95;generation / bg-54209abadf95f7ec5ac7d8f3794e73cb | background | queued | 1 | 0 / 0 / 0 | resp&#95;05a28b7c7bef8e66006b236c589c1087d0938f53bc94c1ba7a |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
