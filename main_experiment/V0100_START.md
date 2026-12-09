# v0.100 初期生成（MASTER暫定入口）

旧runは再開しない。旧ジョブの取消は未確認、操作しない。実験記録は保持。
新版専用 config_v0100。Colabは v0100-colab-001、旧ローカル入口は v0100-preparation-001 を使用する。
5カテゴリー各20 Xを生成・監査、初期10 XのみY候補20件の生成・順位付け。予備Xは固定保存するが、予備のY生成は05実装後。
02は各ペア学習32+探索16文/ラベル（計96文）、旧品質監査を維持。独立確認は未開放。
旧Batch fallback（24h、最大10、16万入力枠から外部予約を差し引く）。2h Background未実装。外部予約4万は推定ではなく暫定の安全余白であり、実枠の保証ではない。プロバイダが拒否した場合は停止・確認。旧ジョブの取消・課金状況は不明。
価格は12/3の旧記録。実料金を確認してから --confirm-prices を指定。予算はrun全体、20 USD以下。
独立無料テストはユーザー指示で省略。動作・実API・正式採択は未検証。固定SHA、GitHub直接チェックポイント（Colab）またはSQLite（既存ローカル）、単一writer、raw response、保守的入力予約、非forceコミットを利用。
新規送信は20hでレビュー待ち、24hで停止。既送信回収は継続する設計だが未検証。正式本実験は不可。

## ローカル起動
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

### 通常のColab（推奨）
- 上記リンクから01を開く。Secretsに OPENAI_API_KEY / GITHUB_RESULTS_TOKEN を登録・アクセス許可（Contents read/write）。
- 研究者指示により01/02の DRY_RUN=False、ALLOW_PAID=True、CONFIRM_PRICES=True、OTHER_WRITERS_STOPPED=True は設定済み。実行前に料金・他writer停止を確認（未確認なら実行しない）。GITHUB_IDLE_60M=Trueも研究者指示により設定済み。過去60分未使用・他writer停止の条件を満たさない場合はFalseに戻す。確認不可なら安全待機。既存の予算・レート制限を維持。
- 01完了後、02を同じrun ID・コードSHA・予算で実行。初回保存後の[進捗](runs/v0100-colab-001/progress.md)と[manifest](runs/v0100-colab-001/manifest.json)を確認。
- Colab切断後は同じ設定で再実行。GitHubに確定済みの結果を復元し、既送信Batchを照会する。不明状態は安全停止し、自動再送しない。監査CSVはGitHub保存済みテンプレートをダウンロード、編集、再アップロード。編集済みCSVは処理確定まで手元に保持。
- GitHub REST制限は450通常＋50保存予備／60分。ローカルSQLite方式より通信が増える可能性。単一writerを手動確認し、非forceコミット競合時は停止。旧runは再開・移行しない。
- 実行・中断復元・課金は未検証。旧Batch fallback、24h目標未実証、2h Background未実装。
