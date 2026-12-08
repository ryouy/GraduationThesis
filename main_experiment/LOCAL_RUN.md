# ローカル／Colab運用

> 次期runは[統合プロトコル v0.100](../docs/main_experiment_protocol_v0_100.md)と[実装指示書](../docs/main_experiment_implementation_handoff.md)を優先。以下は旧runの実装・運用記録。新runのBackground・25 X設定は未実装。

研究プロトコル v0.99 の条件は変更しない。**新版 phase1-tech-003 は末尾の「ローカル保存基盤 v2」を優先。旧版の運用説明は旧run用。**GPU不要な01/02/04/05/06/07/11/12をローカル優先、03/08/09/10は計算資源に応じColab GPUを利用する方針。現在実装済みは01/02のみ。

## 初回セットアップ（macOS/Linux）

```bash
git clone https://github.com/ryouy/GraduationThesis.git
cd GraduationThesis
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r main_experiment/requirements.txt 'transformers>=4.48,<5' 'sentence-transformers>=3.4,<6' 'numpy>=1.26,<3' 'pandas>=2,<3' 'matplotlib>=3.8,<4' jupyterlab
mkdir -p ~/.graduation_thesis
```

端末上で ~/.graduation_thesis/.env を作り、以下の2変数を設定する。キーをGitHubやNotebookに保存しない。ファイル権限は chmod 600 ~/.graduation_thesis/.env を推奨。Windowsは venv の Scripts/activate とホームディレクトリを使用。

```dotenv
OPENAI_API_KEY=自分のキー
GITHUB_RESULTS_TOKEN=自分のトークン
```

## Notebook

```bash
jupyter lab
```

main_experiment/notebooks/phase_01_preparation/01_concept_candidates.ipynb を開く。既定は無料確認。DRY_RUN=False にすると2概念の技術試験（通常API、既定1 USD）を許可する。通常APIの外部利用が過去24時間なく他writerが停止済みの場合のみ確認に y と答える。8のセルは自動巡回し、完了または監査待ちで停止する。PCをスリープさせない。02は同じrun ID・固定SHA・予算で開始。

## CLI（長時間実行）

Notebook設定のCODE_COMMITへ別のcloneを固定して使用する。既存runのコードSHAと異なる最新版で再開しない。

```bash
# 固定SHAを notebook から確認し、別cloneで checkout
git checkout --detach <固定SHA>
python -m main_experiment.run_phase1 --step 01
# 有料試験（明示許可）
python -m main_experiment.run_phase1 --step 01 --paid --budget 1 --exclusive-standard
# 01完了後
python -m main_experiment.run_phase1 --step 02 --paid --budget 1 --exclusive-standard
```

既定run phase1-tech-003。技術試験の既定はstandard（--exclusive-standard必須）、本番準備はbatch。--onceで一巡。明示切替は --mode batch / standard。同一runでは方式を固定する。02は50件/日の枠を超えうるため、自動待機または別途Batch技術試験を検討する。--main --reviewed --max-items 200 --run-id 別ID --paid --budget 明示額 は技術試験確認後のみ。研究本番v1.0の開始許可とは別。予算はrun全体、途中変更禁止。Phase 2の探索判定・最終独立評価の凍結を迂回しない。

## 安全停止と引き継ぎ

単一PCではOSロック、端末間は手動排他。ローカルの履歴・モデルキャッシュは保持。旧版ではGitHubを正本とする。新版はSQLite＋ローカルGitを実行時の正本、GitHubを同期済みバックアップとする。別端末への移行時は元のwriterを停止し、過去60分の利用履歴不明なら安全待機。HEAD競合は同一runのファイル一覧・SHAが完全一致する場合のみ再試行。結果不明のAPIや実験データ変更時は停止。通常450回／保存50回／60分、Batch 10・入力160,000上限を維持。PC停止中も送信済みBatchはOpenAIで処理するが、次ジョブの投入は再開後。監査CSVの未保存編集は自分で移す。

実行中の旧 phase1-tech-001 は元のSHA ce24dbb0a7793e87caa602084d5438e10749541a で継続する。新版は別run。新しいコードで旧runを強制的に移行しない。

## ローカル保存基盤 v2（phase1-tech-003以降）

01/02はローカル専用。SQLite (synchronous=FULL、transaction) にAPI intent、原応答、manifestを即時保存。GitHubはnative Gitの非force pushで5分ごとを目安に同期、終了・手動停止・長い待機前にも同期する。同期エラー時は未同期データを残し停止。READMEとグラフは公開時に最新remoteから再生成。既存REST API枠は他工程のため保持するが新版Phase 1の保存には使わない。出力のREST直近60分は旧runも含む共通ledger、保存通信のrest_callsは新版保存層のみ。native_git_fetches/pushesは試行回数、synced_batchesは確定同期回数。Git通信はGitHubの別の制限・障害の影響を受ける。

状態は ~/.graduation_thesis/storage/<run-id>/state.sqlite3 と git/ に保持。GitHubのwriter.jsonで同じrunの別端末再開を拒否する。所有権の自動解除・自動移行は未実装。別端末への移行は元の実行停止・同期確認・状態領域一式の安全なコピーが必要（同時利用不可）。ディスク消失時に未同期の送信intentを復元できないため、別端末での再生成を禁止する。Colab一時領域では新版を使わない。

旧phase1-tech-001/002は変更しない。新版の試験はphase1-tech-003の01から新規実行し、02も同じID・SHAで実行。研究条件は変更しない。無料テストと実API試験で同期・復元・消費量を確認する。

## 通常API / Batchの工程別選択・既存run移行

02の既定はBatch。standard / batch / autoを選択でき、autoは通常APIの日次残枠が未処理数に足りなければBatchへ振り分ける。短いRPM/TPM待ちは従来どおり。Batchは通常APIの日次枠とは別に既存のqueued token制御を維持。送信済みIDと原応答は再利用し、送信前のpreparedのみ方式変更可能（同一入力SHA・ID・履歴維持）。結果不明は停止。

phase1-tech-003は旧固定コード 0774828dbac07f4151c7443a9aa2761c7f6825e5 から明示的に02のみ移行可。元の設定・データは不変。研究config、生成・品質・Probe/Cue条件関連コードとAPI本文生成のGit blobを照合し、全チェックポイントのハッシュも検証。transport_historyと新しい実行コードSHAを原子的に保存し、旧コードの再開を拒否する。元のrun予算1 USDは変更しない。移行前にNotebookを停止し、カーネル再起動、同じMac・state領域・run IDで最新版02を実行する。

小規模技術試験の終了範囲はPhase 2の探索・選定まで。192文、Probe学習/探索評価、24 Cue、探索通過判定・保存復元を確認する。正式採択・独立確認・本実験全体は本番準備以降。 
