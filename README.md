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

最終保存：2026-12-17T02:11:53.679336+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 2888, "generated": 2936, "human&#95;wait": 182, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 7, "status": "audit&#95;wait"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 6, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 9, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 15, "status": "audit&#95;wait"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 9, "status": "audit&#95;wait"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 1, "status": "audit&#95;wait"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c04-04-14": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c04-05-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c04-06-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c04-07-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 16, "category": "植物", "generated": 56, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 59, "regenerated": 0, "rejected": 26}, "家具": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 47, "regenerated": 0, "rejected": 29}, "植物": {"approved": 0, "audited": 16, "generated": 56, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 43, "regenerated": 0, "rejected": 29}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 33, "regenerated": 0, "rejected": 41}}, "regenerated": 0, "rejected": 125} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 3288324 |
| API費用 USD | 0.7893519199999994 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 66956122 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（1845ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,291,291 | 1,997,033 | 0.789352 | 0.004583 |

**Batch / Background：実行・送信確認中 1 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 1844**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-3102a945dea6c22ef8f9b2b7ebf71ba1 | background | queued | 1 | 0 / 0 / 0 | resp&#95;003f397d53386ade006b2344e780b487d08822fc1b222d5dc6 |
| 02&#95;probe&#95;text&#95;generation / bg-f0f27749aaf002b5ff7c99fd730d2cab | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e0128cfb17ad7a6006b231e68edfc87d0b3dba8c897c04b1f |
| 02&#95;probe&#95;text&#95;generation / bg-e1fa95cc8f27a8cb9240ac4c97d0aa95 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0347b821802d9ba6006b231e7afab487d08258801ce9a88295 |
| 02&#95;probe&#95;text&#95;generation / bg-dcd9b32542ff30514cdab25a7a6c8e4d | background | collected | 1 | 1 / 0 / 0 | resp&#95;0269359c35d54255006b231e8d9e6487d098f7ad87f7a492d0 |
| 02&#95;probe&#95;text&#95;generation / bg-d3e06ef332d087ed40e469fc585b83e6 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0819ea305172aedd006b231dd5ee4887d0ab25b19a703debc7 |
| 02&#95;probe&#95;text&#95;generation / bg-cdd6f24e822a2285d74352f29aa9bebd | background | collected | 1 | 1 / 0 / 0 | resp&#95;0484dc5e117709d0006b231d8dbb2c87d0aeae62b1d59fe2d3 |
| 02&#95;probe&#95;text&#95;generation / bg-b33ccbbe5c7eac6d1064c6769953afc1 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b37186cfc2a363b006b231d69476087d09dce99334f85493a |
| 02&#95;probe&#95;text&#95;generation / bg-b117c9cb0cafb2ba69b9e520e623b99a | background | collected | 1 | 1 / 0 / 0 | resp&#95;08450718ace192a3006b231d57614487d080c03c5c541e4280 |
| 02&#95;probe&#95;text&#95;generation / bg-abd75a52166c97098f147cef99fcd7ec | background | collected | 1 | 1 / 0 / 0 | resp&#95;09ec52dadb6be736006b231c64c1bc87d0ab4843d2d032c409 |
| 02&#95;probe&#95;text&#95;generation / bg-a5bef09f4df4226cd7c7acef24f4778f | background | collected | 1 | 1 / 0 / 0 | resp&#95;02faf1dd1d702efd006b231db2355c87d0ae94da018577cf34 |
| 02&#95;probe&#95;text&#95;generation / bg-a38b6deb7d645bd651e9bf8501c087cb | background | collected | 1 | 1 / 0 / 0 | resp&#95;09ca0e68cea87c94006b231c9b31ec87d0a47e56034b48f8f4 |
| 02&#95;probe&#95;text&#95;generation / bg-8f9f6e0f5122b8bed3ffaa61cc8bef64 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d1405dc462b0fca006b231d45199c87d0808c6a27dd4d0423 |
| 02&#95;probe&#95;text&#95;generation / bg-8f15f20ab5a94d54ce522ae3caaa4417 | background | collected | 1 | 1 / 0 / 0 | resp&#95;023860918c159bef006b231dc3f65c87d08787ba5e9a5a0468 |
| 02&#95;probe&#95;text&#95;generation / bg-86f50a9eb5617462a02bb46e54d81340 | background | collected | 1 | 1 / 0 / 0 | resp&#95;09ea7397cc68a4eb006b231c882b8087d09f5e7f73ec3cfe9c |
| 02&#95;probe&#95;text&#95;generation / bg-7cffed96483180a36efa1dc13e477a66 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0fb94977ede74188006b231c753af887d09c4b3843c08be4d2 |
| 02&#95;probe&#95;text&#95;generation / bg-763fbbc959ac43be4afc6b6e31f28ac4 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e838ad95296dc22006b231e56cc2887d0be4fea8ac3d5cf50 |
| 02&#95;probe&#95;text&#95;generation / bg-75c47c637c312a974d2142523d484935 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a6aef6e1b9eb4c0006b231cc38dc487d0ab92db4dbd46173e |
| 02&#95;probe&#95;text&#95;generation / bg-6564d13f3ac87fcb5f59332962456df9 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a34f845d05869ac006b231d9f760887d08696ee8ef196b430 |
| 02&#95;probe&#95;text&#95;generation / bg-6262aca77b57483b45a1514dd07aa9a4 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0718cbfb5f0518b7006b231bfb7e7487d0b47d9516c6e40611 |
| 02&#95;probe&#95;text&#95;generation / bg-5ca9b2133db718328a4ef0a09bc1af7e | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d20dc6d5eb03d16006b231e2fe57c87d08e95e5e2b91bbe21 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
