# 本実験 共通基盤

[最新統合プロトコル v0.100](../docs/main_experiment_protocol_v0_100.md) ｜ [実装指示書](../docs/main_experiment_implementation_handoff.md) ｜ [本実験の進捗](../README.md#本実験の進捗) ｜ [リポジトリTOP](../README.md)

**2026-12-09：次期runは25 X・24時間準備目標。** v0.100を唯一の優先仕様とする。既存config・コード・固定runは旧版であり未移行。以下は既存実装の説明で、新run仕様との矛盾はv0.100を優先する。

**Phase 1技術試験・Phase 2実装段階。** 01/02の通常API・Batch移行を実行確認済み。03/04の探索部分を実装。GPU・Release実機確認、正式採択・本実験は未実施。設定の未確定箇所（費用、追加モデルrevision、実装定数など）は埋めずに残しています。v1.0凍結前の本実験開始は禁止です。


## v0.100｜生成開始用ノートブック

| 工程 | Notebook | Colab |
|---|---|---|
| 01 概念候補生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) |
| 02 Probe説明文生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) |

**通常のColabクラウドで実行可能な構成へ変更。** GitHub直接チェックポイント保存、Drive・ローカルランタイム不要。Colab Secretsを使用。旧Notebook・ローカルrunは保持。固定コード `7c9d8f5bd9ba844bb7797ce6eb5d21e664124d13`、新run `v0100-colab-001`、同一予算。01/02暫定実装、実API未検証。 [実行ガイド](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/V0100_START.md)

## 構成

| モジュール | 役割 |
|---|---|
| config/ | v0.99設定、モデル、指示、分析、20工程 |
| common/rate_limit.py | rolling 60分、450通常・50予備、送信前記録 |
| common/github_storage.py | Git一括コミット、Release upload/download、SHA照合 |
| common/checkpoint.py | run identity・不変チャンク・復元・進捗 |
| common/api_client.py | 旧通常API入口（互換用） |
| common/batch_api_client.py | 通常/Batchの統合ジョブ管理、予算、復元、失敗分再処理 |
| common/batch_scheduler.py | 複数Batch投入、待機token制御、依存チャンク検証、回収優先 |
| common/model_loader.py | 固定revision、実際の層数・次元、GPU |
| common/validation.py | ID・設定ハッシュ・日本語Markdown・本番ゲート |
| common/logging_utils.py | 秘密を含まない構造化ログ |
| common/dashboard.py | manifestから静的進捗データを生成 |
| tests/ | オフライン単体試験 |
| common/phase2_probe.py | 03/04 承認入力・全層特徴量・探索Probe |
| notebooks/ | Phase 1の2本・Phase 2の03/04・以降の予定表 |
| runs/ | run別manifest・チャンク（未開始） |

## 実行契約（後続Colab共通）

- GitHubへのアクセスは1つのColabセッションだけで行う。異なるランタイムでの並列処理・同一tokenの他プロセス利用は禁止。450回で通常処理停止、500回を絶対上限とする。ローカルledgerは送信前に記録。Colab切断でledgerが失われた場合、既定で新規API利用を60分停止する。過去60分間の利用なし・他セッション停止を確認済みの初回のみ confirmed_idle=True。複数端末共有の分散レート制御は未実装。
- Colab Secretsの GITHUB_RESULTS_TOKEN を使い、コードやmanifestに秘密を書かない。公開リポジトリのため公開可能な研究データだけ保存。GitHub APIアクセス権、Releasesの実アップロード・復元は別途技術テストが必要。
- GitHubStorageとCheckpointは固定コードcommit・config_digestを記録する。runの版違いを検出して停止。pendingで保存済み成果物をSHA確認後のみスキップする。API枠不足なら新規計算を止め、予約枠で未保存チャンクの保存を優先する。切断前に保存できなかったものは再実行する。
- 小規模UTF-8成果物はGit treeの一括生成、複数論理チャンクはCheckpoint.save_batchで一括コミット、バイナリはReleaseへ。再開時は固定コミットのGit treeのblob SHAを一括照合（SHA-256も保存）、Releaseはタグごとのasset一覧・digestを照合し、必要時のみ個別取得。Release assetを確認してからmanifestを保存。競合時は強制pushや上書きせず停止・再読込。分割数、容量、API使用量を技術試験で調整する。
- 通常の処理チャンク上限はconfigを使用し、後続ノートブック側が実際のバッチ・5分以内の中間保存・集約を実装する。共通基盤自体は実験データを生成しない。
- API費用上限は未確定。新規ColabはManagedAPIを使用し、通常/Batchの使用量・予約費用をrun単位で合算。課金不明時は自動再送しない。固定プロンプト・監査規則・統計コードは各工程で実装し、v1.0前に照合する。
- モデル読み込み時のdtypeは記録し、0.5B以外はrevisionを確定するまで停止。03/04のHidden Stateと探索Probeを実装。独立確認・Logit Lens・本実験推論は未実装。

