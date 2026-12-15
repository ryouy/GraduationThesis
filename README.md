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

最終保存：2026-12-15T07:56:03.150070+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
| 01 X/Y候補・距離・順位 | CPU/API | 48 / 50 X候補 | 実行中 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 4,000 説明文（計画値） | 未開始 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "家具": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "植物": {"x&#95;generated": 20, "x&#95;ranked": 8, "y&#95;ranked": 160}, "楽器": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "海洋動物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}}, "x&#95;generated": 100, "x&#95;ranked": 48, "y&#95;eligible": 728, "y&#95;ranked": 960} ／ 再開位置 candidate generation/audit/ranking ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施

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
| API使用トークン | 453159 |
| API費用 USD | 0.11177648999999998 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 7948975 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（110ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 167,247 | 285,912 | 0.111776 | 0.007886 |

**Batch / Background：実行・送信確認中 2 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 108**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 01&#95;concept&#95;candidates / bg-cedd755e3a8de21985008a69607037df | background | collected | 1 | 1 / 0 / 0 | resp&#95;0fd58ea9b6f56524006b20f13df18087d09045855166f3a4ab |
| 01&#95;concept&#95;candidates / bg-6be17f9e30befea12cf9a83a40e160ae | background | collected | 1 | 1 / 0 / 0 | resp&#95;04631f77555f637e006b20f11520b887d0be8e90578bc51ac3 |
| 01&#95;concept&#95;candidates / bg-c5480488c9a52e84442d9878c05782f1 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0feab1405bf5e65f006b20f113059887d08d3bb05ddc64b515 |
| 01&#95;concept&#95;candidates / bg-495384ae47b1ac881994dcb2896e7a46 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ea857c9c3f7206d006b20f11130c887d08cdb33567c2c646f |
| 01&#95;concept&#95;candidates / bg-d6f6ff5bbd95ad7f5e06ef7ae59eab6f | background | collected | 1 | 1 / 0 / 0 | resp&#95;07ce98c58728e154006b20f10f3f9087d09e3ee10ed841617e |
| 01&#95;concept&#95;candidates / bg-b791521c42fcdc984c0b4a41d6fbef30 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0c40da51ee56e3e4006b20f0bf8a7487d0a0104d54396ee6a3 |
| 01&#95;concept&#95;candidates / bg-f89fc42c90fec11eccf3cf477400dffb | background | collected | 1 | 1 / 0 / 0 | resp&#95;00b8cc60506d24a4006b20f0e8ce9887d0bd2f615fa95dc0c7 |
| 01&#95;concept&#95;candidates / bg-b6a740e7a6e88ff7ed6054177c1a7445 | background | collected | 1 | 1 / 0 / 0 | resp&#95;024717c2b8969ed2006b20f0e6cd0c87d0bd87cda19fdb96af |
| 01&#95;concept&#95;candidates / bg-f7aaf6b0909bde911d55d8e631f5130f | background | collected | 1 | 1 / 0 / 0 | resp&#95;01bdea26a09505a1006b20f0950fe087d09564047fcc3016d6 |
| 01&#95;concept&#95;candidates / bg-efdeecb2a150833da43768ced0c85550 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0eafcf0e01854ff2006b20f0bd4d8487d09b280dd86680c504 |
| 01&#95;concept&#95;candidates / bg-7ba80201e7ea928bb664556212161490 | background | collected | 1 | 1 / 0 / 0 | resp&#95;02fff8fc6cc89073006b20f04cbb8087d0a63a183714d03680 |
| 01&#95;concept&#95;candidates / bg-85217cf423ffd3365c30b1ae5e15e109 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d945756d1ac0694006b20f197086c87d09d26886a4ed5e24b |
| 01&#95;concept&#95;candidates / bg-6fae4decac6076a344ca739ba8b82afd | background | collected | 1 | 1 / 0 / 0 | resp&#95;03acd57379135528006b20f02889c487d08a5a4ad962cb1242 |
| 01&#95;concept&#95;candidates / bg-20dbc3372169e3139eb43d33af143ded | background | queued | 1 | 0 / 0 / 0 | resp&#95;02ad43c10daeefe5006b20f172fe6887d09a4119bde1671019 |
| 01&#95;concept&#95;candidates / bg-6dcd36fa87389b03e175a14a397d1531 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0659c9337b4bfb36006b20eff6946087d0b5516cace06d6426 |
| 01&#95;concept&#95;candidates / bg-0cea2f38ffef73b4b75f3fa78be7d531 | background | collected | 1 | 1 / 0 / 0 | resp&#95;040624c54418c939006b20efcfa89c87d09cb30d0bb2a29e88 |
| 01&#95;concept&#95;candidates / bg-f45047d2d30675ccbaf4dfe5f76ff984 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0e20d7d38846e776006b20efa82ff487d0b39106aec1ee6552 |
| 01&#95;concept&#95;candidates / bg-66ed361406e06503fcc181a0a2ba45cf | background | collected | 1 | 1 / 0 / 0 | resp&#95;05dc527e435352b5006b20efa65a5c87d0a6bc6c2b8685f92a |
| 01&#95;concept&#95;candidates / bg-3e57559600d1756a2b18d434bfddc891 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0d66d844f74b4e8a006b20efa46bd887d0b251519af90be284 |
| 01&#95;concept&#95;candidates / bg-7273b40b8dec8490f10f89bc67f67940 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0484533468ed0235006b20ef55415c87d0a53515afe1ee606c |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
