# Probe学習・概念探索・Cue準備

| 工程 | Notebook | 状況 |
|---|---|---|
| 03 全層特徴量抽出 | [GitHub](03_probe_hidden_states.ipynb) / [Colab](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_02_training/03_probe_hidden_states.ipynb) | 実装済・GPU実機未試験 |
| 04 Probe学習・探索評価 | [GitHub](04_probe_training.ipynb) / [Colab](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_02_training/04_probe_training.ipynb) | 探索部分を実装・実データ未試験 |
| 05 概念選定 | — | 未実装（探索通過と正式採択を区別） |
| 06 Cue生成 | — | 未実装 |
| 07 Cue選定 | — | 未実装 |

## 小規模技術試験

02の人手監査・再生成が終了して承認済み192文が保存されてから、02のwriterを停止。03/04は独立の phase2-tech-003 を使用し、元run phase1-tech-003 の承認済みチャンクとsource commitを固定。最大2ペア。入力runは変更しない。後続の候補探索判定をPhase 1へ連携する接続は未実装。

03はColabでGPUを選択、04はCPU可。両方の初期値DRY_RUN=Trueで自動テスト。実処理はSOURCE_WRITER_STOPPED=TrueとDRY_RUN=Falseを設定。GitHub SecretsのGITHUB_RESULTS_TOKEN（Contents書込・Release権限）が必要。OpenAI APIキーは不要。GitHub RESTの履歴が不明なColab初回は過去60分の未使用を確認できない限り安全待機。複数端末から同時実行しない。

03: 128入力ずつ（最後64）を全24層×896次元のfloat32圧縮NPZでReleaseへ保存し、刺激ID・token IDs・位置・型・SHA・環境をGitに保存。Qwenのuserのみ＋assistant生成直前のchat template、eager float32（v5と同一の層番号）。抽出環境変更時は別run。04: 学習64文/ラベルのみでscaler＋C=0.1/liblinear/seed42/max_iter2000のLogisticRegressionを層ごとにfit。探索32文/ラベルでAUC、タイプ内均衡を維持した固定Probeの片側9,999置換（plus-one）。L24 AUC>=0.80・p<=0.05の探索基準のみ。係数/スケーラ/評価スコアはRelease、層別CSVと検証メタデータはGit。BH・独立評価の標準化・正式採択は未実装。GPU実測・Release実動作はこれから確認する。

技術試験の終了範囲はCue選定と探索判定まで。研究条件はv0.99のまま。
