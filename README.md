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

最終保存：2026-12-16T07:20:05.788221+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 1080, "generated": 1172, "human&#95;wait": 66, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 3, "status": "audit&#95;wait"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 12, "regenerated": 0, "rejected": 7, "status": "audit&#95;wait"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 6, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 9, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 10, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 0, "status": "audit&#95;wait"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 8, "regenerated": 0, "rejected": 2, "status": "audit&#95;wait"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 7, "regenerated": 0, "rejected": 15, "status": "audit&#95;wait"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 9, "status": "running"}, "explore:c02-07-20": {"approved": 0, "audited": 24, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-08-20": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 20, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c02-10-19": {"approved": 0, "audited": 0, "category": "海洋動物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-01-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-02-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 0, "category": "楽器", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 0, "category": "家具", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-04-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-07-16": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 0, "category": "植物", "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 768, "human&#95;wait": 59, "regenerated": 0, "rejected": 26}, "家具": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "植物": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "楽器": {"approved": 0, "audited": 0, "generated": 0, "human&#95;wait": 0, "regenerated": 0, "rejected": 0}, "海洋動物": {"approved": 0, "audited": 312, "generated": 404, "human&#95;wait": 7, "regenerated": 0, "rejected": 28}}, "regenerated": 0, "rejected": 54} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 1531672 |
| API費用 USD | 0.3713516799999998 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 33096415 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（792ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 588,334 | 943,338 | 0.371352 | 0.055567 |

**Batch / Background：実行・送信確認中 23 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 769**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-25a417006343967f4421ec724a82fdb2 | background | queued | 1 | 0 / 0 / 0 | resp&#95;02f2c66fb9e0f845006b223ba426d487d0b3b37a599074ddb3 |
| 02&#95;probe&#95;text&#95;generation / bg-0d4ed0faa18fdb78babd9bf031d586e9 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0bb2b9ee1d07d229006b223b98c5a487d081ef74d86b8811f6 |
| 02&#95;probe&#95;text&#95;generation / bg-53b1f720a81cb09dc804a172ba7c9a40 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0c7537b618cc75a7006b223b8d3bf487d0937e19da577332f0 |
| 02&#95;probe&#95;text&#95;generation / bg-fbbd850a1bb4b68e5e0425d2740693dc | background | queued | 1 | 0 / 0 / 0 | resp&#95;064d58ec27971b69006b223b7dace887d088adb111e8dd4c5c |
| 02&#95;probe&#95;text&#95;generation / bg-231b959cecfa7c7f30980305c5c2fe91 | background | queued | 1 | 0 / 0 / 0 | resp&#95;06741605f7c11d76006b223b6ed51087d0b99f970a876f479c |
| 02&#95;probe&#95;text&#95;generation / bg-6d0b0020410f0f976933a45e53a5b268 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0de1211cac6d0d42006b223b5c468887d0877b4cea83efc910 |
| 02&#95;probe&#95;text&#95;generation / bg-5a6ea4dc17d6a945d3340ade0c9b9b26 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0565a0fa531fab48006b223b49545c87d087eea36f14c87120 |
| 02&#95;probe&#95;text&#95;generation / bg-3f3728e35371810a7bb35b82004b9555 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;07ea5105f587cd5f006b2239fa675c87d09330e3ceef8d22df |
| 02&#95;probe&#95;text&#95;generation / bg-7421651ef3e68d3059821333d30d2cd6 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;01201c87e20cb6ea006b2239e4eae087d0b4890302df6fc2a9 |
| 02&#95;probe&#95;text&#95;generation / bg-d7c9c701d77e36a84db18c896acdc6fc | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0e6372bb40f543ea006b2239d8422887d0b0a9729de8960d5c |
| 02&#95;probe&#95;text&#95;generation / bg-f11c0b1b2d9db31056dc95c4ee9249c4 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0462edc785739595006b2239cbaad087d0b2857b1b7786961b |
| 02&#95;probe&#95;text&#95;generation / bg-b434d5dddc5675f20592d48c650d3c7d | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f25de31364afab6006b2239bc86f087d08a60059d5ae23a24 |
| 02&#95;probe&#95;text&#95;generation / bg-c8d308b0fefe872279d49fe63ef08601 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d57ea06cdd58395006b2239ac316c87d0a35e3cecfc657f5a |
| 02&#95;probe&#95;text&#95;generation / bg-5c3eb976e7d1434a01ae0e964c2b8537 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0745909e46699035006b22399e8ff487d0aa577524b5b4de10 |
| 02&#95;probe&#95;text&#95;generation / bg-3ec65d036678bed29ad18c5e88f0af88 | background | collected | 1 | 1 / 0 / 0 | resp&#95;04165daa46073662006b22395cd2ac87d0a81c2d7f10eb690c |
| 02&#95;probe&#95;text&#95;generation / bg-c750e5709e9d1defa17f5360a64a5b17 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02df71fd04a74746006b22394ff08087d0bbd9f4f4206e5184 |
| 02&#95;probe&#95;text&#95;generation / bg-47248d1c7caeb1716fce02be9442da0f | background | collected | 1 | 1 / 0 / 0 | resp&#95;0783025c7d39f7f3006b223943844c87d08505e44400a208cd |
| 02&#95;probe&#95;text&#95;generation / bg-021ee5658bdd136f7e94507be78755c0 | background | collected | 1 | 1 / 0 / 0 | resp&#95;089064ae0a42b2f4006b2239323ebc87d08ff2521fdd6ea859 |
| 02&#95;probe&#95;text&#95;generation / bg-50c675cd0a8c2d9bc52ebe7868aceef5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ddde82268f1cc3b006b2238f32f2887d09ff99ef66d9890a5 |
| 02&#95;probe&#95;text&#95;generation / bg-851e5baf94dcb8b74f4ac38f3c5adbbb | background | queued | 1 | 0 / 0 / 0 | resp&#95;03d85684dfcf6f6f006b223b04f01c87d0bf0ce4306c58cd69 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
