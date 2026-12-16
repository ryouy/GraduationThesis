# 正式データ生成 — 実行手順

研究設計：[確定プロトコル v1.0](../docs/main_experiment_protocol_v1_0.md)

正式run ID：`v0100-bg-main-001`。初回目標25 X（初期50＋予備50 X）。2h Background、共有上限20 USD。ローカルSQLite＋native Git、GPU成果物はGitHub Releases。

## 1. 概念候補生成

Macの既存リポジトリを `git pull` で更新。VS Code / Jupyterで [01](notebooks/phase_01_preparation/01_concept_candidates_v0100_production.ipynb) を開き、Run All。環境変数または `~/.graduation_thesis/.env` に OPENAI_API_KEY と GITHUB_RESULTS_TOKEN を設定する。キーを共有・コミットしない。

料金、実際の共有待機枠・外部予約、他のNotebook/CLI停止を確認し、入力欄に START と入力する。初期X50件のY順位付けと予備X候補順位を保存する。

## 2. Probe説明文

01の完了後、[02](notebooks/phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) をRun All。同じrun・固定コード・共有予算を使用。人手監査CSVが表示されたら判定を記入し、同じNotebookを再実行する。探索は32学習＋16評価文/ラベル、独立確認は候補集合固定後に新規32文/ラベル。

2026-12-16: 正式02の耐障害性更新。実行中だった固定コードからの運用上の変更のみを記録して移行する。生成・監査・採択条件は変更しない。M019の停止判定は専用統合試験runに限定し、正式runの同番号の履歴を誤認しない。02 Notebookは固定実行ブランチ `master/production-resilience-m019-guard-20261216` から指定SHAを取得する。

### 保存上限修正（2026-12-16）

正式runの manifest が10,000,000 bytesに近づき、API回収時の保存に失敗する問題を修正。正式runの `manifest.json` のみ80,000,000 bytesまで許可し、その他の成果物は従来の10,000,000 bytesのまま。固定実行コード `98ca5564b31438bfbff59cce4d1b1427bdd0b056`、取得ブランチ `agent/02-manifest-capacity-20261216`。既存の個別チェックポイント・予算・応答IDを保持し、正式runの既存所有者は同じMacで `START` を入力して追記型の移行を行う。元端末の停止確認なしの引継ぎや再送・DB削除は行わない。

### Macの切り替え（学校 → 自宅、または逆）

1. 初回は、現在の保存領域を持つ学校Macで最新版の02を `START` で起動する。旧SQLite・原応答・予算を保持したまま移行し、GitHubに同期する。
2. 前端末のNotebook/CLIを完全に停止する。通常停止では終了時同期を待つ。電源断時は同時実行されないことを確認する。
3. 切替先のMacでこのrepositoryを取得・更新し、同じOpenAIプロジェクトのAPIキーとGitHub書込権限のあるトークンを環境変数または `~/.graduation_thesis/.env` に設定する。以前と同じ待機枠・共有予算20 USDを指定する。
4. 最新の02をRun Allし、`TAKEOVER`、続いて `STOPPED` を入力する。同一runのGitHubチェックポイントを復元し、writer所有権を明示的に引き継いで、既存Response IDから回収・生成を継続する。同一Macでの再開は `START`。
5. 前のMacに戻す場合も同様。旧端末のSQLiteに未同期データがある、remoteが変わった、または所有権が一致しない場合は安全停止する。SQLite・Git保存領域を削除したり上書きしたりせず、競合内容を照合する。

旧版から直接別端末へ移す場合、旧版はAPI送信前のremote同期を保証しなかったため、最新のGitHubだけでは未知の送信がないと保証できない。学校Macの全ローカル保存が同期済み（未同期・inflightゼロ、remote manifestと一致）だと実際に確認できた場合に限り `TAKEOVER_SYNCED` → `STOPPED` → `SYNCED` を使用する。未確認の場合は元端末の保存領域から初回移行する。人手監査CSVの未提出・未保存の編集は端末ローカルなので、必要に応じて別途コピーし、保存済み判定を上書きしない。

### API取得の障害

- GETの接続障害・408/409/429/5xxはResponse IDを維持し、30秒から指数バックオフ（通常上限15分）で再確認。429等のRetry-Afterも尊重する。404も結果不明として15分保留し、再生成しない。
- 別の取得可能なジョブは同じ巡回で処理する。認証・権限・データ整合性などの恒久的エラーは安全停止。
- 新規有料POSTの前に、入力・request ID・予約費用・送信intentをGitHubに同期する。応答IDを受領したら直ちに同期する。POSTを自動再試行しない。取得保留中の予約は解放しない。
- POSTは受理された可能性があるがResponse IDを保存できなかった場合は、新規送信せず管理画面で同一run/jobのResponse IDを確認する。Notebookの `RECOVER_JOB_ID` と `RECOVER_RESPONSE_ID` に設定して再開し、厳密なmetadata照合を行う。

## 3. 後続工程

[03〜07の工程案内](notebooks/phase_02_training/README.md) に従って承認済み文を使用する。正式採択・Cue・Probe・コードの凍結後に08〜10へ進む。出力評価の妥当性確認は内部主解析を止めない。

## 保存・中断

SQLiteの状態とGitHubのmanifestを保持。正式02の更新後は各有料送信の前後、各巡回の完了時および終了時に同期する（同期回数が増えるため速度より安全を優先）。既存runのデータを混ぜない。結果不明のAPI要求は再送せず、同一IDを照合して復元する。旧runは再開しない。24時間は準備目標であり強制停止時刻ではない。API費用・枠・品質条件・保存整合性は維持する。
