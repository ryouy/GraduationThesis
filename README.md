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

最終保存：2026-12-16T09:09:20.033540+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 1548, "generated": 1616, "human&#95;wait": 98, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 7, "status": "audit&#95;wait"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 6, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 9, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 15, "status": "audit&#95;wait"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 9, "status": "audit&#95;wait"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 8, "status": "audit&#95;wait"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 6, "status": "audit&#95;wait"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 12, "category": "楽器", "generated": 80, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 59, "regenerated": 0, "rejected": 26}, "家具": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "植物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "楽器": {"approved": 0, "audited": 204, "generated": 272, "human&#95;wait": 6, "regenerated": 0, "rejected": 6}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 33, "regenerated": 0, "rejected": 41}}, "regenerated": 0, "rejected": 73} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 1998185 |
| API費用 USD | 0.4799589899999999 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 42221999 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（1075ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 783,592 | 1,214,593 | 0.479959 | 0.043269 |

**Batch / Background：実行・送信確認中 18 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 1057**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-736909c6f40a05e32c34b3b62cf2d5f4 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0bfe027d9c4903ab006b22553e602487d0a5e6f353919db61e |
| 02&#95;probe&#95;text&#95;generation / bg-06630e8c1c85ee0963014f02f65d0202 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d07abfaaef4a688006b22552f9c3487d094c544c356465219 |
| 02&#95;probe&#95;text&#95;generation / bg-4d81a7cf0deb755976b59c2d7a63f1dd | background | queued | 1 | 0 / 0 / 0 | resp&#95;0efd6bd0800b103f006b225520ef7087d09ddac00c59f9b02d |
| 02&#95;probe&#95;text&#95;generation / bg-cc9c836b77999f305aadf3b35cb6f335 | background | queued | 1 | 0 / 0 / 0 | resp&#95;09f081be13b6e196006b2255125c8487d0bafb568e62c671f1 |
| 02&#95;probe&#95;text&#95;generation / bg-13c079cdceca9f382b2776f925d5e6d6 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0f318c554ec65736006b2253c5e3b487d0bf848b4cdd1359d0 |
| 02&#95;probe&#95;text&#95;generation / bg-df69552ec9bf818ca6363ec6fa2c30af | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;07953a7f6f0738b3006b2253b721f087d09e36e7e0f42ca588 |
| 02&#95;probe&#95;text&#95;generation / bg-c2ca1d583876190ff79db1d32fb903d8 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0584cdb6366b82b2006b2253a7b0a087d09159fb409dfc378f |
| 02&#95;probe&#95;text&#95;generation / bg-94bba55d86b40c5d443eb86cabaf3c46 | background | collected | 1 | 1 / 0 / 0 | resp&#95;080638ec4902b8bb006b2253991b5c87d09ad5590c526c7931 |
| 02&#95;probe&#95;text&#95;generation / bg-de72684bb7e46e1bf59b0d386c237f07 | background | collected | 1 | 1 / 0 / 0 | resp&#95;06242f1c8e4e8111006b225386adc487d0bd3e254ac7066bbb |
| 02&#95;probe&#95;text&#95;generation / bg-ecf0598b5f8158448dadc135904e25f4 | background | collected | 1 | 1 / 0 / 0 | resp&#95;04001d2db236cdd8006b22537452a887d0b419ae866c7169ef |
| 02&#95;probe&#95;text&#95;generation / bg-b3876e8c1af744157757f9f8dd4e61e2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;08cdb386bb0c873c006b225361a7c887d0bb230ba78fa89ea8 |
| 02&#95;probe&#95;text&#95;generation / bg-1a4aac2fefe58737d767cea49561f5c9 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0bd94eca5af56b66006b22534febb087d0a03159cdf9d2cc32 |
| 02&#95;probe&#95;text&#95;generation / bg-b24d07a06875bd7acaa0eba5aac84022 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02f4bb6d609877f0006b225307d6b487d092832c818d9ad809 |
| 02&#95;probe&#95;text&#95;generation / bg-7d486e4c5c1d9db6123b561cad80b18a | background | collected | 1 | 1 / 0 / 0 | resp&#95;04cc03ddefc4582c006b2252f5e56887d0b6541af0b3b85392 |
| 02&#95;probe&#95;text&#95;generation / bg-8ca563b031ed83c78476085be5e72bd9 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f6554bad89fbc8e006b2252e75c0087d0bf59736d93490b5e |
| 02&#95;probe&#95;text&#95;generation / bg-598cc492309d87728b966caa140ed296 | background | collected | 1 | 1 / 0 / 0 | resp&#95;055a1b57b52d8010006b2252d2792487d0b2d9958cc46b3f88 |
| 02&#95;probe&#95;text&#95;generation / bg-b0a00675d6762c4f6bba0cb5b3d0957f | background | queued | 1 | 0 / 0 / 0 | resp&#95;0694f1c38f7ad617006b2254c8fc0487d0b2d11f7c59b8ebae |
| 02&#95;probe&#95;text&#95;generation / bg-35a5d6527de4f3cf1b02cb6611454d8b | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b57651e31b47e19006b2254b68eac87d0a4d9b54638ae521a |
| 02&#95;probe&#95;text&#95;generation / bg-39382b56d5d1295fef7585b4ad40e258 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0cab70165fcf93fe006b2254a444c487d0862479579d5c7ed8 |
| 02&#95;probe&#95;text&#95;generation / bg-992a9f44c8081d22045e3f2dc92fba3b | background | queued | 1 | 0 / 0 / 0 | resp&#95;07f9961feb98e18e006b22548e91f487d09edb1794f8cb7c98 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