## 進捗記録

manifestの chunks（保存済みID、step_id、units、成果物SHA/参照）から各工程の保存済み数を集計する。steps に status、target、message、counts（合格・不合格・監査待ち等）、resume_from、missing、errors、links を保存できる。categories はカテゴリーごとの探索・確認・採択等、metrics は公開可能な数値集計のみを指定。件数の単位はconfig/phases.jsonを参照。正式採択後に対象数を更新する。未確定分母はnullにする。テストrunと本番runを分ける。

進捗はトップREADMEの専用マーカー内に統合。Checkpoint.save_batch／publish_progressがmanifest、run別progress.md、progress_index.json、READMEの進捗欄・フェーズ別とカテゴリー別のSVGグラフを同一コミットで更新する。READMEの他の節（手動で管理するロードマップを含む）は変更しない。技術テストと本実験を分離し、各runの詳細記録も保持。Web版は同じREADMEを通常の資料閲覧画面で表示するため別画面・閲覧時API呼出しは不要。表示は最終保存（Web版は最終デプロイ）時点。READMEと索引を固定HEADから各1回読み、更新ファイルを一括tree生成する。

## 通常API・Batch API

[併用運用・復元手順](../docs/main_experiment_batch_api_policy_20261203.md) を参照。`config/api.json`で各工程の既定方式を管理し、Colabの`API_MODE`で切り替える。`ManagedAPI.prepare` → `submit` → `poll` → `collect`（通常は`submit`まで）を用いる。状態と費用はmanifest・READMEへ保存。API呼出しの成功は研究工程の完了とは別であり、結果の品質検査後に研究用チャンクへ保存する。少量の技術試験では明示的な小額予算と通常APIを使用する。

## Batch並列処理

`BatchScheduler` にOpenAIの管理画面で確認したqueued input token上限を明示し、独立リクエスト群を `enqueue`、`tick` で回収・確認・複数投入する。既定最大10 Batch、確認した上限の80%から外部待機tokenを差し引く。2026-12-03確認値は200,000（通常枠とは別）、ローカル枠160,000、1 Batchの目標20,000入力token。実行前に現在の管理画面と照合し明示指定する。`tick` は待たずに戻り、Colab再開時にもmanifestから既存Batchを復元する。依存チャンクを指定し品質検査・正式候補固定などの順序を守る。GitHub保存は単一writer・毎時500回制限を維持。通常APIは単一writer・直列でRPM/RPD/TPMを管理しGitHubの送信intentから復元。GPU/CPUの自動工程スケジューリングは未実装。詳細は[併用方針](../docs/main_experiment_batch_api_policy_20261203.md#並列batch投入2026-12-03追記)。

## テスト

リポジトリルートで python -m unittest discover -s main_experiment/tests -v を実行。オフライン単体試験は実APIやGPUを使わない。実際のGitHub書込、Release、Colab切断・復元、500回制限の連続運用、モデル数値整合性、費用の技術試験は別途実施する。


## Phase 1

[実行手順・Colab・データ仕様](notebooks/phase_01_preparation/README.md)。通常APIの永続記録はGitHub上の送信intentを使用。研究データはGoogle Driveに保存しない。

## ローカル／Colab自動運用

[ローカル実行ガイド](LOCAL_RUN.md)。Phase 1のNotebook・CLIはローカル優先、GPU工程はColabを予定。新版で技術試験を行い、Phase 2以降の未実装工程にも共通運用を適用する予定。同一runの固定SHAは維持する。

## Phase 2 技術試験

[03/04実行手順](notebooks/phase_02_training/README.md)。Phase 1の承認済み入力を固定commitで参照する独立run。実Releaseの保存・復元とGPU実測はこれから。05〜07および元runへの探索判定連携は未実装。

## Batch容量の改善試験

[実測・読取専用診断・公式token計数の少数試験](BATCH_CAPACITY.md)。現行runの条件や固定コードは変更しない。

## 12/3の高速化・規模縮小検証

| 検証 | 資料・実行入口 |
|---|---|
| Probe文数32/16/32 | [再分析結果](../experiments/2026-12/1203_probe_size_reanalysis/README.md) |
| Cue 80/100/120/140 | [再分析結果](../experiments/2026-12/1203_cue_size_reanalysis/README.md) |
| Batch容量・公式token計数 | [BATCH_CAPACITY.md](BATCH_CAPACITY.md) |
| 意味的重複監査の共通化 | [DUPLICATE_EFFICIENCY.md](DUPLICATE_EFFICIENCY.md) |
| medium / low | [EFFORT_TRIAL.md](EFFORT_TRIAL.md) ・ [VS Code Notebook](../experiments/2026-12/1203_reasoning_effort_comparison/reasoning_effort_comparison.ipynb) |

現行技術試験とは独立して検証する。通常API・Batchの上限は維持し、品質確認を経ず本番適用しない。
