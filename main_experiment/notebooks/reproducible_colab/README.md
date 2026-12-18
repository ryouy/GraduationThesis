# 01〜08 Colab再現ノートブック

2026-12-18 作成。研究プロトコル v1.1。**旧ノートブック・固定run・既存成果物は一切削除・変更しない。**

## 入口（8本）

| 工程 | Colab | 実装ベース | 注意 |
|---|---|---|---|
| 01 概念候補 | [01](01_concept_candidates.ipynb) | 固定 `run_v0100_phase1` の通常同期Responses API・GitHub-checkpoint | 新規 `v0100-colab-*` runにのみ書込み。実API未実走 |
| 02 Probe説明文 | [02](02_probe_text_generation.ipynb) | 同上、02の同期生成・AI監査 | 01と同じrun ID。人手監査は別途必要 |
| 03 Hidden State | [03](03_probe_hidden_states.ipynb) | 既存の03+04統合Colab固定実装 | GPU。03のみ／03+04連続実行を選択可能 |
| 04 Probe学習 | [04](04_probe_training.ipynb) | 同じ固定実装の04のみ | 03のGPU run/commitが必要 |
| 05 概念ペア選定 | [05](05_concept_selection.ipynb) | 既存の05固定実装と回帰テスト | 04のrun/commitをウィジェットで選択 |
| 06 Cue生成＋エクスポート | [06](06_cue_generation_export.ipynb) | 06 standalone固定コード＋ZIP→CSV/JSONL | 別モードで生成/書き出し。旧06.5は保持 |
| 07 Cue再選定 | [07](07_cue_selection.ipynb) | v1.1の連続dX・タイプ別MILP・Spearman joint | 再現実験のための入口。既存912文は[例外承認で正式終了](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md) |
| 08 本実験Hidden State | [08](08_main_hidden_states.ipynb) | Qwen2.5-0.5B-Instruct固定revision、全24層の生成直前状態、GPU chunkとGitHub再開 | 07例外承認済み入力の受入れは未実装。合成テスト・実行OFFが初期値。GPU実走未検証 |

Colab直通リンクは `https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/reproducible_colab/<notebook_filename>`。

## 設定UI（01〜07はColab標準フォーム）

01〜07の設定は `ipywidgets` を使用せず、Colabのコードセル上部に `#@title` と `#@param` を記述する形式です。チェックボックス、選択式、数値・文字入力をColab標準UIで変更できます。08は別途作成されたノートブックのため、今回の変更対象外です。

## 基本操作

1. ColabでNotebookを開き、最初の**Colab標準フォーム（`#@title` / `#@param`）設定セル**を実行する。
2. 入力run、モード、件数、予算、Github保存の有無などを標準フォームで操作する。
3. **設定フォームセル→設定確定・検証セル→後続セル**の順番に実行する。フォームの値を変更した後は設定フォームセルを再実行して反映する。
4. 有料APIや書込みを実行する際は「この工程を実行」をONにし、他writer停止・API実単価・GitHub枠を確認する。初期値はOFF。
5. 保存成功後、GitHubのmanifest/run ID・成果物SHAを確認し次のNotebookへ進む。保存先の既存ファイルを上書きしない。

**01/02** は `v0100-colab-repro-001` など新規の同一run IDを指定する。通常の同期Responses APIとGitHubチェックポイントを使い、CLIの1 tick実行ごとに状態を同期する。Background APIでない運用は実装入口を用意したが、**全件の課金・復元テストは未実施**。

**03/04** は旧統合エンジンの固定ソースを再利用する。03で「03+04」を選択すれば1回のColabセッションで連続実行できる。04単独では03の保存済みGPU成果物を指定する。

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

## 08 新規実装の制約（2026-12-18）

08の通常入力は07の `formal_adopted`、`input_frozen`、AI品質・意味重複・人手監査の完了、正式ペア・CueのSHA-256で検証する。07は研究者例外承認runで正式終了したが、監査完了フラグは偽装しない。**現行08はこの例外スキーマ・入力契約を未対応**であり、ラボ向け先行実験には例外入力モードの明示実装・検証が必要。08は既存runを改変せず、新runにのみ出力する。GPU実機テスト・切断復旧・Releases書込み読戻しはColabで未検証。09は08 manifestと各NPZチャンクを引き継ぐ。モデルロードやAPI書込みを実走したとの主張はしない。
