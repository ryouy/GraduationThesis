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

最終保存：2026-12-17T05:25:42.915536+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 3576, "generated": 3698, "human&#95;wait": 12, "mode": "explore", "pair&#95;counts": {"explore:c01-01-20": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 107, "human&#95;wait": 0, "regenerated": 11, "rejected": 38, "status": "running"}, "explore:c01-02-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 48, "status": "running"}, "explore:c01-04-18": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-05-10": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 39, "status": "running"}, "explore:c01-06-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 44, "status": "running"}, "explore:c01-07-09": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-08-02": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c01-10-19": {"approved": 0, "audited": 96, "category": "乗り物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 32, "status": "running"}, "explore:c02-01-04": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 60, "status": "running"}, "explore:c02-04-17": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 55, "status": "running"}, "explore:c02-05-13": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 56, "status": "running"}, "explore:c02-07-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 50, "status": "running"}, "explore:c02-08-20": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 58, "status": "running"}, "explore:c02-10-19": {"approved": 0, "audited": 96, "category": "海洋動物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-01-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 38, "status": "running"}, "explore:c03-02-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-03-15": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c03-04-14": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}, "explore:c03-05-18": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c03-08-19": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 35, "status": "running"}, "explore:c03-09-08": {"approved": 0, "audited": 88, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 8, "status": "running"}, "explore:c03-10-10": {"approved": 0, "audited": 96, "category": "楽器", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 53, "status": "running"}, "explore:c04-01-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 34, "status": "running"}, "explore:c04-02-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 43, "status": "running"}, "explore:c04-03-18": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 45, "status": "running"}, "explore:c04-04-14": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 54, "status": "running"}, "explore:c04-05-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 135, "human&#95;wait": 0, "regenerated": 39, "rejected": 52, "status": "running"}, "explore:c04-06-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 48, "status": "running"}, "explore:c04-07-19": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 52, "status": "running"}, "explore:c04-08-20": {"approved": 0, "audited": 96, "category": "家具", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 49, "status": "running"}, "explore:c05-01-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 4, "status": "running"}, "explore:c05-02-19": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 41, "status": "running"}, "explore:c05-03-08": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 4, "status": "audit&#95;wait"}, "explore:c05-04-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 12, "status": "running"}, "explore:c05-05-20": {"approved": 0, "audited": 92, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 0, "status": "running"}, "explore:c05-06-20": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 6, "regenerated": 0, "rejected": 12, "status": "audit&#95;wait"}, "explore:c05-07-16": {"approved": 0, "audited": 96, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 3, "status": "running"}, "explore:c05-08-19": {"approved": 0, "audited": 40, "category": "植物", "generated": 96, "human&#95;wait": 0, "regenerated": 0, "rejected": 1, "status": "running"}}, "per&#95;category": {"乗り物": {"approved": 0, "audited": 768, "generated": 779, "human&#95;wait": 0, "regenerated": 11, "rejected": 316}, "家具": {"approved": 0, "audited": 768, "generated": 807, "human&#95;wait": 0, "regenerated": 39, "rejected": 377}, "植物": {"approved": 0, "audited": 704, "generated": 768, "human&#95;wait": 12, "regenerated": 0, "rejected": 77}, "楽器": {"approved": 0, "audited": 760, "generated": 768, "human&#95;wait": 0, "regenerated": 0, "rejected": 286}, "海洋動物": {"approved": 0, "audited": 576, "generated": 576, "human&#95;wait": 0, "regenerated": 0, "rejected": 322}}, "regenerated": 50, "rejected": 1378} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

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
| API使用トークン | 3975801 |
| API費用 USD | 0.9571890299999998 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 83190180 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（2285ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,551,219 | 2,424,582 | 0.957189 | 0.055366 |

