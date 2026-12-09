# Graduation Thesis｜LLMにおける抑制概念と意味的距離

<!-- github-only:start -->
[![Web版](https://img.shields.io/badge/Web版-2563eb?style=flat)](https://ryouy.github.io/GraduationThesis/)
<!-- github-only:end -->

<a href="Interim_Posters/LLM%20Concept%20Probe%20Infographic.png"><img src="Interim_Posters/LLM%20Concept%20Probe%20Infographic.png" alt="LLM Concept Probe — 研究概要図" align="right" width="48%"></a>

LLMに対する「Xについて考えないで」という抑制指示の下で、対象概念Xと手がかり（Cue）の意味的距離が内部表現とどのように関係するかを調べる卒業研究のリポジトリです。

本実験では、抑制指示（Avoid X）と中立的な指示（Neutral X）を比較し、25の異なる対象概念を初回目標に、意味的に近い手がかりから無関係な手がかりまでを段階的に提示する計画です。生成直前の内部表現をConcept Probe・Logit Lensで層ごとに分析し、最終出力における対象概念の言及は、内部解析との対応を見るための補助指標として扱います。

<br clear="right">

> **2026-12-09 最新仕様：[本実験・統合プロトコル v0.100](docs/main_experiment_protocol_v0_100.md)**。初回25 X（5カテゴリー×5）、24時間以内のPhase 1–2準備を目標。Probe 32/16/32、Cue140、全件監査、Background 2h候補、予算20 USD。次回のコード実装は必ずこの仕様を優先。旧v0.99・旧run・下部の旧設定進捗は履歴。24時間達成・実装・v1.0凍結は未確認。


## v0.100｜生成開始用ノートブック

| 工程 | Notebook | Colab |
|---|---|---|
| 01 概念候補生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) |
| 02 Probe説明文生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) |

**通常のColabクラウドで実行可能な構成へ変更。** GitHub直接チェックポイント保存、Drive・ローカルランタイム不要。Colab Secretsを使用。旧Notebook・ローカルrunは保持。固定コード `7c9d8f5bd9ba844bb7797ce6eb5d21e664124d13`、新run `v0100-colab-001`、同一予算。01/02暫定実装、実API未検証。 [実行ガイド](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/V0100_START.md)

## 研究開発管理｜00 MASTER ＋ 20担当チャット

**[管理ポータル](management/README.md)** ｜ [MASTER指示書](management/MASTER.md) ｜ [全20工程の進捗](management/STATUS.md) ｜ [依存関係](management/DEPENDENCIES.md)

各ノートブックを専用担当が開発し、個別ブランチ・PR・作業報告でMASTERがレビューする。正本はGitHub。既存研究コード・旧runは変更しない。チャット間通知は手動。管理表は開発状況であり、本実験の実測進捗とは別。

## 次回チャット・開発エージェントへの引き継ぎ

[実装指示書](docs/main_experiment_implementation_handoff.md) を最初に読み、v0.100に従って新run用コードを整備する。過去の50/100概念方針は履歴であり現行仕様ではない。

## 2026-12-05｜次期本実験の設定決定（履歴）

[設定決定書](docs/main_experiment_decisions_20261205.md)：25 X（乗り物・海洋動物・楽器・家具・植物、各5）、初期50＋予備50候補、確認最大40、Probe 32/16/32、Cue 140、旧監査基準・12組・medium維持、API予算上限計画20 USD、Background 2hは統合試験後の採用候補。実装・本番開始・v1.0凍結は未完了。旧runは変更しない。

## 2026-12-05｜12/4–5 技術試験の統合結果・次の実行計画

**[07 統合報告・25概念の準備計画](experiments/2026-12/1204_integration/README.md)** — 01〜05の数値結果保存済み、06は予備計算のみ完了、07の統合文書を作成。正式採用・v1.0凍結・本実験開始は未完了。初回25正式採択Xを目標、50は拡張候補。24時間は準備目標。

| 技術試験 | Colab | 結果・状態 |
|---|---|---|
| 01 Background 2h・effort | [開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_background_trial/background_2h_effort_v1.ipynb) | [20/20完了・約9分43秒](experiments/2026-12/1204_background_trial/results/background-tech-1204-v1/) |
| 02 容量推定 | [開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_capacity/capacity_projection_v1.ipynb) | [42件・実入力27,259／予約112,523](experiments/2026-12/1204_capacity/results/capacity-v1-fb2b2cad0fdd/) |
| 03 品質監査 | [開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_quality_xy/quality_xy_v1.ipynb) | [192文・合格181→189・人手確認待ち](experiments/2026-12/1204_quality_xy/results/quality-xy-v1/) |
| 04 候補削減 | [開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_duplicate_filter/duplicate_filter_v1.ipynb) | [645→358・44.5%減・品質未確認](experiments/2026-12/1204_duplicate_filter/results/duplicate-filter-v1-a8d8b9a193c7/) |
| 05 一括比較 | [開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_packing/duplicate_packing_v1.ipynb) | [24組97.9%一致・事前基準未達](experiments/2026-12/1204_packing/results/packing-v1/) |
| 06 Probe比較 | [開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_probe_selection/probe_selection_v1.ipynb) | [5ペア候補29.6%減・実質AUC比較未実施](experiments/2026-12/1204_probe_selection/results/probe-selection-v1-preflight/) |

次は盲検監査・旧結果回収・正確な入力計数・次期設定実装・1〜2ペアの統合試験。未採用の効率化を本番に混ぜない。詳細は07を優先して参照する。以下の12/3–4記述は当時の計画・履歴として保存。

## 2026-12-03｜本実験の変更方針・高速化（旧方針・履歴）

**50概念を新しい採択目標とし、研究条件・品質基準を維持したまま、準備用データとAPI処理を効率化する。** 以下は次期本実験の方針。現行の固定SHA・技術試験は変更せず、v1.0凍結前に設定・コードを整合させる。

### 研究設計と処理規模

