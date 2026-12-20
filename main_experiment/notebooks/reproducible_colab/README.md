# 01〜12 Colab再現ノートブック

2026-12-18 作成。研究プロトコル v1.1。**旧ノートブック・固定run・既存成果物は一切削除・変更しない。**

## 入口（12本：01〜10、12解析、12図表）

| 工程 | Colab | 実装ベース | 注意 |
|---|---|---|---|
| 01 概念候補 | [01](01_concept_candidates.ipynb) | 固定 `run_v0100_phase1` の通常同期Responses API・GitHub-checkpoint | 新規 `v0100-colab-*` runにのみ書込み。実API未実走 |
| 02 Probe説明文 | [02](02_probe_text_generation.ipynb) | 同上、02の同期生成・AI監査 | 01と同じrun ID。人手監査は別途必要 |
| 03 Hidden State | [03](03_probe_hidden_states.ipynb) | 固定03 GPU抽出エンジン | **03専用**：GPU特徴量取得・GitHub保存のみ |
| 04 Probe学習 | [04](04_probe_training.ipynb) | 固定04 Probe学習エンジン | **04専用**：保存済み03のGPU run/commitを参照して学習 |
| 05 概念ペア選定＋正式独立確認 | [05](05_concept_selection.ipynb) | 05前半に加え、**X/Y各32独立文・AI監査・Colab画面の人手監査・固定Probe 24層・9,999回置換・BH補正** | 省略モードなし。入力・監査・GPU・予算不足時は完了せず停止 |
| 06 Cue生成＋エクスポート | [06](06_cue_generation_export.ipynb) | 06 standalone固定コード＋ZIP→CSV/JSONL | 別モードで生成/書き出し。旧06.5は保持 |
| 07 Cue再選定 | [07](07_cue_selection.ipynb) | v1.1の連続dX・タイプ別MILP・Spearman joint | 再現実験のための入口。既存912文は[例外承認で正式終了](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md) |
| 08 本実験Hidden State | [08](08_main_hidden_states.ipynb) | 07例外凍結済み入力1,900件、24層、GitHub Releases全8チャンク | 本実験 `v011-08-main-20261218` 完了、SHA-256メタデータ照合済み |
| 09 Probe / Logit Lens | [09](09_probe_logit_lens.ipynb) | 08凍結NPZ、全24層Lens、複数トークンteacher forcing、探索04 Probe参考値 | **正式Probe確認/BH未了**。正式Z-scoreは生成せず、1,900入力・8チャンク保存済み |
| 10 回答生成 | [10](10_response_generation.ipynb) | 08固定1,900入力×5 seed＝9,500回答、機械言及・形式判定、チャンク再開 | Colab GPU実走・保存・独立検証PASS。意味同定・Cue妥当性AI評価は別途必要 |\n| **12 探索的統計解析** | **[12](12_statistical_analysis.ipynb)** | 09/10凍結成果、条件比較、距離・dY調整、38ペア・全24層の図表 | **Colabで実データ実行済み**。正式Probe・11人手監査・結果ZIPのGitHub永続保存は未完了 |

| **12 ラボミ・卒論図表** | **[図表専用Notebook](12_labmeeting_figures.ipynb)** | 12と同じ09・10 manifest/SHA検証を行い、P7〜P12用の図・Appendix・CSV/ZIPを作成 | **新規実装・Colab全セル実走は未確認**。12統計解析Notebookは変更しない |\n\nColab直通リンクは `https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/reproducible_colab/<notebook_filename>`。

## 設定UI（01〜10はColab標準フォーム）

01〜10の設定は `ipywidgets` を使用せず、Colabのコードセル上部に `#@title` と `#@param` を記述する形式です。チェックボックス、選択式、数値・文字入力をColab標準UIで変更できます。08〜10も同じColab標準フォームです。

## 05の実行順序と通常終了条件（2026-12-18更新）

