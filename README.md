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

最終保存：2026-12-17T05:31:33.321162+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 3582, "generated": 3724, "human&#95;wait": 12, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 102, "category": "乗り物", "generated": 130, "human&#95;wait": 0, "regenerated": 34, "rejected": 38, "status": "running"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 99, "human&#95;wait": 0, "regenerated": 3, "rejected": 48, "status": "running"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 44, "status": "running"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 32, "status": "running"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 60, "status": "running"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 55, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 56, "status": "running"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 50, "status": "running"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 58, "status": "running"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 35, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 53, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 34, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 45, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 54, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 135, "human&#95;wait": 0, "regenerated": 39, "rejected": 52, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 48, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 49, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 41, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c05-04-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 12, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 12, "status": "audit&#95;wait"}, "explore:c05-07-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 40, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 774, "generated": 805, "human&#95;wait": 0, "regenerated": 37, "rejected": 316}, "家具": {"approved": 0, "audited": 768, "generated": 807, "human&#95;wait": 0, "regenerated": 39, "rejected": 377}, "植物": {"approved": 0, "audited": 704, "generated": 768, "human&#95;wait": 12, "regenerated": 0, "rejected": 77}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 0, "regenerated": 0, "rejected": 286}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 0, "regenerated": 0, "rejected": 322}}, "regenerated": 76, "rejected": 1378} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 3984976 |
| API費用 USD | 0.9596439999999998 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 83412010 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（2298ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,553,920 | 2,431,056 | 0.959644 | 0.061915 |

**Batch / Background：実行・送信確認中 19 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 2279**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-038b8c058dea664c8bb068484c6b5fee | background | queued | 1 | 0 / 0 / 0 | resp&#95;03670143ba65852c006b2373b366dc87d0b8bb0a63df3f8331 |
| 02&#95;probe&#95;text&#95;generation / bg-a68f769216107e8f29639a645ee8d73d | background | queued | 1 | 0 / 0 / 0 | resp&#95;00dcfe80a3563100006b23739ce93487d0b329d18ab64bd569 |
| 02&#95;probe&#95;text&#95;generation / bg-468678d383ec202c7cb0861d9bce96e2 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0de8c6839a3b0fd5006b237386616487d0ab28d5ff389a0c0d |
| 02&#95;probe&#95;text&#95;generation / bg-0f63caeda74ef3339c96f9eca3073d19 | background | queued | 1 | 0 / 0 / 0 | resp&#95;001a78e13c2d9c91006b237370711c87d0b4d9e26a43f56b6f |
| 02&#95;probe&#95;text&#95;generation / bg-a112d88925561b4e7f435a229d08a660 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a5615e9e47fe123006b23726bbe4c87d083f63a607cba7cbc |
| 02&#95;probe&#95;text&#95;generation / bg-b6dbf311c39e836a84b452295b0752d2 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0bc1399d968dbad2006b2371da1a1887d0807642420fc36f33 |
| 02&#95;probe&#95;text&#95;generation / bg-ec7eb8a734209fd95283cc89d8261846 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f51eba51135ecc6006b237195e1e887d0b22347342e1c32d9 |
| 02&#95;probe&#95;text&#95;generation / bg-861ab801bb1126c09cd78b9dbee44804 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0908325c7ff55cbf006b23717f19cc87d0ba1ff3114308a6a4 |
| 02&#95;probe&#95;text&#95;generation / bg-5d88188083fcd57f338eef5048bc4e98 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0699c589cdb4f3ed006b23714e165487d09df931bc734dcc72 |
| 02&#95;probe&#95;text&#95;generation / bg-aad7c28be8474a05e7a75aaadba07292 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0c57bf5f53f0a7da006b237136827487d095cebc0940d306dc |
| 02&#95;probe&#95;text&#95;generation / bg-7bb2c085b30b5a782c2815b07a6cbf8d | background | collected | 1 | 1 / 0 / 0 | resp&#95;066608d6dc9a6095006b2370dff02c87d0bb982c5dfdbb5879 |
| 02&#95;probe&#95;text&#95;generation / bg-734dcb7ca7d55558f15bf6bbe0237596 | background | collected | 1 | 1 / 0 / 0 | resp&#95;00845507c2e02e81006b2370c8430087d0a3914dbcd7ca577f |
| 02&#95;probe&#95;text&#95;generation / bg-a2d4bd7a5a98e88810d1119f0290aa71 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02a5334b7ae7b8f8006b2370b0560c87d0820c90646819cfbe |
| 02&#95;probe&#95;text&#95;generation / bg-3bd03bd8028787a050e75e5cfbc66c52 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0970c9263c02d4ae006b23707b101c87d08496efa16aa7a3e9 |
| 02&#95;probe&#95;text&#95;generation / bg-aae1cb060957d66f112c7fa477f86950 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0581d3927dd485a2006b237048dbe887d0aa0b0df3d83470d3 |
| 02&#95;probe&#95;text&#95;generation / bg-ddd0487f83c8698ce75ed894a14dce5c | background | collected | 1 | 1 / 0 / 0 | resp&#95;088ddab536844671006b237032a52487d089d1779bf016033c |
| 02&#95;probe&#95;text&#95;generation / bg-b9e8783cf36d7127501af9ffb53f486c | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b66f83d4bac15d0006b237320707487d0a55b6cde1ff8a226 |
| 02&#95;probe&#95;text&#95;generation / bg-e818bbed96432f5b9ed8b1f7a71fb484 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0f34b6a4cd0970c5006b23730a938087d085e147d90dee64f2 |
| 02&#95;probe&#95;text&#95;generation / bg-83b06ec028914234ec42b68f436f6cc1 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d01092754e41930006b2372f42e0c87d09a2dad8a9c2ddcb6 |
| 02&#95;probe&#95;text&#95;generation / bg-11fd9f55fe4dd0a59d382d4d1468ef86 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0f06ce71b0761102006b2372de157487d0ab8fe45946d8f6ab |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
