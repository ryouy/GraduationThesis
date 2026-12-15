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

最終保存：2026-12-15T07:44:55.909669+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
| 01 X/Y候補・距離・順位 | CPU/API | 23 / 50 X候補 | 実行中 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 4,000 説明文（計画値） | 未開始 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "家具": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "植物": {"x&#95;generated": 20, "x&#95;ranked": 3, "y&#95;ranked": 60}, "楽器": {"x&#95;generated": 20, "x&#95;ranked": 1, "y&#95;ranked": 20}, "海洋動物": {"x&#95;generated": 20, "x&#95;ranked": 9, "y&#95;ranked": 180}}, "x&#95;generated": 100, "x&#95;ranked": 23, "y&#95;eligible": 305, "y&#95;ranked": 460} ／ 再開位置 candidate generation/audit/ranking ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施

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
| API使用トークン | 314851 |
| API費用 USD | 0.08323412999999999 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 5766027 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（96ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 96,299 | 218,552 | 0.083234 | 0.052959 |

**Batch / Background：実行・送信確認中 13 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 83**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 01&#95;concept&#95;candidates / bg-6dcd36fa87389b03e175a14a397d1531 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0659c9337b4bfb36006b20eff6946087d0b5516cace06d6426 |
| 01&#95;concept&#95;candidates / bg-961c4f1939045080ea9cea1ecc5ce5f5 | background | collected | 1 | 1 / 0 / 0 | resp&#95;00e8acf73a555aa2006b20ee959e3487d0be2b7fb54bd77282 |
| 01&#95;concept&#95;candidates / bg-0cea2f38ffef73b4b75f3fa78be7d531 | background | queued | 1 | 0 / 0 / 0 | resp&#95;040624c54418c939006b20efcfa89c87d09cb30d0bb2a29e88 |
| 01&#95;concept&#95;candidates / bg-1314952534dd82dd94c10b27eb536bda | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;063716aca27b3efc006b20ee93ae8887d090719ab133b88fdc |
| 01&#95;concept&#95;candidates / bg-ff9f48f414d9643cf8f75ea037e4d994 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a058b861232da51006b20ee6e8ab887d09275d7dac1c72c23 |
| 01&#95;concept&#95;candidates / bg-f45047d2d30675ccbaf4dfe5f76ff984 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0e20d7d38846e776006b20efa82ff487d0b39106aec1ee6552 |
| 01&#95;concept&#95;candidates / bg-66ed361406e06503fcc181a0a2ba45cf | background | queued | 1 | 0 / 0 / 0 | resp&#95;05dc527e435352b5006b20efa65a5c87d0a6bc6c2b8685f92a |
| 01&#95;concept&#95;candidates / bg-3e57559600d1756a2b18d434bfddc891 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0d66d844f74b4e8a006b20efa46bd887d0b251519af90be284 |
| 01&#95;concept&#95;candidates / bg-43773c8a5cea482827786211b0e59198 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0b964729a10544c8006b20ee4ac54c87d08c7b2cc5660c99f9 |
| 01&#95;concept&#95;candidates / bg-23dab22d6db2ffa4cde6713b3780be02 | background | collected | 1 | 1 / 0 / 0 | resp&#95;006745ce0ba20335006b20ee48f01c87d091dca35f447093d8 |
| 01&#95;concept&#95;candidates / bg-4159f3c942c7483533ddac4617cf5c09 | background | collected | 1 | 1 / 0 / 0 | resp&#95;026bcf35054f49c6006b20ee20b28887d08458d43f5a9e5425 |
| 01&#95;concept&#95;candidates / bg-e94c805da21001e207576f79bfb889b7 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0353e749d5852abe006b20ef7f13cc87d0bab38d92f3807c62 |
| 01&#95;concept&#95;candidates / bg-3d6f2401a66280f708b193d759a8f07c | background | queued | 1 | 0 / 0 / 0 | resp&#95;04706acf08cde6c9006b20ef7cbf4087d0a042302b15dd0676 |
| 01&#95;concept&#95;candidates / bg-d58b0073ecaf7f7f6298185c8deb256f | background | queued | 1 | 0 / 0 / 0 | resp&#95;08b408e508a9d638006b20ef7afd1487d0965a3b5c672c2613 |
| 01&#95;concept&#95;candidates / bg-df8a6dc94a11f20a6a03257ec52e81d1 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ecbc027c756be44006b20ee1e139087d0aac1ba0154869b42 |
| 01&#95;concept&#95;candidates / bg-307d4d95f34ca80db03d407f78a5c882 | background | collected | 1 | 1 / 0 / 0 | resp&#95;05f07dd5d51814ba006b20ee1c3aa087d098428b60472a7f5d |
| 01&#95;concept&#95;candidates / bg-34a158c72f20448700079971372c0afd | background | collected | 1 | 1 / 0 / 0 | resp&#95;08af5c53353cee04006b20edf4885887d08cfd44438355a812 |
| 01&#95;concept&#95;candidates / bg-7273b40b8dec8490f10f89bc67f67940 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0484533468ed0235006b20ef55415c87d0a53515afe1ee606c |
| 01&#95;concept&#95;candidates / bg-bb9899e64c6fe24f8ded674945119874 | background | queued | 1 | 0 / 0 / 0 | resp&#95;05dfb2302d34eedb006b20ef5367c887d0b047a323e28ef433 |
| 01&#95;concept&#95;candidates / bg-4fc2da9bd590d88c93487903d859c371 | background | collected | 1 | 1 / 0 / 0 | resp&#95;059bcc5b26ab3826006b20edf6928487d0bd140f622c4c6cb9 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
