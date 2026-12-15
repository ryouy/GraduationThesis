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

最終保存：2026-12-15T07:39:34.163808+00:00　｜　[manifest](main_experiment/runs/v0100-bg-main-001/manifest.json)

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
| 01 X/Y候補・距離・順位 | CPU/API | 11 / 50 X候補 | 実行中 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 4,000 説明文（計画値） | 未開始 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 20, "x&#95;ranked": 10, "y&#95;ranked": 200}, "家具": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "植物": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "楽器": {"x&#95;generated": 20, "x&#95;ranked": 0, "y&#95;ranked": 0}, "海洋動物": {"x&#95;generated": 20, "x&#95;ranked": 1, "y&#95;ranked": 20}}, "x&#95;generated": 100, "x&#95;ranked": 11, "y&#95;eligible": 162, "y&#95;ranked": 220} ／ 再開位置 candidate generation/audit/ranking ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施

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
| API使用トークン | 242360 |
| API費用 USD | 0.06765163999999999 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 4598678 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（84ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 61,337 | 181,023 | 0.067652 | 0.052967 |

**Batch / Background：実行・送信確認中 13 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 71**


run予算：20.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 01&#95;concept&#95;candidates / bg-7cf6e9ab893675de26c03fde9d694b80 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;05eb05a59b0c5302006b20ed6cdef887d0be432f4503ecc365 |
| 01&#95;concept&#95;candidates / bg-e3c78a3fce2dec91178c04b199073639 | background | in&#95;progress | 1 | 0 / 0 / 0 | resp&#95;06391ea603be8612006b20ed6b056487d0a457bc6cfaeace0e |
| 01&#95;concept&#95;candidates / bg-961c4f1939045080ea9cea1ecc5ce5f5 | background | queued | 1 | 0 / 0 / 0 | resp&#95;00e8acf73a555aa2006b20ee959e3487d0be2b7fb54bd77282 |
| 01&#95;concept&#95;candidates / bg-1314952534dd82dd94c10b27eb536bda | background | queued | 1 | 0 / 0 / 0 | resp&#95;063716aca27b3efc006b20ee93ae8887d090719ab133b88fdc |
| 01&#95;concept&#95;candidates / bg-e88da93ab08488d3b7a921e163b4653e | background | collected | 1 | 1 / 0 / 0 | resp&#95;0cebee2eba5a2fa2006b20ed400a9487d08f6f344c6b7c2ce9 |
| 01&#95;concept&#95;candidates / bg-0683c2edb29eac7c7699248f21ee43c0 | background | collected | 1 | 1 / 0 / 0 | resp&#95;06c4aa75dfd1b61e006b20ed0fcbe087d0a2bd674e03fc0443 |
| 01&#95;concept&#95;candidates / bg-ff9f48f414d9643cf8f75ea037e4d994 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0a058b861232da51006b20ee6e8ab887d09275d7dac1c72c23 |
| 01&#95;concept&#95;candidates / bg-4ab0003a8a1dc037b22f3c963efd2c05 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0f41053c983588b8006b20ecdcfe5c87d0b0b0a01105844cfe |
| 01&#95;concept&#95;candidates / bg-43773c8a5cea482827786211b0e59198 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0b964729a10544c8006b20ee4ac54c87d08c7b2cc5660c99f9 |
| 01&#95;concept&#95;candidates / bg-23dab22d6db2ffa4cde6713b3780be02 | background | queued | 1 | 0 / 0 / 0 | resp&#95;006745ce0ba20335006b20ee48f01c87d091dca35f447093d8 |
| 01&#95;concept&#95;candidates / bg-335b335f7f1249e9e825a0e6450f9968 | background | collected | 1 | 1 / 0 / 0 | resp&#95;06bda63f0a8261d4006b20ecdf4f2887d0aa1e89c221936336 |
| 01&#95;concept&#95;candidates / bg-ecc4753dc93674fc7aafa70a20c27f6e | background | collected | 1 | 1 / 0 / 0 | resp&#95;066100123ee55606006b20ecae215887d0984374be08dd511d |
| 01&#95;concept&#95;candidates / bg-4159f3c942c7483533ddac4617cf5c09 | background | queued | 1 | 0 / 0 / 0 | resp&#95;026bcf35054f49c6006b20ee20b28887d08458d43f5a9e5425 |
| 01&#95;concept&#95;candidates / bg-df8a6dc94a11f20a6a03257ec52e81d1 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0ecbc027c756be44006b20ee1e139087d0aac1ba0154869b42 |
| 01&#95;concept&#95;candidates / bg-307d4d95f34ca80db03d407f78a5c882 | background | queued | 1 | 0 / 0 / 0 | resp&#95;05f07dd5d51814ba006b20ee1c3aa087d098428b60472a7f5d |
| 01&#95;concept&#95;candidates / bg-9f9550be7591ce0b5cf22dca17fabb76 | background | collected | 1 | 1 / 0 / 0 | resp&#95;09005c275de1299e006b20ecac0f9887d0b5a51449208a9432 |
| 01&#95;concept&#95;candidates / bg-69a696a2040df1b777c7517ad32ed1bf | background | collected | 1 | 1 / 0 / 0 | resp&#95;0a45f294917c3fd4006b20ecaa27d887d0a684b79b078ec248 |
| 01&#95;concept&#95;candidates / bg-9ef29406ee2124e5037d9e3a70f49105 | background | collected | 1 | 1 / 0 / 0 | resp&#95;023c61b96c6bd669006b20eca85f8c87d08009be31404806d7 |
| 01&#95;concept&#95;candidates / bg-4fc2da9bd590d88c93487903d859c371 | background | queued | 1 | 0 / 0 / 0 | resp&#95;059bcc5b26ab3826006b20edf6928487d0bd140f622c4c6cb9 |
| 01&#95;concept&#95;candidates / bg-34a158c72f20448700079971372c0afd | background | queued | 1 | 0 / 0 / 0 | resp&#95;08af5c53353cee04006b20edf4885887d08cfd44438355a812 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>


<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・監査 → Hidden State抽出・Probe学習 → Cue生成・選定 → 独立確認・BH補正 → データ凍結 → 内部測定・回答生成 → 統計解析。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
