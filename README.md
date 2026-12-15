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

**本実験・準備：v0100-bg-main-001**　｜　**完了工程：0 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-15T07:34:06.536051+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

![フェーズ別の完了工程数](main_experiment/runs/phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 0 / 2 | 実行中 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（0 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 0 / 50 X候補 | 実行中 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 4,000 説明文（計画値） | 未開始 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "家具": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "植物": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "楽器": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "海洋動物": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}}, "x&#95;generated": 100, "x&#95;ranked": 0, "y&#95;eligible": 0, "y&#95;ranked": 0} ／ 再開位置 candidate generation/audit/ranking ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施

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
| API使用トークン | 175720 |
| API費用 USD | 0.053154639999999996 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 3526393 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（73ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 29,812 | 145,908 | 0.053155 | 0.057241 |

**Batch / Background：実行・送信確認中 14 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 59**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 01&#95;concept&#95;candidates / bg-7cf6e9ab893675de26c03fde9d694b80 | background | queued | 1 | 0 / 0 / 0 | resp&#95;05eb05a59b0c5302006b20ed6cdef887d0be432f4503ecc365 |
| 01&#95;concept&#95;candidates / bg-e3c78a3fce2dec91178c04b199073639 | background | queued | 1 | 0 / 0 / 0 | resp&#95;06391ea603be8612006b20ed6b056487d0a457bc6cfaeace0e |
| 01&#95;concept&#95;candidates / bg-a2288d3473590fc088499681cc635082 | background | collected | 1 | 1 / 0 / 0 | resp&#95;011e96d56d12bf9c006b20ec07a8cc87d08b3fc2e0acd0f4a9 |
| 01&#95;concept&#95;candidates / bg-ec0bde60b6f8186e72274bd81af09df5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0825b5441b0e9877006b20ec05980487d08dc8bf7fa104aa4b |
| 01&#95;concept&#95;candidates / bg-da511c5457df02c72de1b53d0c5cc60b | background | collected | 1 | 1 / 0 / 0 | resp&#95;03202c241840a129006b20ec03bfe887d0a0790e0ed6ebdcc7 |
| 01&#95;concept&#95;candidates / bg-9ead232cb932e96ab701e46ae201aa01 | background | collected | 1 | 1 / 0 / 0 | resp&#95;009ce9ab7a8a48aa006b20ec0132ac87d0a9c74d5a9b0a0a8e |
| 01&#95;concept&#95;candidates / bg-9c2b87c17e59b41503c54a8fd5c06ebe | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b4c70f68bcb731d006b20ebff1ddc87d0bb8b61df56f71ab8 |
| 01&#95;concept&#95;candidates / bg-03ff7018923479b152efada1b9fa1470 | background | collected | 1 | 1 / 0 / 0 | resp&#95;011a80ce883d5392006b20ebfd35ec87d0a23209768a92615f |
| 01&#95;concept&#95;candidates / bg-a9669d872c6e804f7ecc7df64b6ed51f | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d497dd0385dc3cf006b20ebfb562887d09feef501cf292498 |
| 01&#95;concept&#95;candidates / bg-d7dd9b2c03451edc7f3efb43fabb9729 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d473dc3744e6518006b20ebf97f9887d0a7b76177d4a61025 |
| 01&#95;concept&#95;candidates / bg-80850934c20ff03b94f0498e7df22419 | background | collected | 1 | 1 / 0 / 0 | resp&#95;099e575b16f57dd2006b20ebf42ad087d088d76f526f7fbb78 |
| 01&#95;concept&#95;candidates / bg-ac534b514e045878cc3d44894beaec7a | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ef885660a953f87006b20ebc75aa087d0a2baf9a43f7df415 |
| 01&#95;concept&#95;candidates / bg-e88da93ab08488d3b7a921e163b4653e | background | queued | 1 | 0 / 0 / 0 | resp&#95;0cebee2eba5a2fa2006b20ed400a9487d08f6f344c6b7c2ce9 |
| 01&#95;concept&#95;candidates / bg-46ab5036000e729496c204eb826b60bb | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;02ca109d8fd4574b006b20ebf7935887d0b36485bc16acd05d |
| 01&#95;concept&#95;candidates / bg-1b95eb61e2b548062c176cd1cb580adf | background | collected | 1 | 1 / 0 / 0 | resp&#95;038942d5343fe51c006b20ebcb55b487d0949cd91a989d643e |
| 01&#95;concept&#95;candidates / bg-26d00e3f50f9aa9bd7bb0cd70a05bede | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e3d173e982a572d006b20ebc98c1c87d091cad8c64b25c80b |
| 01&#95;concept&#95;candidates / bg-be6bf7eefa578f9c563be40dffdf91b7 | background | collected | 1 | 1 / 0 / 0 | resp&#95;063d11b453770790006b20ebc594cc87d0ad338b4c54f4946e |
| 01&#95;concept&#95;candidates / bg-7cacfaba23ccd3ef95db4554d43d091a | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e19c3dbaf4f9e91006b20ebc26d9087d096a19531dbce392f |
| 01&#95;concept&#95;candidates / bg-281e5549654ddb69d864a7260add0ee2 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0c9b8bc199e79b32006b20ebc0a08887d0a320e53df4829be5 |
| 01&#95;concept&#95;candidates / bg-fe14dd715013f5f801dd9b29ee3561fe | background | collected | 1 | 1 / 0 / 0 | resp&#95;09e98b0afc792680006b20ebbecc5087d09a6a3684e02f30df |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