05は工程上、最初に04探索結果を06へ引き渡すため**07より前にも実行**します。この時点ではまだ07凍結成果がないため、05後半の必須チェックで停止することが正常です。**06→07完了後に同じ05 Notebookを再実行**すると、保存済み前半を再利用し、後半（独立確認文生成、AI品質監査、署名済み人手確認、24層固定Probe評価、9,999回置換検定、BH補正、正式選定）まで進みます。後半のスキップモードはありません。

05後半は各ペアX/Y各32文の新規確認文章と14文の人手確認サンプルを扱います。実験と有料送信にはColab Secrets、最新API単価、`MAX_CONFIRM_CALLS`、GPUが必要です。人手確認は**Notebook内のチェックボックス画面**で実施します。1ペア14文ずつ表示し、各文の合格／不合格・監査者・理由を入力できます。「GitHubへ途中保存」で再開可能な監査状態を保存し、「全件判定を確定・CSV保存」の後、次セルでGPU評価を再開します。不合格・未判定を合格に変換せず安全停止します。途中で停止した状態を「05完了」とは表示しません。API応答が不明な場合、重複課金を避けるため自動再POSTは行いません。**この経路および人手監査UIのColab上での全件実走試験は未実施です。**

01/02で新しいrunを作る場合は、03・04・05の`SOURCE_RUN_02`をそのrun IDに揃えてください。03の出力GPU run/commitを04へ、04のCPU run/commitを05へ渡します。旧固定コードの入力互換性は正式本番前に小規模検証してください。

## 基本操作

1. ColabでNotebookを開き、最初の**Colab標準フォーム（`#@title` / `#@param`）設定セル**を実行する。
2. 入力run、モード、件数、予算、Github保存の有無などを標準フォームで操作する。
3. **設定フォームセル→設定確定・検証セル→後続セル**の順番に実行する。フォームの値を変更した後は設定フォームセルを再実行して反映する。
4. 有料APIや書込みを実行する際は「この工程を実行」をONにし、他writer停止・API実単価・GitHub枠を確認する。初期値はOFF。
5. 保存成功後、GitHubのmanifest/run ID・成果物SHAを確認し次のNotebookへ進む。保存先の既存ファイルを上書きしない。

**01/02** は `v0100-colab-repro-001` など新規の同一run IDを指定する。通常の同期Responses APIとGitHubチェックポイントを使い、CLIの1 tick実行ごとに状態を同期する。Background APIでない運用は実装入口を用意したが、**全件の課金・復元テストは未実施**。

**03/04** は旧統合エンジンの固定ソースを再利用する。**03と04は別々のNotebook**です。03はGPU特徴量のみ保存し、04は03の保存済みGPU run/commitから学習します。03から04を自動実行する設定はありません。

**06** の旧生成は想定距離帯で多様な文を生成する履歴を継承するが、**07 v1.1では採択時の距離帯制約は使わない**。旧06.5追加1,140件は既存runから07が読み込む。新規追加生成の完全自動化はこの初版では未実装。

**07** の既存研究者例外採択済みデータは[別runに凍結](../../runs/v0100-cue07-override-freeze-20261218/manifest.json)されています。再選定入口としての**07** で既存の6,460候補を再現する既定値は06 `v0100-cue06-local-dbfaf57b4d62cb129aa29bd8` と06.5 `v0100-cue065-round01-001`。新しい06 exportを使うときは06 runを変更し、追加runを空欄にできる。品質監査未完了の選定を正式採択と表示しない。

## 既存実験の最新状況（2026-12-18）

[06初期候補5,320件](../../runs/v0100-cue06-local-dbfaf57b4d62cb129aa29bd8/exports/manifest.json)＋[06.5追加1,140件](../../runs/v0100-cue065-round01-001/augmentation/report.json)が既存runに保存済みです。[07の元の暫定選定912文](../../runs/v0100-cue07-continuous-provisional-001/manifest.json)は38ペアで数値相関目標を通過。さらに[2026-12-18研究者例外承認による正式終了run](../../runs/v0100-cue07-override-freeze-20261218/manifest.json)に912文を凍結しました。**AI品質・意味重複・人手監査は未実施で免除。旧選定の`max_gap`目的もv1.1との差分として明示。** 元の07と、新規Colab再現入口は別です。