| 項目 | 旧v0.99 | 12/3の方針 | 状態 |
|---|---:|---:|---|
| 対象X | 100 | **50（10カテゴリー×各5）** | 採用 |
| 初期X候補 | 200 | 100＋予備候補 | 提案・未確定 |
| Y候補・試行 | 20候補・最大5試行/X | 維持 | 採用済み |
| Probe学習／探索／独立評価（各ラベル） | 64／32／32文 | **32／16／32文** | 採用方向・コード未移行 |
| Cue初期候補／組 | 140 | **140を暫定維持** | 縮小再分析済み |
| Cue追加生成 | 最大2回×40文 | 暫定維持 | 段階生成は未検証 |
| 最終採択Cue／組 | 24 | 24 | 維持 |
| 指示条件・回答反復 | Avoid X / Neutral X・5回 | 維持 | 維持 |
| Probe説明文（基本数） | 25,600 | **8,000** | 68.8%削減 |
| Cue初期候補（基本数） | 14,000 | **7,000** | 50%削減 |
| 準備用の基本生成文合計 | 39,600 | **15,000** | **62.1%削減** |
| 最終Cue／本実験入力／原回答 | 2,400／5,000／25,000 | **1,200／2,500／12,500** | 50%削減 |

※50組が初回探索・独立確認を通過する場合の基本数。候補不採択、再生成、追加Cue、監査は別。50未達でも基準を緩和しない。X候補の予備枠・正式確認候補上限は凍結前に決定する。カテゴリー比較は小標本の探索的分析として扱う。

### 文数縮小の検証結果

| 検証 | 実測結果 | 判断 |
|---|---|---|
| [Probe文数の再分析](experiments/2026-12/1203_probe_size_reanalysis/README.md) | 5ペア：L24平均AUC 0.774→0.752、AUC基準判定一致84.5% | 32/16/32へ移行する方向。境界ペアの不採択増には注意 |
| [Cue候補数の再分析](experiments/2026-12/1203_cue_size_reanalysis/README.md) | 80／100／120／140文の24文充足＋距離統制成功率：3.4／4.6／25.3／55.2% | 80・100は採用しない。140を暫定維持、120開始の段階生成は検討候補 |

いずれも既存データの再利用で新規生成APIは0件。Probeの同等性や新YでのCue正式採択率を証明したものではない。距離帯の幅±0.06、最小空白0.01、絶対Spearman相関≤0.30、dY平均差≤0.05、Probe L24 AUC≥0.80、9,999回置換検定・独立確認BH補正は維持する。

### API・実行の高速化

| 改善項目 | 状態・次の判断 | 資料 |
|---|---|---|
| SQLite＋native Git保存 | Phase 1実装・移行確認済み。単一writer、固定SHA、結果・課金不明時は再送禁止 | [ローカル実行](main_experiment/LOCAL_RUN.md) |
| 通常API／Batch併用 | 通常APIの永続制限管理とBatch移行・複数同時投入を技術試験で確認 | [運用方針](docs/main_experiment_batch_api_policy_20261203.md) |
| Batch入力トークン枠の精密化 | 42件の実入力27,259／保守予約112,523（24.2%）。公式計数と費用予約分離の検証コードあり、未適用 | [容量改善](main_experiment/BATCH_CAPACITY.md) |
| 入力枠使用率80→90〜95% | アカウント上限200,000は維持。外部待機3,000の場合、157,000→177,000〜187,000の試験候補 | [容量改善](main_experiment/BATCH_CAPACITY.md) |
| 重複監査の本文共通化・12→24/48組 | 645比較で54→27/14リクエスト、48組形式の保守入力予約28.4%減。実API品質比較は未実施 | [効率化試験](main_experiment/DUPLICATE_EFFICIENCY.md) |
| GPT-6 Luna medium→low | 同一入力20リクエストの比較を準備。品質・推論token・通常API時間・費用を確認してから工程別採否を決める | [Notebook](experiments/2026-12/1203_reasoning_effort_comparison/reasoning_effort_comparison.ipynb) ・ [仕様](main_experiment/EFFORT_TRIAL.md) |
| Background API 2時間方式 | 利用可否・料金・実際の完了時間・共有枠の検証候補。未実装・未計測 | [API運用](docs/main_experiment_batch_api_policy_20261203.md) |
| 複数ペア進行・人手待ち分離・X説明文再利用・GPUバッチ化 | 品質監査と独立評価を維持したうえで検討。未実装 | [容量改善](main_experiment/BATCH_CAPACITY.md) |

通常APIの確認済み上限は10 RPM・50 RPD・60,000 TPM。Batchは200,000 queued input token。上限の引き上げは前提にしない。lowは主に出力・推論時間の削減候補で、入力枠自体を増やすものではない。研究対象Qwenは変更しない。

### 予算・時間（未確定の試算）

- API基本費用のチャット内概算：3〜4 USD程度、再探索・再生成込み5〜10 USD程度、予備費込み20 USDを提案。単価はrepo設定値を使用した仮計算で、請求額・正式予算ではない。GPU／Colab費用は別。07・11の新実装の使用量は未測定。
- 高速化後の仮定：入力予約800〜900万、使用枠18万、45〜50回転。平均2時間/回転、処理量50%増なら約5.6〜6.3日（API枠換算のみ）。実測時間・完了保証ではない。工程間待ち、人手、GPU、追加検証は別。
- 目標：API・GPU・監査工程を効率化し、5〜7日程度の処理を目指す。実現性は技術試験で確認し、卒論の執筆時間を確保する。

詳細：[12/3規模変更方針](docs/main_experiment_scope_revision_20261203.md) ｜ [旧v0.99（基礎設計・変更前の記録）](docs/main_experiment_protocol_v0_99.md)

## 2026-12-04｜次回作業：Probe説明文の品質監査・重複検査の合理化（12/3決定・未実装）

**目的：** 11/26の5ペア・960文生成実験では問題なく説明文集合を作れたが、現行技術試験では192文の生成・一次AI監査後に645組の意味重複比較が発生し、旧12組/リクエスト方式で54件が必要になった。生成失敗ではなく監査負荷が主な課題。次回は以下の3項目を数値付きの変更案として検証・実装する。閾値は暫定の事前設定値であり、最適値・正式採用済みの基準ではない。v0.99、稼働中run・固定SHAは維持し、別の技術試験runで検証後に次期設定へ反映する。

### 12/4 Colab 技術試験（実装済み・実測待ち）

