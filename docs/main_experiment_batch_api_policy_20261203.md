# 本実験：通常API・Batch API併用方針

2026-12-03 採用。統合プロトコルv0.99第11章の実装補足。研究条件・刺激品質・採択規則・分析計画は変更しない。共通基盤を実装したが実API接続試験・実際の課金・品質同等性の確認は未実施。

## 方式の選択

| ノートブック | 既定 | 利用対象 |
|---|---|---|
| 01 概念候補 | batch | 少量技術試験・追加のみstandard可 |
| 02 Probe説明文 | batch | 学習・探索・独立評価の生成、品質監査 |
| 06 Cue生成 | batch | 初回の大量候補生成 |
| 07 Cue選定 | batch | 品質監査・意味的重複判定 |
| 11 出力評価 | batch | 意味的同定・Cue妥当性（重複排除後） |
| その他 | 不使用 | ローカルGPU/CPU |

技術テスト・少量追加生成・逐次依存する候補探索はstandardを優先。方式はColabのAPI_MODEで選択し記録する。異なる工程（生成→監査→採択等）を一括バッチに混ぜない。最終独立評価用の説明文は正式確認候補集合の固定後に別ジョブで作成する。Batchと通常でモデル、reasoning medium、プロンプト、生成上限・判定基準を揃える。GPT-6 Lunaのモデル版固定と実際のAPI応答・評価品質の比較は技術試験で確認する。

## 実行・再開

共通入口は main_experiment/common/batch_api_client.py の ManagedAPI。旧TextAPIは互換用で新しい実験ノートブックから直接使用しない。以下の操作はノートブックに日本語説明セル付きで実装する。

1. 一意のjob_id、工程ID、一意custom_id、プロンプト、出力上限、保守的な入力token上限を指定。prepareでJSONLとSHA-256、モデル、方式、費用予約、IDをGitHubへ先に保存する。
2. submit。入力ファイルIDを保存し、Batch作成前にcreating状態を保存。Batch IDを取得したら即保存。通常APIは1リクエストのintentを先に保存して結果を保存する。SDK内部の自動再試行は無効。
3. Batch送信後はColabを閉じられる。再開時は同じrun_id、code_commit、config hash、job_idを使い、manifestから状態を復元。pollで状態・件数を取得。状態変化時のみGitHubへ記録する（確認間隔は初期案5分以上）。待機中にGPUを占有しない。
4. 終端状態（completed/failed/expired/cancelled）を確認したらcollectで出力・エラーファイルを取得。順序ではなくcustom_idで入力に対応付け、未知・重複IDは停止。原結果と正規化済み結果（分割ファイル）をGitHubへ保存。resultsで保存済み正規化結果をハッシュ確認して再取得できる。API成功件数は品質合格・研究データ件数に加算しない。
5. 明示的な失敗IDのみretry_failedで別job IDに再処理。既に成功したID、結果不明IDは自動再送しない。元プロンプト・モデル・パラメータを変更しない。最大初回＋5回。通常APIへの切替は1件単位。生成品質に起因する再生成は新規刺激ID・別ジョブでプロトコルの上限に従う。

入力アップロードの応答喪失時はuploading状態で停止し、OpenAI Filesで確認したfile IDをattach_fileで入力hash照合後に復旧。Batch作成の応答喪失時はcreating状態で停止し、recover_submissionでメタデータ（run ID/job ID/input SHA）を照合。見つからない場合も自動再作成しない。通常API応答喪失は課金確認まで停止する。明示的429拒否は失敗として保存し、Retry-After等を確認後に再処理する。曖昧状態の解消には人手確認が必要。原本保存・GitHub API枠・同一runの競合規則はv0.99を維持する。

分割初期値は最大500リクエスト・8MB入力/バッチ（OpenAIの最大値を使い切らない）。24h completion_window。出力ファイルの期限に注意し早めに回収。APIステータスは保存済み時点の情報でありリアルタイムではない。

## 予算・使用量

2026-12-03確認のGPT-6 Luna短文テキスト単価（USD/100万token）：

| 方式 | 入力 | 出力 |
|---|---:|---:|
| standard | 0.10 | 0.50 |
| batch | 0.05 | 0.25 |