## 検証・既知の制約

- 7本のファイルをGitHub上に作成し、Notebook JSON形式・セル構造・**全コードセル直前の日本語Markdown**・Colabフォームの存在・初期OFFを静的確認した。
- GPU計算、実OpenAI APIへの有料送信、01→07の全経路実走、切断・再開・Github書込テストは**未実施**。現段階を「完全再現を実証済み」と称さない。
- 01/02の新runと、固定03/04・05が参照する旧source runの**接続互換性は未検証**。実走試験では必ず入力ID・checkpointスキーマ・固定commitを照合し、適合しない場合は停止する。旧正式runを新storage方式で開かない。
- 02の人手監査CSV、03/04で必要なGitHub Releasesの大容量成果物、06のColab切断直前の未同期ZIP等は運用上の注意が必要。人手監査を省略して正式承認しない。
- 06→07で新たに生成する候補群は **06エクスポートmanifest** を経由して渡す。07の品質・意味重複・人手監査は現行例外採択runでは未実施のまま免除されており、再実施したと偽装しない。
- LLMの文章再生成は非決定性とAPIモデルの利用可能性のため、旧データとの完全一致を保証しない。保存済み成果物のハッシュに基づく解析再現と新規生成は区別する。
- GitHubの運用上限500 REST/時・予備50を守る。複数Colabを同時にwriteさせない。実API料金の確認前に有料スイッチをONにしない。

研究設計：[プロトコル v1.1](../../../docs/main_experiment_protocol_v1_0.md)

旧実験の固定成果物：[02〜05完了実績](../../COMPLETED_RUNS_02_05.md)。

## 08→09 の現在の実行状況（2026-12-18）

08本実験は `v011-08-main-20261218` に **1,900入力、全24層、GitHub Releasesの8チャンク** が保存済み。metadataの入力ID・件数・GitHub側SHA-256一致を確認した。09のColabはこの固定runの `manifest.json`、`inputs.json`、NPZを読み込み、トークン当たり平均対数尤度と複数トークンteacher forcingを計算する。

04の探索用Probeは38ペア分ある一方、05の正式独立確認・BH・固定μ/σは未完了。09は探索Probeのraw decision scoreを**診断専用**で扱い、正式Probe主指標やZ-scoreを捏造しない。09の本実験は1,900入力・8チャンクをGitHub Contentsに保存済み。API運用上限は本ランタイムのrolling 60分100回（他セッションは合算不可）。

既存01〜08成果物は変更せず、09は新runに保存する。

## 10 新規実装（2026-12-18）

[10 回答生成ノートブック](10_response_generation.ipynb) は08の完全な入力集合と09 manifestを照合し、07研究者例外・05最終確認未完了を継承する。固定Qwen・08同一チャットテンプレート、5 seed、温度0.7、top_p0.9、最大128新規トークン。テストは4入力×5回答、本実験は1,900入力×5＝9,500回答。チャンク内の部分処理はローカルジャーナルへ入力単位で保存し、GitHubには不変チェックポイントとして同期。409はリトライ、既存成果物はSHA照合し、上書きしない。

本ノートブックの評価範囲は、原回答生成・固定英語名称と単純複数形に基づく機械的Explicit Mention・形式近似に限定する。別名辞書の網羅、Semantic IdentificationとCue RelevanceのAI評価・人手100件検証は未実装かつ未実施。生成完了を副次評価全体の完了とはみなさない。Colab GPU実走・保存・別Colab独立検証は完了。

## 09・10の実績（2026-12-18）

