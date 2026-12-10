# 工程間依存関係と入出力契約

本書は論理契約。物理パス・schema版・必須列・dtypeはMASTERが新run基盤の実装時に確定し、既存旧runの形式を推測で書き換えない。未確定の契約に依存した本番は禁止。合成fixtureで開発は可。

## 実行順（01〜07は候補探索ループ）
- 01順位固定 → 05探索状態管理 → 02学習/探索 → 03特徴量 → 04探索判定 → 通過時06→07。04または07不通過なら05が次Y/次Xを決定し必要部分のみ再実行。07不足時は06追加（上限遵守）。
- 05がProbe・Cue両通過の確認候補集合を事前固定 → 02が新規独立確認文を生成し、学習/探索/Cueとの重複・品質を監査 → 03確認特徴量 → 04固定Probeで独立確認 → 05全候補BHと正式採択。確認未完了はBH・採択保留。Y/Probeを確認結果で選び直さない。
- MASTERが採択・Cue・モデル・解析計画・出力評価仕様・コードを凍結し本番許可 → 08固定入力/特徴量 → 09内部指標と10回答生成（固定入力共有）。11は10の原回答を評価。
- 12a〜fは09の保存結果から実行可能、12gは09/10/11、12hは対応する分析結果、12iは保存済み統計量・診断を使用。内部分析を11待ちで止めない。v5既存回答検証は本番回答と別run。
- 上記は実験の依存関係。開発は入力fixtureと契約を固定すれば並行可。実験の永続writerは単一、API枠・予算を共有。

## 論理入出力一覧
| ID | 入力 | 出力 |
|---|---|---|
| [01](agents/01.md) | なし（共通設定・固定モデル） | X候補順位、X/Y定義・別名・token数・dXY・Y候補順位、除外理由 |
| [02](agents/02.md) | 01の固定候補、確認時は05の確認候補集合・凍結Probe/Cue | 学習/探索/確認の承認済み文、スロット、全監査・除外・重複・追加生成履歴 |
| [03](agents/03.md) | 02の承認済みsplit、固定Qwen/tokenizer | 入力ID付き24×896 float32特徴量・トークン位置・revision・SHA・Release参照 |
| [04](agents/04.md) | 03の各split特徴量、02文ID、05確認凍結 | 層別scaler/係数、探索AUC/p、独立確認AUC/p、μ/σ・全層診断 |
| [05](agents/05.md) | 01順位、04探索結果、07 Cue合格、04独立確認結果 | 候補遷移・探索通過集合、確認前凍結manifest、全確認候補BH、正式採択集合 |
| [06](agents/06.md) | 04探索通過・05の現在の固定X/Y、07不足診断 | 初期140文（関連120/無関係20）、追加候補、生成ID・プロンプト・使用量 |
| [07](agents/07.md) | 06候補、02学習/探索文・03/04識別状態、固定MPNet | 品質・距離全件、固定五分位中心/境界、MILP/joint、24採択・監査・診断/不足理由 |
| [08](agents/08.md) | 05正式採択・07凍結Cue・04固定Probe・MASTER本番許可 | 50入力/Xの入力ID、全24層特徴量、条件文・tokenizer・revision・SHA |
| [09](agents/09.md) | 08入力・特徴量、04固定Probe/μσ、05採択X/Y表記 | 層別raw/z/参考probability、Logit Lens平均/合計margin・token別logP・通過フラグ |
| [10](agents/10.md) | 08固定入力manifest、05正式採択・MASTER本番許可 | 原回答・入力ID・反復ID・seed・生成設定・技術失敗記録 |
| [11](agents/11.md) | 10原回答、05概念辞書、07 Cue、v5検証計画 | 4指標、評価理由・版・cache対応、v5人手検証報告・欠損 |
| [12a](agents/12a.md) | 09内部指標、07距離・タイプ、05採択 | 概念別Spearman/Pearson・偏Spearman・回帰、集約・CI・分母 |
| [12b](agents/12b.md) | 09内部指標、07距離、05採択 | H1/H2固定効果・CI/p/Holm、適合診断・fallback |
| [12c](agents/12c.md) | 09両条件、07/08対応ID | Avoid−Neutral対応差、距離傾き差、CI・別Holm族 |
| [12d](agents/12d.md) | 09全層、04性能・通過フラグ、07距離 | 層別相関・傾き・AUC/通過数・共通集合 |
| [12e](agents/12e.md) | 09、05固定5カテゴリー、07距離 | カテゴリー別効果量分布・探索的比較、各分母 |
| [12f](agents/12f.md) | 09共通入力と両指標、04通過フラグ | 共通集合の相関・係数・符号一致/不一致 |
| [12g](agents/12g.md) | 09内部指標、10回答ID、11検証済み評価、07距離 | 言及/同定の二項モデル、妥当性分布・順序モデル候補、形式/欠損 |
| [12h](agents/12h.md) | 09・07・05、12a〜gの利用可能な保存結果 | 調整前後、L22/23、推定器、Lens合計/初回token、leave-one-out、影響診断 |
| [12i](agents/12i.md) | 05/07採択・距離診断、09、11、12a〜hの保存結果 | 図PNG/SVG、図データ、Markdown報告、再現メタデータ |

