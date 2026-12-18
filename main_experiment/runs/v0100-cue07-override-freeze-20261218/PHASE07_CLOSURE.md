# 07 終了承認記録（研究者例外承認）

- 決定日：**2026-12-18**
- 目的：2026-12-23（水）のラボミーティングまでに08用のCueデータを固定する。
- 対象：38ペア×24文＝**912文**
- `operational_status`: **complete_by_researcher_override**
- `formal_adopted`: **true（研究者の明示的な例外承認による。通常の監査基準達成ではない）**
- データセット：[`selected_cues.csv`](selected_cues.csv)
- 元データ：[`main_experiment/runs/v0100-cue07-continuous-provisional-001`](../v0100-cue07-continuous-provisional-001/manifest.json)
- 検証：全912文 `machine_pass=True`、38ペア各24件、4意味タイプの件数充足、関連20文の `|Spearman(dX,dY)|≤0.30` 全38ペア達成、Cue ID重複・ペア内正規化後文章の完全一致重複はゼロ。

## 研究者による例外承認と品質監査の扱い

研究者からの2026-12-18の指示：「07の品質監査と正式採択を強引に強制的に完了したい」「正式終了ってことにしておいて」。

この指示を、**未実施の独立AI品質監査・意味重複監査・人手監査、および最新v1.1の選定目的関数との差異を明記した上で、既存912文を例外的に一括採択する承認**として記録する。

- AI品質監査：**実施していない。免除（waived_not_performed）**
- 意味重複監査：**実施していない。免除（waived_not_performed）**。ペア内の文章完全一致重複チェックのみ実施。
- 人手監査：**実施していない。免除（waived_not_performed）**
- 既存の選定：`continuous_dx_v1`、`rho_penalty + coverage + max_gap`。現行プロトコルv1.1はgap最小化を採択目的としないため、**仕様差異を例外として容認**した。現行v1.1に完全準拠した再選定が行われたとは主張しない。
- Cueの事実性・自然さ・対象概念への適切な関連・潜在的意味重複は**未確認のまま**。機械チェック合格と品質監査合格は同義ではない。
- 本承認により、**07工程を研究者判断で正式終了（例外承認）と記録**。科学的な品質保証や標準プロトコル適合を示すものではない。

## 再現性と次工程への引継ぎ

1. 元の`main_experiment/runs/v0100-cue07-continuous-provisional-001/`のmanifest/CSV/診断を**変更・削除していない**。
2. 新しい`selected_cues.csv`は原文・ID・dX・dY・kind・style・intended_bandを保持し、`formal_adopted=True`と`selection_status=adopted_by_researcher_exception`、監査免除列のみを追加した**派生スナップショット**。既存sourceの`ai_state=pending`は書き換えない。
3. [固定概念ペア38件のCSV](concept_pairs.csv)にもX/Y名称と定義を保持し、Cueの38ペアとID照合した。凍結manifestの `input_frozen=true` は**研究者例外承認によりこの入力集合を以降変更しない**ことを意味する。
4. 08でこのスナップショットを使用する場合、`manifest.json`の`adoption_basis`と`audit_waivers`、`protocol_deviations`も下流manifestに継承する。
5. **05後半の独立確認・BH補正・概念の正式採択はこの07承認で自動的に完了しない**。研究室向け先行分析と最終事前登録どおりの確認分析は分けて表示する。
6. 監査を後日実施して不合格文が出た場合は、元の912文を改変せず、新runで再解析・感度分析し差異を報告する。

この終了記録は事後的な条件変更の透明な履歴であり、未実施監査の「実施済み」を記載するものではない。
