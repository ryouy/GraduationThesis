# Phase 2｜03〜07 進捗・実験成果物

更新：**2026-12-18**。**07は研究者の明示的な例外承認により正式終了**しました。最終のCue入力は新しい凍結runを正本とし、元の暫定runは歴史資料として保持します。

## 保存済み成果

| 工程 | 確認できた成果 | 状態 |
|---|---|---|
| 03 | [全24層Hidden State](../../runs/v0100-gpu03-12b0d76aeee9793fc6d6a6ff/progress.md)、3,648文 | 探索完了 |
| 04 | [探索Probe](../../runs/v0100-cpu04-bdbbfea8e88e670c44643aaf/progress.md)、38ペア×24層＝912層 | 探索完了 |
| 05前半 | [Cue対象38ペア](../../runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/progress.md) | 対象固定・05正式採択は未完了 |
| 06 | [初期Cue export](../../runs/v0100-cue06-local-dbfaf57b4d62cb129aa29bd8/exports/manifest.json)：5,320候補 | 生成保存完了 |
| 06.5 | [追加Cue report](../../runs/v0100-cue065-round01-001/augmentation/report.json)：1,140候補 | 追加生成保存完了 |
| 07（元） | [暫定選定manifest](../../runs/v0100-cue07-continuous-provisional-001/manifest.json)：38ペア×24文＝912文 | 数値選定38/38達成・元の未監査記録 |
| **07（確定）** | **[採択スナップショット](../../runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)・[承認記録](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)** | **研究者例外承認で正式終了** |
| 05後半 | 独立確認、BH qを含む概念採択 | 未完了 |
| 08 | [Colab入口](../reproducible_colab/08_main_hidden_states.ipynb) | 実装済み／GPU実走・例外入力の受入れ未検証 |

## 07の終了基準と監査免除

07の元の選定を再検証し、912/912文の機械検査PASS、Cue ID・ペア内正規化完全一致の重複なし、関連20/無関係4×38ペア、関連Cueの`|Spearman(dX,dY)|≤0.30`全38ペアを確認しました。

研究者は**2026-12-18**、ラボミーティング（12月23日）に向けて**AI品質監査・意味重複監査・人手監査の未実施を明記し、その実施を免除して912文を一括採択**するよう指示しました。同時に、旧選定目的`rho_penalty + coverage + max_gap`がv1.1の距離gap非最適化と異なる点も例外として採択しています。

- `operational_status=complete_by_researcher_override`、`formal_adopted=true`（**例外承認による**）。
- AI品質、意味重複、人手監査はすべて**waived_not_performed**。品質合格・通常プロトコル完全遵守を証明するものではありません。
- 原`v0100-cue07-continuous-provisional-001`は変更なし。新しいCSVで採択フラグと監査免除の来歴を追記しました。
- [例外承認の証拠・方法・制約](../../runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md) ／ [2026-12-23ラボ向け要約](../../runs/v0100-cue07-override-freeze-20261218/LAB_MEETING_20261223.md)。

## 新規Colab再現版の05後半

[05単独Notebook](../reproducible_colab/05_concept_selection.ipynb)には、**05前半に続いて独立確認X/Y各32文/ペア、別AI監査、署名済み人手確認、固定探索Probeで全24層再測定、9,999回置換検定、L24/他層を区別したBH補正、正式採択のチェックポイント保存**を必須工程として実装しました。実行時のモード選択による後半の省略はできません。現時点で有料API・GPUを使った一連の実走検証は未完了です。監査CSVやGPUが不足していれば停止し、05完了と誤表示しません。

新しい03・04は別々のNotebookであり、03+04連続実行の入口はありません。歴史的に成功した旧統合Notebookは再現証跡として引き続き保全します。

## 次工程への引継ぎ

[07例外採択CSV](../../runs/v0100-cue07-override-freeze-20261218/selected_cues.csv)を08のCue出発点にできます。ただし、05後半の独立確認・BH補正による正式な概念採択は07の免除に含まれません。現行08 Notebookは監査完了フラグを必須にしているため、**研究者例外承認runを使うラボ用先行分析は、下流で例外モードを明示的に実装・検証し、正式確認済み結果と区別する必要があります**。未実施監査を`true`と偽装してチェックを通してはいけません。

研究設計：[現行v1.1](../../../docs/main_experiment_protocol_v1_0.md)。実行入口：[01〜08のColab案内](../reproducible_colab/README.md)。
