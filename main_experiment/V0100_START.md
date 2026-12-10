# v0.100 初期生成（MASTER暫定入口）

旧runは再開しない。旧ジョブの取消は未確認、操作しない。実験記録は保持。
新版専用 config_v0100。Colabは v0100-colab-001、旧ローカル入口は v0100-preparation-001 を使用する。
5カテゴリー各20 Xを生成・監査、初期10 XのみY候補20件の生成・順位付け。予備Xは固定保存するが、予備のY生成は05実装後。
02は各ペア学習32+探索16文/ラベル（計96文）、旧品質監査を維持。独立確認は未開放。
旧Batch fallback（24h、最大10、16万入力枠から外部予約を差し引く）。2h Backgroundは以下の新版ローカルNotebook専用経路として実装済み・実API未検証。外部予約4万は推定ではなく暫定の安全余白であり、実枠の保証ではない。プロバイダが拒否した場合は停止・確認。旧ジョブの取消・課金状況は不明。
価格は12/3の旧記録。実料金を確認してから --confirm-prices を指定。予算はrun全体、20 USD以下。
独立無料テストはユーザー指示で省略。動作・実API・正式採択は未検証。固定SHA、GitHub直接チェックポイント（Colab）またはSQLite（既存ローカル）、単一writer、raw response、保守的入力予約、非forceコミットを利用。
新規送信は20hでレビュー待ち、24hで停止。既送信回収は継続する設計だが未検証。正式本実験は不可。

## 旧Batchローカル起動（代替手段・旧run）
旧Notebook/CLIは使わない。PRがレビュー・マージされた後、固定SHAの別checkoutで実行する。既存 ~/.graduation_thesis/.env を使用。キーを共有しない。
```sh
python -m main_experiment.run_v0100_phase1 --step 01 --paid --budget 20 --confirm-prices
# 01完了後、同じcheckout・run ID・予算
python -m main_experiment.run_v0100_phase1 --step 02 --paid --budget 20 --confirm-prices --pair-window 40
```
--paid なしは送信しない。02の人手監査と03/04/05判定を飛ばさない。
進捗は main_experiment/runs/v0100-preparation-001/progress.md。旧README集計を上書きしない。

後工程の新コードを同一runに接続するための固定SHA移行手続きは未実装。01/02の再開には同一checkoutを使用し、他工程のコードを無断で切り替えない。

## v0.100｜生成開始用ノートブック

| 工程 | Notebook | Colab |
|---|---|---|
| 01 概念候補生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) |
| 02 Probe説明文生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) |

**通常のColabクラウドで実行可能な構成へ変更。** GitHub直接チェックポイント保存、Drive・ローカルランタイム不要。Colab Secretsを使用。旧Notebook・ローカルrunは保持。固定コード `7c9d8f5bd9ba844bb7797ce6eb5d21e664124d13`、新run `v0100-colab-001`、同一予算。01/02暫定実装、実API未検証。 [実行ガイド](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/V0100_START.md)

### 通常のColab（従来Batch・代替手段）
- 上記リンクから01を開く。Secretsに OPENAI_API_KEY / GITHUB_RESULTS_TOKEN を登録・アクセス許可（Contents read/write）。
- 研究者指示により01/02の DRY_RUN=False、ALLOW_PAID=True、CONFIRM_PRICES=True、OTHER_WRITERS_STOPPED=True は設定済み。実行前に料金・他writer停止を確認（未確認なら実行しない）。GITHUB_IDLE_60M=Trueも研究者指示により設定済み。過去60分未使用・他writer停止の条件を満たさない場合はFalseに戻す。確認不可なら安全待機。既存の予算・レート制限を維持。
- 01完了後、02を同じrun ID・コードSHA・予算で実行。初回保存後の[進捗](runs/v0100-colab-001/progress.md)と[manifest](runs/v0100-colab-001/manifest.json)を確認。
- Colab切断後は同じ設定で再実行。GitHubに確定済みの結果を復元し、既送信Batchを照会する。不明状態は安全停止し、自動再送しない。監査CSVはGitHub保存済みテンプレートをダウンロード、編集、再アップロード。編集済みCSVは処理確定まで手元に保持。
- GitHub REST制限は450通常＋50保存予備／60分。ローカルSQLite方式より通信が増える可能性。単一writerを手動確認し、非forceコミット競合時は停止。旧runは再開・移行しない。
- 実行・中断復元・課金は未検証。旧Batch fallback、24h目標未実証。Colab版はBackground未対応。