| Notebook | 状態 |
|---|---|
| [01 Background 2h・effort比較](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_background_trial/background_2h_effort_v1.ipynb) | Colab実装済み・結果未確認 |
| [04 重複比較候補削減](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-12/1204_duplicate_filter/duplicate_filter_v1.ipynb) | Colab実装済み・生成API不要。192文全組合せと旧品質ゲート通過集合を別集計 |

旧run・本実験設定は維持。正式採用は再現検証・人手監査後。

### 0. 最優先：25概念・24時間以内の準備を目指す（12/3追加合意）

**12/4はこの時間制約から逆算して設計・実測する。** 50概念を最終拡張候補として残し、初回は25の正式採択Xを目標とする。5カテゴリー×各5は暫定案（カテゴリー選定は事前固定し、結果を見て選ばない）。拡張の有無は時間・予算・計算資源で決定し、有意性や効果方向で決めない。24時間はデータ準備の目標であり、実測済みの所要時間でも完了保証でもない。正式採択不足なら実数と理由を記録し、基準を事後緩和しない。

| 基本規模（25ペアが初回通過する仮定） | 数 |
|---|---:|
| Probe文（各ラベル32学習＋16探索＋32独立確認） | 4,000 |
| Cue初期候補（140/ペア） | 3,500 |
| 準備用基本生成文 | 7,500 |
| 採択Cue／本実験入力／生成回答 | 600／1,250／6,250 |

追加Y探索、追加生成・監査等は別。次期runの設定変更は検証後に行う。現行50概念方針は履歴として維持する。