[公式モデル料金](https://developers.openai.com/api/docs/models/gpt-6-luna) ／ [Batch公式仕様](https://developers.openai.com/api/docs/guides/batch)

通常とBatchの入力・出力token、推定費用、未確定予約費用をrun単位で合算する。事前の明示予算なしにジョブを作成できない。未確定のジョブは保守的なtoken上限から予約し、結果取得後は実際に記録されたusageへ切り替える。usage不明分は予約を維持。入力は申告上限とUTF-8バイト数＋256の大きい方で短文の保守的概算とする。長文追加料金・キャッシュ等は別途考慮し、請求額を保証する上限ではない。料金は技術試験時に再確認し、未確定の研究全体予算はまだ設定しない。単一runの途中で予算を勝手に変更しない。複数run横断の予算は人手で管理する。

## 検証・開始条件

オフライン試験は偽APIで、入力順序と出力順序の違い、重複防止、途中再開、応答喪失復旧、失敗分のみ再処理、予算・使用量・README進捗を検証する。実APIでの少数リクエストのsubmit/collect、通常とBatchの出力品質・実測token/待ち時間、GitHubへの実保存・復元、価格確認は未実施。ノートブック本体は別途作成。v1.0前に分割・モデル版・予算・必要な監査を固定する。



## 並列Batch投入（2026-12-03追記）

大量の独立処理はカテゴリー・概念・文章タイプ・評価種別等の論理的まとまりで分割し、同じColabから複数のBatchを投入する。OpenAI側の非同期処理が並列に進むため、1件のBatchの完了を待って次のBatchを送る必要はない。ただし同時実行の速度・順序はOpenAI側が決定する。

- 共通スケジューラ：BatchScheduler（common/batch_scheduler.py）。enqueueで準備、tickで回収・状態確認・空き枠への投入を一巡し、待たずに戻る。tickを再実行すれば空き枠を補充する。Colab停止中は送信済みBatchだけOpenAI側で処理され、未送信キューの自動投入は行われない。
- 初期の同時Batch数は最大10（1～10の範囲で設定）。実際のモデル別Batch/Background queued input token limitは[OpenAIのLimits](https://platform.openai.com/settings/organization/limits)で確認して明示する。ローカル使用枠は確認値の80%から他の待機tokenを差し引く暫定値。未設定での大量投入は禁止。OpenAI側の実トークン使用枠をAPIで自動取得する機能ではない。別runや別サービスの投入と競合しない運用が必要。
- 1 Batchは最大500リクエスト・8MBかつローカルtoken枠以内で決定的に分割する。再開時はprefix、入力順、分割設定を変更しない。投入済み／作成結果不明のBatchは保守的に全入力上限を使用枠に計上する。結果不明の送信は人手で照合するまで新規投入停止。
- 生成済み・監査済み等の保存済み依存チャンクを指定できる。API結果取得だけで品質合格にしない。最終独立確認文の作成は候補集合固定の成果物を確認した後。概念間の並列化は研究上の独立性やY候補順位・停止規則を変更しない。
- GitHub書込みを並列化しない。毎時500回（通常450、保存予備50）を維持。新規送信は通常枠60回の余裕を確認、状態確認は通常枠15回、回収は予備込み15回を初期の事前確認値とし、実際のリクエスト毎にも既存limiterを適用する。完了回収を優先し、枠不足時は止めて再開。ポーリング間隔は同一セッションで300秒以上。
- READMEには実行・送信確認中／待機／回収待ち／回収済みBatch数と通常・Batch費用を記録する。OpenAIのリアルタイム状態はColabで確認する。
- 通常APIのスレッド並列化とGPU/CPUの自動スケジューリングは今回未実装。ノートブックごとの独立処理のキュー登録、品質判定、依存チャンク指定、GPUミニバッチ化は後続実装。初期値の妥当性・実際の待ち時間・GitHubリクエスト数を2概念技術試験で測定する。

公式仕様：[Batch API](https://developers.openai.com/api/docs/guides/batch) ／ [Rate limits](https://developers.openai.com/api/docs/guides/rate-limits)（2026-12-03確認）。費用・token上限・24h枠は公式仕様に従い、アカウントの実際の利用枠を優先する。

### アカウントの確認値（2026-12-03）

GPT-6 Luna：通常API 60,000 TPM / 10 RPM / 50 RPD、Batch/Background queue limit 200,000（画面表記TPD）。公式のBatchキュー定義では処理待ち入力tokenの上限で、完了により枠が解放される。実アカウントの確認値を config/api.json に記録。通常APIの日次50件・毎分10件・60,000 TPMは永続rolling ledgerで制御する（実通信未検証）。Batchは160,000入力tokenを同時投入の保守的上限、1 Batchの目標を20,000入力tokenとする。単独リクエストが目標を超える場合は全体枠内で単独分割。500件・8MB上限も維持。入力上限は保守的見積りであり、実際のtoken数・利用枠変更は技術試験時に再確認する。分割は外部キューの変動によらず、投入可否のみ外部利用分を差し引く。01の既定もbatchに変更する（2026-12-03合意）。公式：[Rate limits](https://developers.openai.com/api/docs/guides/rate-limits) ／ [Batch FAQ](https://help.openai.com/en/articles/9197833-batch-api-faq)。
