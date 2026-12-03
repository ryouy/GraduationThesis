# reasoning effort 縮小試験（2026-12-03）

50 X・32/16/32方針の実装前に、GPT-6 Lunaのmediumとlowを比較する。研究対象のQwen、生成・監査プロンプト、出力上限、採択基準は変更しない。まず既存dog/treeの保存済み入力から4タイプの生成4件、品質監査4件、重複監査2件を固定選択。各方式10件（新規mediumも実行して比較、合計20件）。旧結果は参考にとどめる。各armは別run・固定SHA・予算上限。両方式の生成文を人手でblind評価し、監査は同じ刺激で一致・見逃しと人手の正誤を確認。出力token・reasoning token・通常APIの送信から保存までの時間を測定。実行順や混雑による交絡、1ペアの小標本、mediumも正解ではないことに注意。全件JSON/ID一致、生成品質の低下がないこと、監査の危険な緩和がないことを暫定判断材料にする。Cue・最終回答評価にはこの結果だけで適用しない。各工程で追加比較する。なし(none)や別モデルは次段階。入力枠の上限は変わらない。

## Notebook（VS Code・ローカル）

[reasoning_effort_comparison.ipynb](../experiments/2026-12/1203_reasoning_effort_comparison/reasoning_effort_comparison.ipynb) を開き、既存の .venv312 kernel でセル1〜2を実行。02 writer停止と日次枠を確認した場合のみセル3の設定を変更してmedium、lowを個別に実行する。初期設定では課金操作を行わない。Colab不可。

## 実行（ローカル・CLI代替）

git fetch origin後、最新版のコードでリポジトリルートから同じvenvを使う。

    python -m main_experiment.effort_trial_check

読取専用。元の固定commitを参照。実API試験は他writer・通常APIの利用を停止し、日次枠に空きが20件以上あることを確認してから実行。

    python -m main_experiment.effort_trial_check --execute --effort medium --budget 0.25 --exclusive-standard
    python -m main_experiment.effort_trial_check --execute --effort low --budget 0.25 --exclusive-standard

予算$0.25/armは上限であり、実費ではない。既存の通常API ledger、SQLite/Git保存、曖昧な失敗の再送禁止を使用。試験中断後は同じコード・同じ予算・同じコマンドで再開。実行済み結果は再送しない。試験結果は独立runに保存。人手CSVは ~/.graduation_thesis/effort-blind-review.csv に保存する。現行02と本番設定は変更しない。実APIは未実施。

公式仕様: https://developers.openai.com/api/docs/models/gpt-6-luna
