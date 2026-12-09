# Phase 1：候補・Probe説明文準備

## v0.100｜生成開始用ノートブック

| 工程 | Notebook | Colab |
|---|---|---|
| 01 概念候補生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates_v0100.ipynb) |
| 02 Probe説明文生成 | [GitHub](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation_v0100.ipynb) |

**通常のColabクラウドで実行可能な構成へ変更。** GitHub直接チェックポイント保存、Drive・ローカルランタイム不要。Colab Secretsを使用。旧Notebook・ローカルrunは保持。固定コード `7c9d8f5bd9ba844bb7797ce6eb5d21e664124d13`、新run `v0100-colab-001`、同一予算。01/02暫定実装、実API未検証。 [実行ガイド](https://github.com/ryouy/GraduationThesis/blob/main/main_experiment/V0100_START.md)



v0.99の研究条件を継承する実装。**最新のphase1-tech-003は末尾のSQLite・native Git版を優先。以前のColab・REST手順は旧run専用。**旧版phase1-tech-002の01実API試験は完了。新版保存層の実API試験・02人手監査・正式採択は未実施。Phase 2以降はまだ作成しない。

| ノートブック | 役割 | Colab |
|---|---|---|
| [01_concept_candidates.ipynb](01_concept_candidates.ipynb) | 概念候補生成・独立監査・固定距離と順位 | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates.ipynb) |
| [02_probe_text_generation.ipynb](02_probe_text_generation.ipynb) | Probe説明文の生成・機械/AI/意味/人手監査 | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation.ipynb) |

## 実行順（旧版の手動巡回手順。新版は下のローカル自動運用を参照）

1. 01をDRY_RUN=Trueで実行。テスト・2概念計画・コードSHAを確認する。
2. 実行者がColab Secretsに OPENAI_API_KEY / GITHUB_RESULTS_TOKEN を登録。両ノートブックは同じ固定SHA・RUN_ID・予算・MAX_ITEMSを使用。技術試験用のrunは test とする。
3. 01でCODE_COMMITを入力、DRY_RUN=False、ALLOW_PAID_TEST=True、MAX_ITEMS=2、API_BUDGET_USDを明示。API_MODEの既定はbatch。無料確認済みならDRY_RUN=Falseだけで既定1 USDの技術試験を許可する。初回または利用履歴消失時はモデル読み込み前に確認が表示される。過去60分未使用かつ他セッション停止済みなら y と入力。確認できない場合は表示の再開時刻まで安全停止する。既存利用履歴とGitHubからの制限通知は保持し、通常枠450・保存枠50は変更しない。通常APIは外部利用のないことを確認しCONFIRM_ACCOUNT_EXCLUSIVE=True。
4. 01の処理セルを5分以上の間隔で繰り返す。送信済みBatchはColab切断中にもOpenAI側で処理。切断後はRESUME=True。未送信キューは再開が必要。Batch待機中のGPU占有は不要。
5. 02を同じrun、RESUME=True、TEXT_MODE=exploreで開始。固定順位の第1 Yから探索し、既存の探索判定が不合格になるまで次順位Yを生成しない。PAIR_WINDOW=2が技術試験初期値。
6. 人手監査CSVはチェックポイントが原本。Colab一時領域に復元されるCSVのdecision、reason、reviewer（仮名ID）を編集して同名ファイルを置く。未確認のまま合格にしない。処理セルを再実行し保存する。抽出監査不合格は該当生成グループの追加監査。系統的問題、長さ偏りは人手判断で停止する。
7. 02のconfirmはPhase 2の固定成果物が揃うまで停止する。手動で架空の通過記録を作らない。

## 保存仕様

原リクエスト、Batch ID、応答・エラー、usage、費用はManagedAPIの不変APIイベント。研究成果物は `main_experiment/runs/{run_id}/checkpoints/{chunk_id}/` の manifest 参照付きSHA-256管理。Google Driveには保存しない。Colab一時ファイルは消失可能、GitHubから復元する。

| chunk ID | data.json / その他 |
|---|---|
| phase1-run-settings | scope、固定モデル・commit・config hash・予算、environment.json |
| xraw-{category_id}, xaudit-{category_id}, xfixed-{category_id}, x-fixed | X候補原順位、監査、固定定義・別名・除外理由、x_candidates.csv |
| yraw-{x_id}, yaudit-{x_id}, rank-{x_id} | Y候補20、独立監査、定義、dXY、X/Y tokens、順位・除外理由、pairs.csv |
| concept-summary-* | 保存済み順位の集計、カテゴリー・距離分布SVG |
| pt-{mode}-{pair_id}-r{0..2}-* | 生成ID・スロットID・attempt、品質、重複候補と判定、監査票・人手判定・再生成履歴 |
| probe-approved-explore-{pair_id} | 192文の学習/探索承認データ。probe_texts.csvにconcept, split, label, style, user_prompt, id, slot_id |
| probe-approved-confirm-{pair_id} | 64文の独立確認承認データ。同じCSV契約 |
| probe-rejected-{mode}-{pair_id} | 2回の追加生成後の不足理由、保持データ |