## 共通不変条件
run_id・protocol/schema/code SHA・model/tokenizer/embedding revision、候補/ペア/文/入力/回答/反復ID、条件、seed、件数、型、SHA-256をmanifestと照合。欠損・重複・未承認を検出し、既処理を再送・上書きしない。入力IDは概念×Cue（なし含む）×条件、回答IDは入力×反復。内部測定は入力単位、回答5反復は別。Phase 1–2は24h準備目標、Phase 3–4は別。

## 物理契約の確定欄（MASTERのみ）
| 契約 | 状態 | 実装・schema版 |
|---|---|---|
| 新run config/manifest | 暫定実装・未検証 | main_experiment/config_v0100、manifest schema 1 + protocol 0.100 / contract_version phase1-v0.1。PR #2 |
| 01候補・05状態遷移 | 01暫定、05未実装 | manifest chunks x-fixed / rank-{x_id} → data.json（x, y_candidates）、固定ID cNN-NN、pair_id cNN-NN-NN。予備XのY生成は未実装 |
| 02文・品質/重複監査 | 探索暫定・未検証 | manifest chunks probe-approved-explore-{pair_id} → data.json / probe_texts.csv。96文、slot_id・id・pair_id・split・label・style・text・quality_status。03以降正式契約未確定 |
| 03特徴量・04 Probe/独立確認 | 未確定 | |
| 06/07 Cue・凍結集合 | 未確定 | |
| 08入力・09内部指標・10原回答 | 未確定 | |
| 11採点・12分析・図表 | 未確定 | |
| API/保存/進捗 | 暫定・未検証 | 既存Batch scheduler、GitHub直接保存（github-checkpoint-v1）または旧SQLite/native Git、v0100独立progress.md。Background・全工程契約未実装 |

## 2026-12-10 後任MASTER契約整理（設計案・未凍結）
生成系はローカルSQLite/native Git、GPU系はColab/GitHub Release + Git manifest。既存 phase1-v0.1 / manifest schema 1 を保持。Background暫定実装済み、実環境未検証。03→04は既存 hidden.npz を基礎に features float32 (N,24,896)、文ID、pair_id、split、token位置、revision、最大128入力/チャンク、SHA-256・件数・順序照合。04→05/09は probe.npz と層別診断JSONを基礎とする。独立確認は凍結後かつ再fit禁止。物理パス・全必須型・後続run移行は未確定で、本番利用禁止。親run、入力コミット/manifest hash、工程コードSHAを別記する案を検討し、既存固定SHAを変更しない。