## 推奨：ローカルJupyter Notebook・2h Background（新版）

| 工程 | ローカルNotebook |
|---|---|
| 01 概念候補 | [01 local](notebooks/phase_01_preparation/01_concept_candidates_v0100_local.ipynb) |
| 02 Probe説明文 | [02 local](notebooks/phase_01_preparation/02_probe_text_generation_v0100_local.ipynb) |

- リポジトリを `git pull` してVS Code/JupyterLabで開く。Pythonカーネルはローカル。APIキーは既存の `~/.graduation_thesis/.env`（または環境変数）。CPU可。固定コード `bfc1845ae58d6ffefdf29411f8c99af4ab89764c` はNotebookが別checkoutに取得する。
- 初期設定は統合試験（2 X・1 USD以下・run `v0100-bg-integration-001`）。01→02、人手監査、送信済みIDの復元、実枠・料金を確認する。独立無料試験は省略。レビュー後に両方の `INTEGRATION_TEST=False` と `BACKGROUND_INTEGRATION_REVIEWED=True` に変更し、別run `v0100-bg-local-001`・20 USD以内で本準備を開始する。未確認なら本準備を始めない。
- `background=true`、`background_options.completion_window=2h`、`service_tier=default`、非streaming、GPT-6 Luna medium。公式価格30%引きの見積もり $0.07/$0.35 per million tokens、予約はStandard $0.10/$0.50。実請求は管理画面で確認。公式計数を試みるが未検証なのでUTF-8バイト+256との最大値で予約。APIの拒否時は自動fallback/再送しない。
- 共有200,000・ローカル180,000から外部枠40,000（暫定）を差し引き、既送信・送信不明を予約。実アカウントの枠が低ければ設定を下げる。30秒以上の巡回、各巡回最大10投入・100照会、SQLiteのintent・response ID・原応答・使用量保存、約5分ごとGitHub非force同期。ローカルのDBとGit保存領域を削除しない。他writerとの同時実行禁止。
- Notebook表示は01の順位計算済みX/目標50（統合試験2）、02の現在対象ペア×96に対する承認文数。対象追加に伴い分母が変動する。残時間は参考、正式採択ではない。GitHub同期後はrunのprogress.mdも参照。
- response ID不明は管理画面で対応IDを照合し、RECOVER_JOB_ID / RECOVER_RESPONSE_ID を設定して同一runで再開。metadata照合に成功した場合のみ復旧。自動再送禁止。実API、枠、料金、復元、24h達成は未検証。


## 2026-12-10 JST — MASTER: SQLite claim順序修正（PR #10）
- 修正済み固定実行SHA: `39c18be410369d2aa29a5599a079e1d06f811d6f`（01/02共通）。旧固定SHA `dc1ee2cdc97aa312654ead404b2fb60509b43370` は履歴として保持。
- PR #10のPhase 1 CI [48502405542](https://github.com/ryouy/GraduationThesis/actions/runs/48502405542) 成功。新規run、所有権のみの再開、manifest保存後の復元・追加保存を実SQLite/テスト用Git・モックAPIで確認。実API・実請求・研究者PCの状態は未確認。
- v0100-bg-integration-001 は修正マージ時のGitHub上ではwriter.jsonのみ。ローカルSQLiteにmanifest/API intentが存在しないこと、同一owner・同一保存先、旧writer停止・実API状態を研究者/01担当が確認した場合のみ、新SHAで同じrunの初期化を許容。manifestが存在する場合は旧SHAを変更せず停止してMASTERへ報告。DB/guard削除・強制再送禁止。
- Notebookの有料実行ゲートを安全側に戻す（DRY_RUN=True、ALLOW_PAID/CONFIRM_PRICES/OTHER_WRITERS_STOPPED=False）。研究者の明示許可と事実確認後のみ設定を変更。統合試験1 USD、本準備20 USD、品質・条件不変。01/02担当成果の正式承認とは別。