固定順位：(dXY>=0.60優先、同一token数優先、差昇順、dXY降順、固定ID昇順)。0.60未満も残す。正式採択とは別。X/Y定義を書き換えない。文章タイプはstructure/action/situation/function。予備実験v5の10–24語生成・機械検査6–40語を継承。固定seed 42、正規化NFKC・英数字語境界、複数形簡易規則は実装初期案で技術試験後に凍結。埋め込み類似度0.85、SequenceMatcher 0.80、上位5近傍は比較候補抽出であり、自動除外は完全一致のみ。AIによる意味判定を別に行う。最終独立文は既存学習・探索・Cueと比較する。Phase 2側でCue生成時にもProbe文との比較が必要。

## Phase 2接続契約（未実装のため技術試験後に照合）

探索結果 `explore-decision-{pair_id}` のdata.jsonは pair_id, decision(pass/fail), reason, probe_pass, cue_pass, probe_chunk, cue_chunk を保持。テキスト不足の場合のみ text_fail=true と保存済み probe-rejected-* が必要。通過時はProbeとCueの合格根拠を保存。これらを実際のPhase 2実装で生成する。

正式確認候補全体の固定チャンク `phase2-confirmation-freeze` は protocol="0.99", complete=true, pairs（pair_id, x_id, probe_chunk, cue_chunk, probe_chunk_sha256, cue_chunk_sha256, explore_sha256 の配列）, pairs_sha256 を持つ。各SHAは共通json_bytesのSHA-256。probe/cue SHAはmanifestのartifacts配列を対象。Cue data.jsonはrowsに24件のid,text,quality_status=pass。02は保存済み参照・ハッシュ・探索合格・重複X・カテゴリー15候補上限を確認してから生成する。Phase 2の実装・実物との結合試験は未実施。

## 制約

通常APIは同一writer・24h rolling ledger。GitHubのprogress_indexから全runの送信前intentを復元する。外部アカウント使用分を自動把握する機能はない。GitHub APIの450/50枠・Batch token枠・予算は既存共通コードで制御。通常APIは安全優先の直列、Batchは最大10並列。自動GPU/CPU工程切替や分散writerは行わない。実際のAPI応答・モデルダウンロード・料金・GitHub連続保存・復元はColabで要検証。

## ローカル自動運用（新版）

新版の既定runは phase1-tech-002。旧 phase1-tech-001 は固定SHA ce24dbb0a7793e87caa602084d5438e10749541a のまま保持し、コードの混在を禁止する。新runでのみ以下を試験する。

1. リポジトリをcloneし、Python 3.11/3.12の仮想環境を作る。JupyterLabまたはVS Codeで01を開く。
2. ~/.graduation_thesis/.env に OPENAI_API_KEY と GITHUB_RESULTS_TOKEN を設定する（リポジトリ外、共有しない）。環境変数でも可。Colabは既存Secrets。THESIS_STATE_DIRで履歴・コードキャッシュの場所を変更可能。
3. 技術試験は通常API、本番準備はBatchを既定とする。同一runで方式を変更しない。通常APIの外部利用なしを確認した場合のみ y と回答する。DRY_RUN=True（既定）で確認。実行を許可する場合はDRY_RUN=False、予算を明示し、8のセルを1度実行。AUTO_RUN=Trueなら自動巡回する。02は01の同一runの完了後。
4. 人手監査時は表示されるCSVを編集し8を再実行する。Phase 2の判定が必要な段階は停止する。PCのスリープ・カーネル終了時は未送信処理停止、送信済みBatchは継続。新しい端末へ移る際は他writerを終了し60分枠を遵守する。
5. CLIも利用可能：[ローカル運用ガイド](../../LOCAL_RUN.md)。

同一PCの複数writerはファイルロックで禁止。別端末間の分散ロックは未実装。通常APIとBatchは明示選択し、同じ研究条件を使用。通常APIでは成功応答後すぐ次工程へ進み、RPM/RPD/TPM不足時だけ待機。02は日次50件を超えうる。異常な応答や送信結果不明は自動再送しない。GitHubの同一run以外の変更のみ、ファイル照合後に自動追従する。

## SQLite・native Git版（phase1-tech-003以降）

ローカルVS Codeで実行。旧runは固定SHAを維持。新runは01から開始し、02は同じrunを使用。API送信前と応答受領直後にSQLiteへ記録し、5分目安・終了時にnative Gitでまとめて公開する。別端末で同じrunを起動しないこと。詳細は[ローカル運用ガイド](../../LOCAL_RUN.md)。研究プロトコル・生成条件・採択条件は変更しない。

02の既定API_MODEはbatch。未送信だけを投入し、既存phase1-tech-003の通常API結果を再利用。移行履歴はmanifestと不変チェックポイントに保存。小規模技術試験はPhase 2探索・選定まで。
