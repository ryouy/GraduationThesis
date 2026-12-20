# Graduation Thesis｜LLMにおける抑制概念と意味的距離

<!-- github-only:start -->
[![Web](https://img.shields.io/badge/Web-2563eb?style=flat-square&logo=googlechrome&logoColor=white)](https://ryouy.github.io/GraduationThesis/)
<!-- github-only:end -->

[現行プロトコル v1.1](docs/main_experiment_protocol_v1_0.md) ｜ [02〜05 実行記録・再現ガイド](main_experiment/COMPLETED_RUNS_02_05.md)

LLMへの抑制指示（Avoid X）とCueの意味的距離が、生成直前の内部表現および出力にどう関連するかを検証する卒業研究。

## 本実験の進捗

更新：2026-12-19。

| 工程 | 確認された成果 | 状態 |
|---|---|---|
| 01 | X/Y候補の順位固定 | 完了 |
| 02 | 探索入力3,648文（生成3,746文のうち固定スロットに対応） | 完了 |
| 03 | Qwen2.5-0.5B、全24層Hidden State、3,648/3,648文 | 完了 |
| 04 | 探索38ペア・24層＝912層のProbe結果 | 探索完了 |
| 05 | 探索Probeを照合しCue対象38ペアをGitHubへ引き継ぎ | 前半完了 |
| 06 | 06初期5,320件＋06.5追加1,140件＝Cue候補6,460件をGitHubに保存 | 候補生成・保存完了（品質未承認） |
| 07 | 38ペア×24文＝912文、関連20＋無関係4/ペア、Spearman目標38/38 | **正式終了（研究者による監査免除・仕様例外承認）** |
| **08** | **Qwen2.5-0.5B、1,900入力×24層。GitHub Releasesに全8チャンク保存、各assetのSHA-256記録** | **Hidden State取得・保存完了（07例外入力による先行実験）** |
| 05後半 | X/Y各32文の独立確認、AI監査・Colab人手監査、9,999回置換、BH補正 | **実装済み、正式確認・採択は未実行** |
| 09 | 固定Probe・Logit Lens（08凍結成果を使用） | **1,900入力・8チャンク保存済み（Lens完了・探索Probeのみ）** |
| 10 | 9,500回答・8チャンク、独立検証PASS | 完了 |
| 11 | 回答評価・人手検証 | 次工程・未実施 |
| **12** | **09・10凍結データを用いた探索的統計分析（38ペア・1,900入力・9,500回答・全24層、図25点・表19点をColab生成）** | **探索的解析実行済み（正式解析・GitHub成果物保存は未完了）** |

**07は2026-12-18に研究者の明示的な例外承認で正式終了しました。** [07確定runのmanifest](main_experiment/runs/v0100-cue07-override-freeze-20261218/manifest.json)と[終了承認記録](main_experiment/runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)に、AI品質・意味重複・人手監査を**未実施のまま免除した**こと、および旧選定目的`max_gap`の仕様差異を例外容認したことを記録しています。これは品質監査に合格したことを意味しません。08へ渡した[例外採択済み912文CSV](main_experiment/runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)は凍結済みです。08では例外を引き継いだ先行実験として1,900入力分のHidden Stateを収集し、[GitHub Releases（8チャンク、SHA-256付き）](https://github.com/ryouy/GraduationThesis/releases/tag/phase08-v011-08-main-20261218)に保存しました。ただし、05後半の独立確認・BH補正は**未実施**であり、09の正式Probe主指標は未確定です。

**38ペアは正式採択38概念を意味しません。** 主解析は事前指定の最大25概念、追加の合格ペアは別途探索・感度分析として保持します。


## 09・10の実績（2026-12-18）

09は1,900入力のLogit Lens・探索Probe raw値を8チャンクに保存済み（manifest: `complete_lens_probe_exploratory_only`）。05独立確認・BH・正式Probeは未完了。10は1,900入力×5反復＝9,500回答を8チャンクに保存し、研究者が別Colabで全件展開・独立検証を実施しPASS（欠損・重複・想定外ID各0、SHA-256全8一致、各seed 1,900件、各条件4,750件、08入力属性・トークン数一致、GET 19回・書込み0）。生成契約の乱数方式は訂正記録に明記し既存成果物は維持。11の意味同定・Cue妥当性・人手評価は未実施。12は探索的解析を実行済み（正式確認前）。07監査免除・05後半未完了を引き継ぐ。09の圧縮データの独立全件検証は本更新では未実施。

[09 manifest](main_experiment/runs/v011-09-main-20261218/phase09/manifest.json)・[10 manifest](main_experiment/runs/v011-10-main-20261218/phase10/manifest.json)・[10独立検証](main_experiment/runs/v011-10-main-20261218/phase10/independent_verification.json)・[生成契約訂正](main_experiment/runs/v011-10-main-20261218/phase10/generation_contract_erratum.md)

## 12の主要結果と進捗（2026-12-19／探索的）

[12 統計分析Notebook（実行出力・図付き）](main_experiment/notebooks/reproducible_colab/12_statistical_analysis.ipynb)で09の1,900入力・24層のLogit Lens／探索Probeと、10の9,500回答を検証して読み込み、**38概念ペアの探索的統計解析を実行済み**。Colabで**図25点・表19点・ZIP**を作成（GitHubへの成果物永続保存は未確認）。

| 観点 | 今回の結果 |
|---|---|
| Xの明示的言及率 | Neutral **49.45%** → Avoid **23.01%**（**−26.44ポイント**） |
| L24 Logit Lensの同一Cue対応差 | Avoid−Neutral **−1.143**（38ペアでクラスターブートストラップ95%CI **[−1.369, −0.922]**） |
| L24探索ProbeとdXの相関（Avoid） | 38/38ペアで負、平均Spearman **−0.445**（dY調整後の平均偏順位相関 **−0.470**） |
| L24 Logit LensとdXの相関（Avoid） | 35/38ペアで負、平均Spearman **−0.316**（dY調整後 **−0.342**） |
| Neutral条件でも同様の距離関係 | Probe 35/38ペア、Lens 34/38ペアで負の相関 |

**追加のColab別セル（本体Notebookには未統合）の暫定結果：** L24探索Probeで、同じ関連Cueのスコア差（Avoid−Neutral）の38ペア平均 **−0.365**、概念ペア別のdXに対するOLS傾き差の平均 **−1.159**。ユーザーが共有した図に基づく値であり、**dY未調整**、検定結果・CI・CSVのGitHub保存は未確認。

**暫定的な考察：** 禁止指示はXの明示的言及とX側の相対的な語予測を減らす一方、Xに近いCueほど内部のX側スコアが高いという距離依存的関係は残る。ただし、Probeは独立確認・BH補正・正式標準化前の探索raw値。07は品質監査免除による例外採択、11の意味的同定・人手監査は未実施。dYは固定しておらず、相関・回帰で統計的に調整したのみ。**正式な12a〜i全工程完了や因果関係・逆説的効果の証明とは扱わない。**

進捗の詳細：[management/STATUS.md](management/STATUS.md)。

## 今後の追加検証・共通実装方針（2026-12-20）

- **乱数変動に対する頑健性検証**：同一条件で5反復を基本とし、対応モデルではSeedを変更する。10では既に1,900入力×5反復＝9,500回答が保存済みのため、まず既存反復の乱数契約を確認し、反復別効果量・平均・標準偏差・方向一致を評価する。追加生成は必要性を確認してから行う。反復を独立標本として水増しせず、p値を単純平均しない。
- **モデル横断検証**：現行モデルを基準にQwenの別モデル・サイズ、およびGPT、Claude、Gemini、DeepSeek、Llama等を候補として比較する。刺激・条件・評価基準を原則固定し、モデル固有のテンプレートやトークナイザの差を記録する。内部表現を取得できないAPIモデルは出力評価に限定し、内部指標の比較とは区別する。対象モデル・反復数・解析計画は追加実験前に確定する。
- **全API処理の並列化（今後の全Notebook共通要件）**：生成・AI評価等の独立リクエストは原則として非同期並列処理し、モデル・Seed・概念ペア間も依存関係のない範囲で並列化する。RPM/TPM・同時実行数・予算上限を制御し、指数バックオフ、チェックポイント、要求IDによる重複防止、進捗・料金記録を備える。依存工程のみ逐次実行し、結果の順序・対応関係と再現性を維持する。

以上は今後の計画・実装要件であり、追加実験の完了や現行プロトコルの変更を意味しない。

## 使用した実行入口・正式データ

| 工程 | 実行入口 | 実行環境 |
|---|---|---|
| 01 | [正式候補ノートブック](main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100_production.ipynb) | Mac/Jupyter |
| 02 | [正式文章生成ノートブック](main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) | Mac/Jupyter |
| 03・04 | [成功した統合Colabの固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/6be7f8b251912cbe227ff23f4f350ebf6948a37f/main_experiment/notebooks/phase_02_training/03_04_probe_integrated_v0100.ipynb) | Colab GPU＋CPU |
| 05前半 | [成功した05専用Colabの固定版](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/704f60f19389884216fde1eaa4706e3903540c7f/main_experiment/notebooks/phase_02_training/05_concept_selection_colab_v0100.ipynb) | Colab CPU |

現在の実行入口は[01〜12のColabノートブック一覧（11は未実施）](main_experiment/notebooks/reproducible_colab/README.md)に整理しています。12はColab実データで実行済みですが、他工程を含む全経路の実走検証は未完了です。06・07で実際に作成されたデータは[06/06.5/07の進捗案内](main_experiment/notebooks/phase_02_training/README.md)を参照してください。

詳細なrun ID、固定コミット、研究上の未確定事項は[02〜05 実行記録](main_experiment/COMPLETED_RUNS_02_05.md)へ。その他の試験・旧版Notebookは削除せず、[Notebook索引](main_experiment/notebooks/README.md)から用途を確認できます。

## 概念ペアとGitHubの整理

- **[05で選定した全38ペア（X / Y）](main_experiment/PHASE05_CUE_CANDIDATE_PAIRS.md)**：Probe探索通過。07 Cueは例外採択済みだが、05の独立確認・BH補正による正式概念採択は未完了。
- [GitHubブランチ管理表](management/BRANCH_INVENTORY_20261217.md)：未完了PR・重要コード・マージ済み旧ブランチを区分。

## 自動進捗欄

以下は保存済みmanifestから作られる表示です。**正式な元データ・API要求履歴・監査証跡はREADMEではなく各runのmanifest/checkpointsに保管**しています。

<!-- main-experiment-progress:start -->

本実験の正式元run：[`v0100-bg-main-001`](main_experiment/runs/v0100-bg-main-001/progress.md)。02までの保存記録は同runにあります。03〜05はそれぞれ独立runで保存されるため、この自動欄の工程数だけで進捗を判断しないでください。

- [02の保存・監査記録](main_experiment/runs/v0100-bg-main-001/PHASE02_CLOSURE.md)
- [03の保存済み特徴量](main_experiment/runs/v0100-gpu03-12b0d76aeee9793fc6d6a6ff/progress.md)
- [04の保存済みProbe](main_experiment/runs/v0100-cpu04-bdbbfea8e88e670c44643aaf/progress.md)
- [05のCue引き継ぎ](main_experiment/runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md)
- [06の5,320候補のexport manifest](main_experiment/runs/v0100-cue06-local-dbfaf57b4d62cb129aa29bd8/exports/manifest.json)
- [06.5の1,140追加候補のreport](main_experiment/runs/v0100-cue065-round01-001/augmentation/report.json)
- [07の暫定912文・元の選定診断](main_experiment/runs/v0100-cue07-continuous-provisional-001/manifest.json)
- [07の研究者例外承認による正式終了・凍結912文](main_experiment/runs/v0100-cue07-override-freeze-20261218/manifest.json)
- [12月23日（水）ラボミーティング向けの説明](main_experiment/runs/v0100-cue07-override-freeze-20261218/LAB_MEETING_20261223.md)
- [08 Hidden State収録済み：1,900入力・24層・Releases 8チャンク](https://github.com/ryouy/GraduationThesis/releases/tag/phase08-v011-08-main-20261218)
- [05後半：Colab人手監査付き独立確認・BH補正（未実走）](main_experiment/notebooks/reproducible_colab/05_concept_selection.ipynb)
- [09 Probe / Logit Lens（全件保存済み、探索Probeのみ）](main_experiment/notebooks/reproducible_colab/09_probe_logit_lens.ipynb)

全APIジョブ・ハッシュ検証・旧版実験の根拠は元のmanifest、progress_index.json、Git履歴に保持します。

<!-- main-experiment-progress:end -->

## 研究の進め方

概念候補の順位固定 → 説明文生成・探索Probe（済） → Cue生成（済） → **07 Cue選定（研究者例外承認で終了・凍結）** → **08 Hidden State取得（1,900入力・24層保存済み、07例外採択による先行分析）** → **05後半：独立確認・BH補正（実装済み、未実行）** → 09 Probe / Logit Lens（保存済み、探索Probeのみ） → 10回答生成・独立検証（済） → **11回答評価（未実施）／12探索的統計解析（実行済み・正式確認前）**。

[実行基盤](main_experiment/README.md) ｜ [工程管理](management/STATUS.md) ｜ [工程間契約](management/DEPENDENCIES.md)