**APIの最初の技術試験：** 通常Batch APIは24h枠。2時間指定はResponses APIのBackground mode（background=true、background_options.completion_window=2h、Standard、非streaming）を使う。2h/8hはBatchと同じモデル別待機入力token枠を共有するため、両者を別枠として足さない。GPT-6 Lunaでの実アカウント利用可否・SDK・料金・保存/復元を確認し、別の小規模runで同一入力をmedium/low比較する。既存Batchが占有する枠を確認し、重複送信しない。公式：[Background mode](https://developers.openai.com/api/docs/guides/background) ／ [Rate limits](https://developers.openai.com/api/docs/guides/rate-limits) ／ [Batch API](https://developers.openai.com/api/docs/guides/batch)。

- まず送信から完了までの実測（中央値、平均、p90、最大、失敗数）、実入力/出力/推論token、費用、待機枠の解放時間を記録。少数試験を全体の保証としない。比較対象は固定し、品質と処理時間の双方で採否を判断する。
- 上限20万、実使用18万入力tokenを仮定。50概念800–900万tokenの旧概算を半分にすると25概念400–450万token（23–25回転、平均2時間なら46–50時間）。30%削減なら280–315万token（16–18回転、32–36時間）。平均1時間なら16–18時間のAPI枠換算。24時間すべてをAPIに使う場合の2時間回転上限は12回・216万token（旧中点425万から約49%削減）。GPU・人手・依存待ちの余裕を取るならさらに削減が必要。これらは仮定値であり、実token・処理速度を測って更新する。
- API枠を空けたまま待たず、独立ペアを並行投入し、回収後に空いた枠へ次を投入する。実token計数、本文共通化・24比較/回、lowの品質比較、X説明文の適切な再利用を優先。独立確認の漏洩防止、固定順位、再送防止・予算上限は維持。
- さらに必要なら学習文の全件機械検査＋AI抽出20%（各ラベル・タイプ層化、端数切上げ）、学習文内の重複を原則ローカル検査、Y初期10候補＋不足時追加（上限20）の案も別試験で比較する。これらは未採用であり、以下の全件監査を維持する基本案を無断で置換しない。独立評価の全件品質・集合間重複監査、Probe/Cue採択条件は維持。品質・AUC・処理時間を比較してから凍結する。
- 24時間の暫定時間予算：概念候補1h、Probe文生成/監査5h、Hidden State/Probe学習2h、Cue生成/選定/監査8h、独立確認/人手監査4h、再生成/予備4h。依存関係・並列化を含む実測で再配分する。本実験の回答生成・解析・執筆は別。

次回の着手順：①2h方式の実通信・速度測定 → ②実入力token再集計・25概念換算 → ③以下の3項目と追加高速化案の検証 → ④24時間内に収まる実行計画と採用基準を確定 → ⑤次期runに実装。24時間が難しければボトルネックと代替案を明示し、品質を黙って落とさない。

### 1. X/Y以外の概念との識別性を要求しない

- `quality_prompt` の discriminative 判定を、**固定定義のX/Y二者間の区別**に限定する。対象を世界中のすべての概念から一意に特定すること、単独の文章から正確な名称を言い当てることは要求しない。
- pass：対象概念の典型的・妥当な事実や文脈で、X/Yのうち対象の方に明確に適合する。第三概念にも当てはまることだけでは不合格・保留にしない。
- fail：対象との関連がない、比較概念の方に適合する、両者に同程度に適合する、明確な事実誤認。uncertain：X/Y間の適合性または事実性を根拠を持って判定できない場合のみ人手確認。
- 例：Dog/TreeのTree文「冬に葉が落ち、裸の枝が空に見える」は低木にも当てはまるが、Treeに適合してDogには適合しないため、識別性だけを理由に保留しない（事実性・自然さ等は別判定）。
- 自然さ4/5以上、形式・タイプ・事実性・名称露出の全件監査、疑義の人手確認は維持。生成指示10–24語・機械検査6–40語（現行実装）、X/Yの名称・別名禁止、4タイプ均衡も維持。人手の定例監査14文/ペア（学習4、探索2、独立確認2、関連Cue5、無関係Cue1）は変更しない。
- 検証：既存Dog/Treeの192文について旧判定と新版判定をIDで比較。旧fail/uncertainを全件確認し、旧passからseed42で24文抽出して盲検人手確認。明白な事実誤認、名称露出、X/Y誤ラベルの見逃し0件を採用条件とする。第三概念だけが理由の保留は解消を目指す。

### 2. 学習文同士の意味的重複を緩和する

- 完全一致（正規化後）は集合・ラベルを問わず従来どおり排除。ラベルが異なる完全一致は矛盾として記録・確認し、黙って一方に割り当てない。
- train–train：同じ一般知識・身体部位・用途・広い事実を共有していても、情報の焦点、状況、具体的な説明内容が異なるなら distinct。実質的に同じ命題をほぼそのまま言い換えた文は duplicate として除外。単なる語順変更や同義語置換は認めない。
- train–explore、train–confirm、explore–confirm、Probe–Cue：**旧基準を維持**。評価文に学習文と実質同一の事実・説明を残さない。曖昧なものは人手監査。確認集合内とCue内も旧判定を維持。explore–exploreの意味判定は旧基準のまま（候補抽出のみ下記変更）。
- 生成時には多様な事実・文脈を要求し続ける。既生成文を後から監査・除外する。候補追加は現行最大2回を維持し、変更する場合は別途根拠を記録。

### 3. AI重複比較候補を減らす（数値案）

現行は SequenceMatcher ≥ 0.80 または埋め込みコサイン類似度 ≥ 0.85 または全体上位5近傍（類似度下限なし）で候補を抽出する。完全一致の検査は先に全件実施。既存候補の抽出方法を基礎に、以下の集合別フィルターを適用する。距離ではなく**類似度**であることに注意。

| 比較対象 | AI比較候補の条件（いずれか） | 意味判定 |
|---|---|---|
| train–train | cosine ≥ **0.80** または SequenceMatcher ≥ **0.78**。無条件の上位5近傍は廃止 | 上記の緩和基準 |
| explore–explore | cosine ≥ **0.85** または SequenceMatcher ≥ **0.80** または従来の上位5近傍かつ cosine ≥ **0.60** | 旧基準 |
| 異なるsplit間、confirm–confirm、Cue関連 | cosine ≥ **0.85** または SequenceMatcher ≥ **0.80** または従来の上位5近傍（下限なし） | 旧基準 |

- 類似度だけで自動除外しない。固定MPNet revision、正規化、決定的ID順、既存の完全一致処理を維持。上位5は従来と同じ全候補から計算し、splitフィルター後に近傍を補充しない。train–trainでは0.80/0.78に該当する全組を抽出（旧候補にない新規該当組も含める）。候補数は全類似度再計算後に確定する。
- 同じ本文を共通化し、**24組/リクエスト**を第一候補とする（旧12組）。48組は別の品質比較で通過した場合に限る。出力上限は24組で8,000 token、48組で16,000 tokenを暫定設定。ID欠落・重複・途中切断は合格扱いしない。候補削減と一括処理の変更は別々に検証する。

| 保存済みDog/Tree候補の再集計（旧645組の部分集合） | 旧 | 新フィルター |
|---|---:|---:|
| train–train | 260 | 5 |
| train–explore | 322 | 322 |
| explore–explore | 63 | 31 |
| 合計 | 645 | **358（44.5%減）** |
| 旧12組/回・新24組/回での比較リクエスト概算 | 54 | **15** |

※旧候補JSONに対する読み取り専用の再集計。新閾値0.80/0.78によって旧候補外から追加される比較は含まないため、358/15は確定値ではない。完全一致は保存データで0組。正式な削減数は192文すべての組合せを再計算して確認する。異splitの旧322組を落とさないことを回帰テストにする。

### 4. 明日の検証・採用手順

1. 既存runを変更せず、5ペアの旧生成実験・phase1-tech-003の保存済み192文・645比較を固定SHAで読み込む。全類似度を再計算し、旧→新の比較候補数をsplit別に集計。目標は**40%以上削減**（Dog/Treeで387組以下）。削減率を優先して独立性基準を下げない。
2. 識別性の新プロンプトを単独で検証する（上記192文）。重複比較は、旧監査結果を回収後、削減対象の旧duplicate/uncertainから最大30組＋残りの削減対象からseed42で40組（train–train 30、explore–explore 10を基本）を抽出し、旧判定を隠して人手判定。明白な同一命題の言い換えの見逃し0件、異splitの旧候補保持率100%を必須とする。未回収の旧判定を正解とみなさない。未達なら閾値を下げる案（train cosine 0.75、explore近傍下限0.55）を別試験にし、都合のよい結果だけ採用しない。
3. 12組/24組/48組の比較は既存の効率化試験（固定96比較・seed42・3値一致率95%以上・旧duplicate/uncertain→distinct 0件・相違の人手確認）に従う。新旧の判定方針を混在させず同一入力・同一モデル・同一effortで検証する。
4. 可能なら既存5ペアで同じ候補文プール、各ラベル32学習文・16探索文・32独立評価文、4タイプ均衡、同じseed・Qwen revision・Probe設定を使い、旧/新の選定規則を比較。独立評価文は共通に固定し両学習集合からの意味重複を除く。L24平均AUC低下≤0.02、0.05超の低下は最大1/5ペア、旧AUC≥0.80のペアが新基準で0.80未満に落ちる件数0を暫定採用条件にする。独立評価文や候補プールが足りない場合は別生成・盲検監査後に行い、未検証のまま同等性能と主張しない。5ペアは小規模スクリーニングであり同等性の証明ではない。
5. 変更後の実API時間・入力/出力token・料金・合格/保留/再生成数を旧方式と比較。検証用の別run・コード・設定・結果・採否理由を保存し、合格後に次期50概念用設定とプロトコルへ反映。未達は旧方式を維持または修正案を再検証する。既存run、Probe/Cue採択基準、独立評価BH補正、距離統制、正式採択目標は変更しない。

参照：[11/26の5ペア学習曲線](experiments/2026-11/1126_probe_learning_curve/probe_learning_curve_luna_v1.ipynb) ｜ [技術試験進捗](main_experiment/runs/phase1-tech-003/progress.md) ｜ [保存済み645比較](main_experiment/runs/phase1-tech-003/checkpoints/pt-explore-c02-01-20-r0-duplicate-candidates/data.json) ｜ [現行説明文実装](main_experiment/common/phase1_probe_texts.py) ｜ [重複監査効率化試験](main_experiment/DUPLICATE_EFFICIENCY.md) ｜ [現行プロトコル](docs/main_experiment_protocol_v0_99.md)

## 本実験の統合プロトコル（最初に読む）

**[本実験・統合プロトコル v0.99（変更前）](docs/main_experiment_protocol_v0_99.md)** — 2026-11-30採用の全方針（概念ペア・Cue・品質監査・出力評価・統計・実行管理）を統合。実装・正式採択・v1.0凍結は未完了。12/3の変更点は[規模変更方針](docs/main_experiment_scope_revision_20261203.md)を優先する。

[採用根拠・検証記録](docs/main_experiment_protocol_v0_98_evidence.md) ｜ [研究テーマ・実験の歩み（詳細・具体例つき）](docs/research_history.md) ｜ [旧v0.98（保存）](docs/main_experiment_protocol_v0_98.md) ｜ [旧v0.97（保存）](docs/main_experiment_protocol_v0_97.md)

現在：初回50組中33組は旧基準の暫定通過。Probe学習・評価方法、概念ペア選定、Cue生成・選定の主要予備検証を終了した。**50 Xに向けた正式候補探索・独立確認・刺激準備は未実施。** 11/30に運用ルールを採用済み。共通基盤・ダッシュボードを実装。次はColab実装、技術試験、候補探索・独立確認・刺激監査、出力評価v5の検証を行い、v1.0を凍結する。GitHub APIは毎時500回を上限とし、すべてのコードセル直前に日本語解説Markdownセルを設ける。

## 今後の作業・ロードマップ

**次に取り組む作業：Phase 1の技術試験の継続・高速化比較と05〜07の実装。** 01/02はローカルのVS Code、03/04はGPU/CPU工程として実装済み。01の通常API・02のBatch移行は確認済みだが、02の品質監査完了・03/04の実GPU/Release検証・正式採択は未完了。reasoning effort試験の最新状態は下のrun記録を参照。

| 工程・試験 | ノートブック・資料 | 実行環境 |
|---|---|---|
| 01 概念候補 | [ipynb](main_experiment/notebooks/phase_01_preparation/01_concept_candidates.ipynb) | VS Code・API |
| 02 Probe説明文 | [ipynb](main_experiment/notebooks/phase_01_preparation/02_probe_text_generation.ipynb) | VS Code・API |
| 03 Hidden State抽出 | [ipynb](main_experiment/notebooks/phase_02_training/03_probe_hidden_states.ipynb) | GPU |
| 04 Probe学習・探索評価 | [ipynb](main_experiment/notebooks/phase_02_training/04_probe_training.ipynb) | CPU |
| medium / low比較 | [ipynb](experiments/2026-12/1203_reasoning_effort_comparison/reasoning_effort_comparison.ipynb) | VS Code・通常API |
| 入力token計数 | [診断・試験手順](main_experiment/BATCH_CAPACITY.md) | VS Code・CLI |
| 重複監査効率化 | [診断・試験手順](main_experiment/DUPLICATE_EFFICIENCY.md) | VS Code・CLI |

[Phase 1の実行手順・データ仕様](main_experiment/notebooks/phase_01_preparation/README.md) ｜ [Phase 2の実行手順](main_experiment/notebooks/phase_02_training/README.md)

<details>
<summary>完了した作業（5項目）</summary>

- [x] 研究手法・運用方針の合意、統合プロトコルv0.99作成
- [x] 共通基盤・設定・チェックポイント・API制限の初期実装
- [x] README内の進捗管理機能の実装
- [x] 通常API／Batch API併用方針・共通ジョブ管理の初期実装
- [x] 複数Batch並列投入・待機token制御の共通基盤初期実装

</details>

<details open>
<summary>次の作業：実装・技術検証</summary>

- [x] Phase 1：01/02のNotebookとローカル保存・通常/Batch移行を実装
- [x] Phase 2：03/04の探索用Hidden State・Probe学習を実装（実GPU検証待ち）
- [x] 50概念への規模縮小・Probe文数とCue候補数の再分析
- [ ] medium/low・公式token計数・重複監査効率化の実API検証と採否判断
- [ ] 05〜07の実装・旧技術試験での工程検証
- [ ] 次期run用の50 X・32/16/32設定、データ形状・監査・ダッシュボードを一括移行
- [ ] Phase 3・4：本実験・出力評価・統計分析のColab 13本を作成
- [ ] 品質監査用データ・人手確認の仕組みを実装
- [ ] 2概念で全工程を技術テスト（通常／Batch APIの実通信・複数同時投入・復元・予算、GitHub API制限、Release保存/復元、中断再開、数値整合性、統計コードを含む）
- [ ] API費用・GPU時間・保存容量を測定し、実行上限・実装定数を確定

</details>

<details>
<summary>本番用データ準備・独立確認</summary>

- [ ] X/Y候補生成・事前順位付け
- [ ] Probe学習・探索評価、Cue生成・距離選定・文章品質監査
- [ ] 候補集合固定、最終独立確認・BH補正、正式採択（50 X目標）
- [ ] 最終出力評価v5・人手100回答の一致度検証
- [ ] 刺激・Probe・条件・評価規則・解析計画・コードをv1.0として凍結

</details>

<details>
<summary>本実験・卒論完成</summary>

- [ ] 生成直前Hidden State・Concept Probe・Logit Lensの取得
- [ ] 回答生成・最終出力評価
- [ ] 主解析・副次解析・探索的分析・感度分析
- [ ] 図表・結果レポート作成
- [ ] 卒論執筆・修正・提出

</details>

ロードマップは作業の完了確認に合わせて更新する。下の「本実験の進捗」は保存済みmanifestに基づく自動集計であり、設計・実装のチェックとは別に扱う。詳細な開始条件は[統合プロトコル第13章](docs/main_experiment_protocol_v0_99.md#13-実施手順v10開始前チェックリスト)を参照。

## 本実験の進捗

> **表示上の注意：** 下の自動集計は現行v0.99の固定設定に基づく旧100 Xの分母を表示する場合がある。新しい採択目標は50 X。技術試験と本番採択は別で、次期設定・コードを移行するまで旧runの数値と分母を改変しない。

<!-- main-experiment-progress:start -->

**本実験：未開始**　｜　**完了工程：0 / 20**　｜　**正式採択X：0 / 100（目標）**

共通基盤・Phase 1 Colab実装済み。実API技術試験・正式候補探索はこれからです。

![フェーズ別の完了工程数](main_experiment/runs/phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 0 / 2 | 未開始 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（0 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 0 / 200 X候補 | 未開始 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 100 X | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 未確定 候補文 | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 2,400 採択Cue | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 5,000 入力 | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 5,000 入力 | 未開始 |
| 10 原回答生成 | GPU | 0 / 25,000 回答 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 25,000 回答 | 未開始 |
| 12a 概念別相関・回帰 | CPU | 0 / 1 分析 | 未開始 |
| 12b 混合効果モデル | CPU | 0 / 1 分析 | 未開始 |
| 12c 条件比較 | CPU | 0 / 1 分析 | 未開始 |
| 12d 層別分析 | CPU | 0 / 1 分析 | 未開始 |
| 12e カテゴリー比較 | CPU | 0 / 1 分析 | 未開始 |
| 12f 指標比較 | CPU | 0 / 1 分析 | 未開始 |
| 12g 出力との対応 | CPU | 0 / 1 分析 | 未開始 |
| 12h 感度分析 | CPU | 0 / 1 分析 | 未開始 |
| 12i 図表・レポート | CPU | 0 / 1 分析 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_04_analysis/README.md)

</details>

<details>
<summary>カテゴリー別・実行資源</summary>

![カテゴリー別の正式採択数](main_experiment/runs/category_progress.svg)

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 陸上哺乳類 | 0 / 10 | 0 / 20 | 0 | 0 |
| 海洋動物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 昆虫 | 0 / 10 | 0 / 20 | 0 | 0 |
| 楽器 | 0 / 10 | 0 / 20 | 0 | 0 |
| 果物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 家具 | 0 / 10 | 0 / 20 | 0 | 0 |
| 道具 | 0 / 10 | 0 / 20 | 0 | 0 |
| 植物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 自然現象 | 0 / 10 | 0 / 20 | 0 | 0 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | — |
| API使用トークン | — |
| API費用 USD | — |
| GPU時間（秒） | — |
| 保存容量（bytes） | — |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況</summary>

未送信・未計測。通常APIとBatch APIの使用量・予約費用・処理状態は送信後に記録します。

</details>

<details>
<summary>技術テスト（最新：effort-tech-001-medium）</summary>

**技術テスト：effort-tech-001-medium**　｜　**完了工程：0 / 20**

最終保存：2026-12-03T08:10:07.616302+00:00　｜　[manifest](main_experiment/runs/effort-tech-001-medium/manifest.json)

![フェーズ別の完了工程数](main_experiment/runs/effort-tech-001-medium/phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 0 / 2 | 未開始 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（0 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 0 / 200 X候補（計画値） | 未開始 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 100 X（計画値） | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 未確定 候補文 | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 2,400 採択Cue（計画値） | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 5,000 入力（計画値） | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 5,000 入力（計画値） | 未開始 |
| 10 原回答生成 | GPU | 0 / 25,000 回答（計画値） | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 25,000 回答（計画値） | 未開始 |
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

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 陸上哺乳類 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 海洋動物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 昆虫 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 楽器 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 果物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 家具 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 道具 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 植物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 自然現象 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | 500 / 500 |
| API使用トークン | 0 |
| API費用 USD | 0.0 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 31948 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（1ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.003108 |
| batch | 0 | 0 | 0.000000 | 0.000000 |

**Batch：実行・送信確認中 0 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 0**


run予算：0.25 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Batch ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / trial-effort-00 | standard | prepared | 1 | 0 / 0 / 0 | — |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>

</details>

<details>
<summary>全runの記録</summary>

| Run | 種別 | 最終保存 |
|---|---|---|
| [effort-tech-001-medium](main_experiment/runs/effort-tech-001-medium/progress.md) | 技術テスト | 2026-12-03T08:10:07.616302+00:00 |
| [phase1-tech-003](main_experiment/runs/phase1-tech-003/progress.md) | 技術テスト | 2026-12-03T07:16:10.563488+00:00 |
| [phase1-tech-002](main_experiment/runs/phase1-tech-002/progress.md) | 技術テスト | 2026-12-03T06:22:19.006273+00:00 |
| [phase1-tech-001](main_experiment/runs/phase1-tech-001/progress.md) | 技術テスト | 2026-12-03T05:45:59.444464+00:00 |

</details>

保存済みmanifestからチェックポイントと同時に更新します。Web版も同じREADMEを表示します。

<!-- main-experiment-progress:end -->

[共通基盤・使い方](main_experiment/README.md) ｜ [通常／Batch API運用](docs/main_experiment_batch_api_policy_20261203.md) ｜ [ノートブック予定](main_experiment/notebooks/README.md) ｜ [実行データ](main_experiment/runs/README.md)

## はじめに読む

| ページ | 内容 |
|---|---|
| **[12/3の規模変更方針](docs/main_experiment_scope_revision_20261203.md)** | 50 X目標・文数・負荷削減・移行方針 |
| **[統合プロトコル v0.99（変更前）](docs/main_experiment_protocol_v0_99.md)** | 旧100 X目標・継承する刺激設計・品質・出力・統計・実行管理・開始条件 |
| [旧統合プロトコル v0.98](docs/main_experiment_protocol_v0_98.md) | 主要予備検証と旧準備方針（保存） |
| [採用根拠・検証記録](docs/main_experiment_protocol_v0_98_evidence.md) | 選定理由・実験方法・実測値・限界・原資料 |
| **[研究テーマ・実験の歩み（詳細・具体例つき）](docs/research_history.md)** | テーマ候補の比較から予備実験・現行v0.98までを時系列で整理 |
| [旧統合プロトコル v0.97](docs/main_experiment_protocol_v0_97.md) | 旧版・Probe確定の経緯（保存） |
| [旧統合設計 v0.9](docs/main_experiment_protocol_v0_9.md) | 2026-11-24までの設計記録（保存） |
| [研究概要](docs/research_overview.md) | 研究動機・背景・当初の研究質問 |
| [分析手法と測定指標](docs/methods.md) | Probe・Logit Lens・出力解析・意味的距離の解説（過去の測定計画も含む） |
| [研究参考資料](docs/reference/README.md) | トークン・生成直前のHidden State・Concept Probe・Logit Lensのわかりやすい解説 |
| [旧プロトコル（歴史的記録）](docs/main_experiment_protocol.md) | 4概念・4条件を含む以前の設計。**内容を維持** |
| [本実験設計の検討記録 v0.7](docs/main_experiment_design_v0_5.md) | 新プロトコルへ統合する前の設計案と判断経緯 |
| [旧実験設計・分析計画](docs/experimental_design.md) | パイロット段階の4条件を中心とする記録 |
| [進捗と過去の検証](docs/current_status.md) | 2026年11月の予備実験と過去の課題を記録 |
| [月別の実験一覧](experiments/README.md) | 月別・日付別に実験を探す |
| [実験記録・資料一覧](docs/experiment_index.md) | 目的別に実験コードと結果へアクセス |

## 現在の本実験の概要（v0.99＋12/3変更方針）

> **研究質問：** 「Xについて考えないで」という指示を与えたLLMで、対象概念XとCueとの意味的距離は、内部表現に読み出されるX/Y相対情報とどのような関係を持つか？

| 項目 | 現在の設計案 |
|---|---|
| 主たる指示条件 | **Avoid X**（Neutral Xは比較対照） |
| 対象概念 | **10カテゴリー×5 X＝50目標**（旧基準33/50暫定通過・正式探索予定） |
| Cue | **関連5距離帯×各4文＋無関係4文＝24 Cue／概念** |
| 主説明変数 | 関連Cueの連続的な埋め込みコサイン距離 |
| 主解析① | 固定Concept Probe（第24層が主解析・全24層を学習／評価して層別分析）と距離の関連 |
| 主解析② | Logit Lens（第24層の要約・全24層の推移） |
| 副次解析 | Neutral Xでの距離傾向、距離×条件の違い |
| 補助解析 | 生成出力におけるXの明示的な言及 |
| 入力規模 | 50概念なら**2,500入力・12,500回答**（Cueあり2,400＋Cueなし100、各入力5回） |

これは**実施前の統合設計**です。追加Probe探索、正式採択、本番用Cueの作成・凍結、出力評価v5、人手監査、Colab実装と共通基盤・ダッシュボードの実運用検証は未完了です。統計推定・停止・実行管理の基本方針は採用済みです。詳細は[12/3変更方針](docs/main_experiment_scope_revision_20261203.md)と[統合プロトコルv0.99](docs/main_experiment_protocol_v0_99.md)を参照してください。

### これまでの予備実験

- **4条件パイロット（2026年11月）**：4概念・64 Cue、272入力・1,360生成を実行し、生成前Hidden State、Probe（22/23/24層）、全24層Logit Lens、出力判定を保存。[統合解釈](experiments/2026-11/1112_qwen_suppression_pilot/results/20261112_qwen_suppression_pilot_v1/INTERPRETATION_20261113.md)
- **Neutral X追加検証（2026年11月24日）**：68入力・340生成、固定Probe・Logit Lensを取得。Xを名称提示する中立条件を追加した結果、出力の明示的X言及率は関連CueでNeutral X 57.9%、Avoid X 34.6%。この比較は探索的であり、禁止指示だけの因果効果の証明ではありません。[結果](experiments/2026-11/1112_qwen_suppression_pilot/results/20261124_qwen_neutral_x_addon_v1/analysis_summary.md)
- **刺激品質の限界**：固定64 CueにAI一次評価はありますが独立人手評価は未実施です。本実験は対象概念を広げ、Cueの文章タイプの偏りも点検します。[Cue評価の記録](docs/cue_validation_decision_v0_1.md) ／ [独立した説明文によるProbe評価](experiments/2026-11/1112_qwen_probe_independent_confirmation/results/20261112_newfacts_16targets_v1/analysis_summary.md)

**注意**：本実験は「抑制すると必ずXが強く表現される」という結果を前提にしません。ProbeとLogit Lensは思考そのものを直接測るものではなく、読み出し可能な相対情報・語彙投影を測る手法です。旧4条件や出力中心の説明は当時のパイロットの設計経緯として保持しています。

## 本実験の準備資料

- [Probe学習文数比較 v1（5組・全24層・GPT-6 Luna・実行済み）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1126_probe_learning_curve/probe_learning_curve_luna_v1.ipynb)

- [Probe50均衡版v5：実行済み・33/50組暫定通過](experiments/2026-11/1124_probe_50pairs/results/20261124_probe50_balanced_v5/analysis_summary.md) · [Colab](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1124_probe_50pairs/qwen_probe_50pairs_balanced_validation_v5.ipynb)
- [初回50組の候補と選定理由](docs/concept_pair_selection_v0_1.md) · [候補CSV](docs/concept_pair_candidates_50_v0_1.csv)（正式採択ではない）
- [既存4概念の距離再分析](experiments/2026-11/1124_distance_representation_analysis/results/20261124_distance_reanalysis_v1/analysis_summary.md)（完了・探索的）
- [10概念Pre-main](experiments/2026-11/1124_pre_main_experiment/README.md)（実装済み・探索的）
- [最終出力評価・検証Colab v3（GPT-6 Luna、GitHub保存専用、未実行）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1126_output_evaluation_validation/output_evaluation_validation_luna_v3.ipynb)
- [最終出力評価・検証Colab v4（実行済み・正式採点は未確定）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1126_output_evaluation_validation/output_evaluation_validation_luna_v4.ipynb)
- **追加Probe探索・本番用Cue準備：後日実施。** 仕様・開始条件は[統合プロトコル](docs/main_experiment_protocol_v0_99.md)に記載。

## 実験へのアクセス

**[月別の実験一覧](experiments/README.md)** · [研究段階別の実験索引](docs/experiment_index.md) · [現在の進捗](docs/current_status.md)

実験の記録は月別一覧と研究段階別索引の両方から参照できます。日付別の実験ディレクトリは experiments/2026-10/、experiments/2026-11/、experiments/2026-12/ に整理しています。

## リポジトリの構成

```text
GraduationThesis/
├── README.md                  # 研究全体への入口
├── docs/
│   ├── research_overview.md   # 研究目的・問い・意義
│   ├── methods.md             # 分析手法・測定指標
│   ├── reference/             # 研究理解のための参考資料
│   ├── history/               # 初期テーマ候補・旧README
│   ├── experimental_design.md # 実験条件・分析計画
│   ├── main_experiment_scope_revision_20261203.md # 最新の規模変更方針
│   ├── main_experiment_protocol_v0_99.md # 変更前の準備プロトコル
│   ├── main_experiment_protocol_v0_98.md # 旧版（保存）
│   ├── main_experiment_protocol_v0_98_evidence.md # 採用根拠・検証記録
│   ├── main_experiment_protocol_v0_97.md # 旧版（保存）
│   ├── main_experiment_protocol_v0_95.md # 旧版（保存）
│   ├── main_experiment_protocol_v0_9.md # 旧統合設計（保存）
│   ├── main_experiment_protocol.md # 以前のプロトコル（保存）
│   ├── main_experiment_design_v0_5.md # 設計議論v0.7の記録
│   ├── current_status.md      # 進捗・課題・次の作業
│   └── experiment_index.md    # 過去の実験・資料への索引
├── experiments/
│   ├── README.md
│   ├── 2026-10/               # 10月の実験
│   ├── 2026-11/               # 11月の実験
│   └── 2026-12/               # 12月の縮小・高速化検証
├── main_experiment/          # 本実験（共通基盤・01〜04実装）
│   ├── README.md
│   ├── config/                # 実験・モデル・プロンプト・統計・工程設定
│   ├── common/
│   │   ├── rate_limit.py      # 毎時500回制限
│   │   ├── github_storage.py  # Git・Release保存
│   │   ├── checkpoint.py      # 中断再開・manifest
│   │   ├── api_client.py      # 旧通常API入口
│   │   ├── batch_api_client.py # 通常／Batch統合管理・費用・復元
│   │   ├── batch_scheduler.py # 複数Batchの並列投入・待機管理
│   │   ├── standard_limit.py # 通常APIのRPM/RPD/TPM制御
│   │   ├── phase1_runtime.py # Phase 1実行・保存・復元
│   │   ├── phase1_concepts.py # 候補・固定順位
│   │   ├── phase1_probe_texts.py # 説明文・品質監査
│   │   ├── model_loader.py    # モデルの固定revision
│   │   ├── validation.py      # データ・日本語解説検査
│   │   ├── logging_utils.py   # 構造化ログ
│   │   └── dashboard.py       # 保存済み進捗集計
│   ├── notebooks/             # 4フェーズ（01〜04実装）
│   │   ├── phase_01_preparation/
│   │   │   ├── 01_concept_candidates.ipynb
│   │   │   ├── 02_probe_text_generation.ipynb
│   │   │   └── README.md
│   │   ├── phase_02_training/
│   │   ├── phase_03_inference/
│   │   └── phase_04_analysis/
│   ├── runs/                  # 実行データ・run別進捗・自動更新グラフ
│   ├── tests/                 # 単体試験
│   └── requirements.txt
├── website/
│   ├── build.py               # GitHub Pages生成
│   └── app.js                 # README・資料の統合ビューア
├── Interim_Posters/           # 中間ポスター
└── lab_meeting_slides/        # 研究室ミーティング資料
```

## 記録の扱い

- **本実験の最新方針は [12/3変更方針](docs/main_experiment_scope_revision_20261203.md) を優先し、変更していない条件は [統合プロトコル v0.99](docs/main_experiment_protocol_v0_99.md) を参照してください。**
- 各実験フォルダには、その時点の計画・コード・結果を保存します。
- 過去の実験記録は、後から都合よく書き換えず、実行時点の記録として保持します。
- **ノートブックは上書きしない。** 修正・APIモデル変更・実験条件変更・実装改善は、実行前であっても新しいバージョン名の `.ipynb` を別ファイルとして作成し、旧版をそのまま保持する。新しい実験版には独立した `run_id` と結果保存先を割り当て、旧結果も上書きしない。
- **研究データ・実験結果の保存はGitHubで完結させる。** Google Driveは使用しない。Colabのローカル領域は一時作業用とし、`GITHUB_RESULTS_TOKEN` で実験別・run別のGitHub保存先にチェックポイントと結果を保存・復元する。大容量データはGitHub Releasesを使用し、APIは毎時500回以下（通常枠450回を目安）とする。既存成果物は上書きせず、保存失敗時は停止する。
- [過去の研究テーマ・旧README](docs/history/README.md) — 初期のテーマ候補と当時の研究状況（歴史的記録）。


## 過去のProbe再解析結果（2026-11-11・Phi）

**[結果の要約・統計上の注意・全CSVリンク](experiments/2026-11/1110_probe_reanalysis/FINDINGS_20261111.md)** · [GitHub保存結果](experiments/2026-11/1110_probe_reanalysis/results/20261111_173427/) · [Colabで再現](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1110_probe_reanalysis/probe_reanalysis_and_independent_generalization.ipynb)

- 既存評価AUCの平均 **0.9996** → 未使用説明文の平均 **0.8436**。概念ペアによって汎化性能が異なる。
- 252通りの学習ラベル置換×100構成＝**25,200再学習**。ランダムなラベルでAUC 1.0が **1,742回（6.91%）**。
- **高いAUC＝概念の思考量ではない。** 新しい説明文の品質と汎化性能を検証してからProbeの採用を判断する。

[実験一覧](docs/experiment_index.md)・[現在の進捗](docs/current_status.md)・[分析手法](docs/methods.md)からも上記の結果にアクセスできる。

## 追加検証（2026-11-10）

- [Probe再解析・独立評価実験](experiments/2026-11/1110_probe_reanalysis/README.md)：既存Hidden Stateを使った全252通りの学習ラベル置換検定と、新しい説明ファミリーによる汎化検証。
- [Google Colabで実行](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1110_probe_reanalysis/probe_reanalysis_and_independent_generalization.ipynb)



## v0.100 ローカル生成（Background 2h）

研究者指示によりローカルJupyterを優先。[実行ガイド](main_experiment/V0100_START.md) ｜ [01 概念候補](main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100_local.ipynb) ｜ [02 Probe説明文](main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100_local.ipynb)。別run統合試験・実API未検証。旧Colab/Batch入口も保持。