## 2026-12-10 JST — M013: Y監査復旧・承認制SHA移行
- PR #12（01監査処理、CI 48512063504成功）とPR #13（共通移行機構、CI 48512705070成功）をマージ。新共通固定実行SHA: `acd719e9e380a566301e59ce70166c1a8d6a0ac6`。
- 対象は既存統合試験 `v0100-bg-integration-001` のみ。旧SHAは `39c18be410369d2aa29a5599a079e1d06f811d6f`。研究条件、原応答、ジョブID、response ID、予算台帳を保持。移行前manifestとハッシュを追記保存する。
- 最新01 local Notebookのみ統合試験時に `--m013-approval M013` を指定。02は同じSHAで移行フラグなし。01完了・MASTERレビュー後に02へ。旧runや正式runの汎用SHA移行は禁止。
- 有料ゲートは安全既定。研究者の明示許可、同一owner/保存先、他writer停止、現行料金・枠・API状態確認後にのみ、1 USD共有上限で01を再開。既存の6件を再送しない。未知状態・ハッシュ不一致・予算不一致は停止。DB/guard/原応答を削除しない。
- CIは実SQLite/テストGit・模擬APIによる検証。研究者PCと実プロバイダでの移行・再開は未実施。正式採択・本準備の承認ではない。


## 2026-12-10 JST — M014: 01完了から02への承認制移行
- 既存統合試験 v0100-bg-integration-001 の01は実環境で完了（X 2/2、Y順位40/40、適格34、API 6/6回収、推定消費 $0.00466935、正式採択0）。M013の移行履歴あり。02未開始（GitHub同期済みmanifest時点）。
- PR #15の02専用監査厳密化・原応答保全と回帰テスト9件を採用（CI 48522917614成功）。PR #16のM014移行機構を採用（CI 48523827372成功）。01/02の新共通固定実行SHA: `71416993cffa6882e25bb405d4b88624cc259082`。
- 既存統合試験の01は再実行禁止。02 local Notebookのみ `--m014-approval M014` を対象runに指定。旧SHA acd719e9e380a566301e59ce70166c1a8d6a0ac6 から01完了・02未開始・6件回収済み・同一owner・不変の設定/予算/全成果物を検証した上で移行。移行前manifestとハッシュを保存。M014済みなら同一SHAで再開。任意のrun/工程のSHA変更は不可。
- Notebookの有料ゲートは閉じた状態。研究者の明示許可、実料金/枠、他writer停止、既存ローカル保存状態の確認後に02を実行。1 USDは01の消費分を含む共有上限であり追加予算ではない。DB・原応答・ジョブを削除/再送しない。02の品質監査・人手監査・再生成上限を維持。
- M014の実環境移行、02実API検証、本準備・正式採択は未実施。CIは実SQLite/テストGit・模擬APIによる回帰検証。


## 2026-12-10 JST — M015: 02意味重複監査の限定JSON復旧
- 対象: v0100-bg-integration-001、request pt-explore-c01-02-10-r0-dup-0015。原応答SHA-256 eb5ca2bd4863fec7d064efb7a5c518f40fbf1000c8741c753498d1067c887bbb。末尾の </|fim_suffix|> 1回のみ。12/12 ID一致、distinct 9・duplicate 3、859/4000出力token、completed。PR #18採用、CI 48569972457成功。
- PR #19のM015専用移行機構採用、CI 48572783354成功。01/02共通固定SHA: `bfc1845ae58d6ffefdf29411f8c99af4ab89764c`。02 local Notebookのみ既存統合試験時に --m015-approval M015 を指定。M014以前のコードで再開しない。01再実行禁止。
- 承認基準snapshot cb727eacc173c35047a108988e70a0a7c472a33a: 123ジョブ（113回収、10未回収）、792チャンク、推定消費$0.04870929・予約$0.02384950。既存の全ジョブID/response ID/入力hash、全成果物hash、設定・予算台帳を検証。未回収ジョブは同じIDで正常に進んだ状態のみ許容。未知状態・新規ジョブ・失敗・成果物不一致は停止、MASTER確認。
- 既存Macの同一owner/SQLite/Gitを保持。他writer停止、料金/外部待機枠、実API状態、研究者の有料実行明示許可を確認後に02のみ再開。旧run・原応答・DB・guard削除禁止、既存request再送禁止。予算は01/02合計1 USD。正常な残りの未送信処理は承認範囲内に限定。
- M015の実環境移行、実API回収・人手監査、02完了は未確認。CIは実SQLite/テストGitと模擬APIを使用。正式実験は未承認。