09は1,900入力のLogit Lens・探索Probe raw値を8チャンクに保存済み（manifest: `complete_lens_probe_exploratory_only`）。05独立確認・BH・正式Probeは未完了。10は1,900入力×5反復＝9,500回答を8チャンクに保存し、研究者が別Colabで全件展開・独立検証を実施しPASS（欠損・重複・想定外ID各0、SHA-256全8一致、各seed 1,900件、各条件4,750件、08入力属性・トークン数一致、GET 19回・書込み0）。生成契約の乱数方式は訂正記録に明記し既存成果物は維持。11の意味同定・Cue妥当性・人手評価は未実施。12は探索的解析を実行済み（正式確認前）。07監査免除・05後半未完了を引き継ぐ。09の圧縮データの独立全件検証は本更新では未実施。

[09 manifest](../../runs/v011-09-main-20261218/phase09/manifest.json)・[10 manifest](../../runs/v011-10-main-20261218/phase10/manifest.json)・[10独立検証](../../runs/v011-10-main-20261218/phase10/independent_verification.json)・[生成契約訂正](../../runs/v011-10-main-20261218/phase10/generation_contract_erratum.md)

## 12｜11評価延期での先行統計分析（2026-12-19）

[12 統計分析 Colab Notebook](12_statistical_analysis.ipynb) は、09の保存済み1,900入力・24層のLens／探索Probeと、10の保存済み9,500回答をSHA-256照合して読み込むCPU専用の読み取りNotebook。11の意味的同定・Cue妥当性評価やOpenAI APIは不要。条件別明示言及率、関連Cueの連続dX/dY調整、入力単位の探索的クラスタ頑健モデル、概念ペアの対応差ブートストラップ、層別Lens/探索Probe、図表および結果ZIPをローカル生成する。GitHubへの自動書込みなし。

**制限**：05独立確認/BH・07 Cue監査・09正式標準化Probe・11人手一致度検証は未実施。機械的明示言及は意味的同定ではなく、別名辞書も未検証。分析のp値は正式な事前登録仮説検定の代替ではない。2026-12-19にColab実データ全件の読込・探索的解析を実走済み。11の結果は後日answer_idで追加する。

### 12 追加図（11/25 Lab Meeting 指標への対応）

12 Notebookに以下を追加：dX–dY散布図、dX×L24 Lens／探索Probeの条件別散布・回帰線、概念ペア別 Spearman ρ(dX,S)、Y距離調整前後の偏順位相関 ρ(dX,S|dY) と負相関ペア数比較、Avoid／Neutralの概念別相関散布図、Lens／探索Probe全24層の概念別距離相関推移・ヒートマップ、代表3概念の層別曲線。PNGおよびCSVをColabローカルに作成し、成果物ZIPに収録する。

11/25スライドの旧10概念の数値は転記せず、今回の保存済み38概念ペアから再計算。主解析は関連Cueのみ、Cueなしを除外し、距離帯区切りは表示用に限定。偏順位相関はdYの階数を線形調整した探索的指標で因果解釈不可。Probe正式Z-scoreと独立確認は未完了。Notebookの実データColab実走は完了し、図25点・表19点をローカル生成。ZIP・図表のGitHub永続保存は未確認。

### 12 実行済み結果の参照

主要数値・考察・制限は[ルートREADMEの12主要結果メモ](../../../README.md#12の主要結果メモ2026-12-19探索的)に集約。Notebookには実行出力を保存済み。追加ColabセルのProbe条件別スコア差と距離傾き差は、画像共有による暫定値（−0.365 / −1.159）で、本Notebookに正式統合・保存したわけではない。

## ラボミ図表専用Notebook（2026-12-20）

[12_labmeeting_figures.ipynb](12_labmeeting_figures.ipynb) を新設。12前半の読み込み・独立検証・入力単位集計を再利用し、P7 Cue dX/dY、P8 X明示言及率、P9 距離×内部スコア、P10 Probe/Lens条件差（dY未調整・調整後を区別）、P11 全24層、P12 dY調整数値表、Appendix散布図・ヒートマップをローカル出力する。12の元Notebook・凍結実験成果物は変更しない。**作成・静的構成のみ確認済み。Colab全セルの実データ実走結果・図の視認性は未検証**なので、ラボミ資料への採用前に実行・点検する。
