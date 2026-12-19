# 正式本実験｜工程管理

更新：**2026-12-19**。08〜10保存実績・10独立検証、05後半監査UI、および12の探索的統計解析の実行状況を反映。[07研究者例外承認による終了記録](../main_experiment/runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)を反映。

| 工程 | 状態 | 次の作業 |
|---|---|---|
| 01 概念候補 | 完了 | 元データ維持 |
| 02 Probe説明文 | 3,648文の固定探索入力、完了 | 元の監査・生成履歴を保全 |
| 03 Hidden State | 3,648文×24層、探索完了 | 固定特徴量参照 |
| 04 探索Probe | 38ペア×24層、探索完了 | 独立確認は別途必要 |
| 05前半 | Cue対象38ペアの引継ぎ済み | 05後半の正式概念採択待ち |
| 06・06.5 | 5,320＋1,140＝6,460Cue候補保存済み | 生成・元記録保全 |
| **07 Cue選定** | **研究者例外承認で正式終了。38ペア×24文＝912文を採択・凍結。相関目標38/38** | **品質監査未実施の免除・v1.1との差異を研究報告に明記** |
| 05後半・独立確認 | **Colabに独立文生成・AI監査・人手判定チェックボックス・24層評価・BH補正を実装済み、実験は未完了** | 人手監査とGPU/APIの実走検証後に正式採択 |
| 08 本実験 Hidden State | **1,900入力・24層、GitHub Releases 8チャンクに保存完了（先行実験）** | 後続解析へ固定データを渡す。07監査免除の出典を継承 |
| 09 Probe / Logit Lens | **1,900入力・8チャンク保存済み、探索Probeのみ** | 正式Probe/BHは05後半待ち |
| 10 | 9,500回答保存・独立検証PASS | 固定回答を11へ引継ぎ |
| 11 | 未実施 | 回答評価・人手検証 |
| **12a〜i** | **12の統合Notebookで探索的分析を実行済み（1,900入力／9,500回答／38ペア／24層、図25点・表19点をColabローカル出力）**。正式な12a〜i個別工程の全要件・保存契約は未充足 | 05正式Probe確認、07監査例外、11未実施を明記。図表・CSV・ZIPのGitHub永続保存と正式解析の精査は未完了 |

## 07の終了判定

- **正式終了：はい（研究者例外承認）**、`operational_status=complete_by_researcher_override`。
- **正式に採択したCue：912文（例外承認による）**。[凍結CSV](../main_experiment/runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)。
- **品質監査を実施したか：いいえ**。AI品質・意味重複・人手監査はすべて`waived_not_performed`。
- **プロトコルv1.1に完全適合したか：いいえ**。旧選定には`max_gap`目的を含む。
- **05の概念正式採択と独立確認が完了したか：いいえ**。07の一括採択と区別する。

ラボミーティング（2026-12-23水曜）向けの[要約](../main_experiment/runs/v0100-cue07-override-freeze-20261218/LAB_MEETING_20261223.md)。既存runや履歴は削除・上書きしていません。

## 09・10の実績（2026-12-18）

09は1,900入力のLogit Lens・探索Probe raw値を8チャンクに保存済み（manifest: `complete_lens_probe_exploratory_only`）。05独立確認・BH・正式Probeは未完了。10は1,900入力×5反復＝9,500回答を8チャンクに保存し、研究者が別Colabで全件展開・独立検証を実施しPASS（欠損・重複・想定外ID各0、SHA-256全8一致、各seed 1,900件、各条件4,750件、08入力属性・トークン数一致、GET 19回・書込み0）。生成契約の乱数方式は訂正記録に明記し既存成果物は維持。11の意味同定・Cue妥当性・人手評価は未実施。12は探索的統計解析を実行済み（正式確認前）。07監査免除・05後半未完了を引き継ぐ。09の圧縮データの独立全件検証は本更新では未実施。

[09 manifest](../main_experiment/runs/v011-09-main-20261218/phase09/manifest.json)・[10 manifest](../main_experiment/runs/v011-10-main-20261218/phase10/manifest.json)・[10独立検証](../main_experiment/runs/v011-10-main-20261218/phase10/independent_verification.json)・[生成契約訂正](../main_experiment/runs/v011-10-main-20261218/phase10/generation_contract_erratum.md)

## 12 探索的統計分析の進捗（2026-12-19）

- **実行済み：** [12 Notebook](../main_experiment/notebooks/reproducible_colab/12_statistical_analysis.ipynb) をColabで実行し、09の1,900入力・24層と10の9,500回答を検証PASSで読込み。38ペア、関連Cue20文/ペア/条件、全24層の探索的図表を作成。Notebookに実行出力が保存されている。
- **主要結果：** X明示言及率 Neutral 49.45% → Avoid 23.01%。L24 Lensの同一Cue対応差 Avoid−Neutral −1.143。Avoidの距離相関はProbe 38/38ペア、Lens 35/38ペアで負。dY調整後も距離相関が残る。数値・制約は[ルートREADMEの12結果メモ](../README.md#12の主要結果メモ2026-12-19探索的)を参照。
- **追加のColab別セルでの検討（Notebook本体未収録）：** L24探索ProbeでAvoid−Neutralのペア平均スコア差 −0.365、dXに対するペア別OLS傾き差 −1.159。ユーザー共有図に基づく暫定記録であり、検定結果・CI・CSVはGitHubに未収録。dY未調整。
- **生成物：** Notebook実行ログ上は図25点・表19点・結果ZIPをColabローカルに作成済み。**ZIP/CSV/PNGのGitHub保存は未確認**で、GitHub上に正式な12結果runが完成したとは扱わない。
- **残課題：** 05後半（独立確認/BH）、正式Probe標準化、11（意味的同定・人手評価）、12a〜iの正式統計契約・事前規定との照合。07は監査免除の研究者例外採択のまま。探索的結果を確証・因果・正式採択として報告しない。