**Batch / Background：実行・送信確認中 17 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 2268**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / bg-0bef2e4bfb1287bb562c036315bae2c2 | background | queued | 1 | 0 / 0 / 0 | resp&#95;048d0ee4943414c7006b237254b1dc87d0915ef97a05a3062d |
| 02&#95;probe&#95;text&#95;generation / bg-5d88188083fcd57f338eef5048bc4e98 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;0699c589cdb4f3ed006b23714e165487d09df931bc734dcc72 |
| 02&#95;probe&#95;text&#95;generation / bg-82cf28323fed3deca376fd1412ff6e6a | background | collected | 1 | 1 / 0 / 0 | resp&#95;0afb1d8c23de4c19006b237095b78887d0b2288a7900d4583b |
| 02&#95;probe&#95;text&#95;generation / bg-5a1f73646b97c594d9862439e70e489d | background | collected | 1 | 1 / 0 / 0 | resp&#95;0468b6f2f694f8af006b237063658487d09f93a5039014672d |
| 02&#95;probe&#95;text&#95;generation / bg-b2791f3b96ae86d42d4efaed2fc623fe | background | collected | 1 | 1 / 0 / 0 | resp&#95;012a8ba8f63ffcbe006b23701ab97087d093201e5765e96b4b |
| 02&#95;probe&#95;text&#95;generation / bg-f79d36e667480efb805bc6e344f054f0 | background | collected | 1 | 1 / 0 / 0 | resp&#95;03732dbb95c676bf006b236f49a62c87d09f4149f3352aad36 |
| 02&#95;probe&#95;text&#95;generation / bg-c2fe12a91c2187a23534904275e9f29e | background | collected | 1 | 1 / 0 / 0 | resp&#95;038be16fdf34126d006b236f32d26887d089ec652bf1379ea2 |
| 02&#95;probe&#95;text&#95;generation / bg-32300a42ef121ce72cd928549f26af8c | background | collected | 1 | 1 / 0 / 0 | resp&#95;033889bc1c14afe4006b236f1d78e487d08b5116cfe9349312 |
| 02&#95;probe&#95;text&#95;generation / bg-734e8c38a302be35628f603e632168c5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b9fca19d48ecf91006b236eef7d0087d09e5ef469f4e3fd27 |
| 02&#95;probe&#95;text&#95;generation / bg-38dd29f2d7dd9144174229b68199cfc2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;05ee1dd8efb30ae8006b236ed955ac87d08256bb42cf5abd5e |
| 02&#95;probe&#95;text&#95;generation / bg-6760f2e12e0ea705698a142fd954b06d | background | queued | 1 | 0 / 0 / 0 | resp&#95;01f8a2b6dfff1def006b237208280c87d0aaeadac1528ac7b6 |
| 02&#95;probe&#95;text&#95;generation / bg-be904be2e63248fda39f9f36a2365a7f | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e785d48164e3519006b2371f0d45887d082a95ba05973310c |
| 02&#95;probe&#95;text&#95;generation / bg-b6dbf311c39e836a84b452295b0752d2 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0bc1399d968dbad2006b2371da1a1887d0807642420fc36f33 |
| 02&#95;probe&#95;text&#95;generation / bg-5d6895ca093b89a0cbb709fe336caff4 | background | queued | 1 | 0 / 0 / 0 | resp&#95;042a4ea27f64c5c0006b2371c3362087d09a8c6697de265168 |
| 02&#95;probe&#95;text&#95;generation / bg-f9cfa92bfd4e7554b5136155cc6ac540 | background | queued | 1 | 0 / 0 / 0 | resp&#95;09c7654dc300efaf006b2371abebf087d082386b1646923d9f |
| 02&#95;probe&#95;text&#95;generation / bg-ec7eb8a734209fd95283cc89d8261846 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0f51eba51135ecc6006b237195e1e887d0b22347342e1c32d9 |
| 02&#95;probe&#95;text&#95;generation / bg-861ab801bb1126c09cd78b9dbee44804 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0908325c7ff55cbf006b23717f19cc87d0ba1ff3114308a6a4 |
| 02&#95;probe&#95;text&#95;generation / bg-7c59d8487ac20bc6dd9e1a8e5f480f02 | background | queued | 1 | 0 / 0 / 0 | resp&#95;07d745e9247531bc006b2371663dbc87d0b393e5443305b32f |
| 02&#95;probe&#95;text&#95;generation / bg-aad7c28be8474a05e7a75aaadba07292 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0c57bf5f53f0a7da006b237136827487d095cebc0940d306dc |
| 02&#95;probe&#95;text&#95;generation / bg-59f79e068cc12f7f578899002c340ee4 | background | collected | 1 | 1 / 0 / 0 | resp&#95;074898030cba3c28006b237002ae6c87d0bae3bbc866b6b856 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
