# 正式データ生成 — 実行手順

研究設計：[確定プロトコル v1.0](../docs/main_experiment_protocol_v1_0.md)

正式run ID：`v0100-bg-main-001`。初回目標25 X（初期50＋予備50 X）。2h Background、共有上限20 USD。ローカルSQLite＋native Git、GPU成果物はGitHub Releases。

## 1. 概念候補生成

Macの既存リポジトリを `git pull` で更新。VS Code / Jupyterで [01](notebooks/phase_01_preparation/01_concept_candidates_v0100_production.ipynb) を開き、Run All。環境変数または `~/.graduation_thesis/.env` に OPENAI_API_KEY と GITHUB_RESULTS_TOKEN を設定する。キーを共有・コミットしない。

料金、実際の共有待機枠・外部予約、他のNotebook/CLI停止を確認し、入力欄に START と入力する。初期X50件のY順位付けと予備X候補順位を保存する。

## 2. Probe説明文

01の完了後、同じMacで [02](notebooks/phase_01_preparation/02_probe_text_generation_v0100_production.ipynb) をRun All。同じrun・固定コード・共有予算を使用。人手監査CSVが表示されたら判定を記入し、同じNotebookを再実行する。探索は32学習＋16評価文/ラベル、独立確認は候補集合固定後に新規32文/ラベル。

## 3. 後続工程

[03〜07の工程案内](notebooks/phase_02_training/README.md) に従って承認済み文を使用する。正式採択・Cue・Probe・コードの凍結後に08〜10へ進む。出力評価の妥当性確認は内部主解析を止めない。

## 保存・中断

SQLiteの状態とGitHubのmanifestを保持。約5分ごとおよび終了時に同期。既存runのデータを混ぜない。結果不明のAPI要求は再送せず、同一IDを照合して復元する。旧runは再開しない。24時間は準備目標であり強制停止時刻ではない。API費用・枠・品質条件・保存整合性は維持する。
