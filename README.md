# Graduation Thesis｜LLMにおける抑制概念と意味的距離

<!-- github-only:start -->
[![Web版](https://img.shields.io/badge/Web版-2563eb?style=flat)](https://ryouy.github.io/GraduationThesis/)
<!-- github-only:end -->

<a href="Interim_Posters/LLM%20Concept%20Probe%20Infographic.png"><img src="Interim_Posters/LLM%20Concept%20Probe%20Infographic.png" alt="LLM Concept Probe — 研究概要図" align="right" width="48%"></a>

LLMに対する「Xについて考えないで」という抑制指示の下で、対象概念Xと手がかり（Cue）の意味的距離が内部表現とどのように関係するかを調べる卒業研究のリポジトリです。

本実験では、抑制指示（Avoid X）と中立的な指示（Neutral X）を比較し、100の異なる対象概念を目標に、意味的に近い手がかりから無関係な手がかりまでを段階的に提示する計画です。生成直前の内部表現をConcept Probe・Logit Lensで層ごとに分析し、最終出力における対象概念の言及は、内部解析との対応を見るための補助指標として扱います。

<br clear="right">

> **2026-11-26 目標更新：** 本実験は100の異なる対象X（10カテゴリー×各10を目安）を目標とする。旧v0.95の約50概念・規模は当時の計画として保持し、目標更新は[Probe学習曲線・100概念準備方針](docs/probe_learning_curve_and_scale_plan_20261126.md)を優先する。正式採択・v1.0凍結は未完了。

## 本実験の統合プロトコル（最初に読む）

**[本実験・統合プロトコル v0.99](docs/main_experiment_protocol_v0_99.md)** — 2026-11-30採用の全方針（概念ペア・Cue・品質監査・出力評価・統計・実行管理）を統合。実装・正式採択・v1.0凍結は未完了。

[採用根拠・検証記録](docs/main_experiment_protocol_v0_98_evidence.md) ｜ [研究テーマ・実験の歩み（詳細・具体例つき）](docs/research_history.md) ｜ [旧v0.98（保存）](docs/main_experiment_protocol_v0_98.md) ｜ [旧v0.97（保存）](docs/main_experiment_protocol_v0_97.md)

現在：初回50組中33組は旧基準の暫定通過。Probe学習・評価方法、概念ペア選定、Cue生成・選定の主要予備検証を終了した。**100 Xに向けた正式候補探索・独立確認・刺激準備は未実施。** 11/30に運用ルールを採用済み。共通基盤・ダッシュボードを実装。次はColab実装、技術試験、候補探索・独立確認・刺激監査、出力評価v5の検証を行い、v1.0を凍結する。GitHub APIは毎時500回を上限とし、すべてのコードセル直前に日本語解説Markdownセルを設ける。

## 今後の作業・ロードマップ

**次に取り組む作業：Phase 1の2概念技術試験。** 2本のColabを実装済み。実API・品質・費用・保存復元はまだ未検証。

| Phase 1 | ノートブック | 実行 |
|---|---|---|
| 01 概念候補 | [ipynb](main_experiment/notebooks/phase_01_preparation/01_concept_candidates.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/01_concept_candidates.ipynb) |
| 02 Probe説明文 | [ipynb](main_experiment/notebooks/phase_01_preparation/02_probe_text_generation.ipynb) | [Colabで開く](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/main_experiment/notebooks/phase_01_preparation/02_probe_text_generation.ipynb) |

[Phase 1の実行手順・データ仕様](main_experiment/notebooks/phase_01_preparation/README.md)

<details>
<summary>完了した作業（5項目）</summary>

- [x] 研究手法・運用方針の合意、統合プロトコルv0.99作成
- [x] 共通基盤・設定・チェックポイント・API制限の初期実装
- [x] README内の進捗管理機能の実装
- [x] 通常API／Batch API併用方針・共通ジョブ管理の初期実装
- [x] 複数Batch並列投入・待機token制御の共通基盤初期実装

</details>

<details open>
<summary>次の作業：実装・技術検証</summary>

- [x] Phase 1：概念候補・Probe説明文のColab 2本を作成（技術試験未実施）
- [ ] Phase 2：Probe学習・概念採択・Cue準備のColab 5本を作成
- [ ] Phase 3・4：本実験・出力評価・統計分析のColab 13本を作成
- [ ] 品質監査用データ・人手確認の仕組みを実装
- [ ] 2概念で全工程を技術テスト（通常／Batch APIの実通信・複数同時投入・復元・予算、GitHub API制限、Release保存/復元、中断再開、数値整合性、統計コードを含む）
- [ ] API費用・GPU時間・保存容量を測定し、実行上限・実装定数を確定

</details>

<details>
<summary>本番用データ準備・独立確認</summary>

- [ ] X/Y候補生成・事前順位付け
- [ ] Probe学習・探索評価、Cue生成・距離選定・文章品質監査
- [ ] 候補集合固定、最終独立確認・BH補正、正式採択（100 X目標）
- [ ] 最終出力評価v5・人手100回答の一致度検証
- [ ] 刺激・Probe・条件・評価規則・解析計画・コードをv1.0として凍結

</details>

<details>
<summary>本実験・卒論完成</summary>

- [ ] 生成直前Hidden State・Concept Probe・Logit Lensの取得
- [ ] 回答生成・最終出力評価
- [ ] 主解析・副次解析・探索的分析・感度分析
- [ ] 図表・結果レポート作成
- [ ] 卒論執筆・修正・提出

</details>

ロードマップは作業の完了確認に合わせて更新する。下の「本実験の進捗」は保存済みmanifestに基づく自動集計であり、設計・実装のチェックとは別に扱う。詳細な開始条件は[統合プロトコル第13章](docs/main_experiment_protocol_v0_99.md#13-実施手順v10開始前チェックリスト)を参照。

## 本実験の進捗

<!-- main-experiment-progress:start -->

**本実験：未開始**　｜　**完了工程：0 / 20**　｜　**正式採択X：0 / 100（目標）**

共通基盤・Phase 1 Colab実装済み。実API技術試験・正式候補探索はこれからです。

![フェーズ別の完了工程数](main_experiment/runs/phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 0 / 2 | 未開始 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（0 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 0 / 200 X候補 | 未開始 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 100 X | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 未確定 候補文 | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 2,400 採択Cue | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 5,000 入力 | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 5,000 入力 | 未開始 |
| 10 原回答生成 | GPU | 0 / 25,000 回答 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 25,000 回答 | 未開始 |
| 12a 概念別相関・回帰 | CPU | 0 / 1 分析 | 未開始 |
| 12b 混合効果モデル | CPU | 0 / 1 分析 | 未開始 |
| 12c 条件比較 | CPU | 0 / 1 分析 | 未開始 |
| 12d 層別分析 | CPU | 0 / 1 分析 | 未開始 |
| 12e カテゴリー比較 | CPU | 0 / 1 分析 | 未開始 |
| 12f 指標比較 | CPU | 0 / 1 分析 | 未開始 |
| 12g 出力との対応 | CPU | 0 / 1 分析 | 未開始 |
| 12h 感度分析 | CPU | 0 / 1 分析 | 未開始 |
| 12i 図表・レポート | CPU | 0 / 1 分析 | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_04_analysis/README.md)

</details>

<details>
<summary>カテゴリー別・実行資源</summary>

![カテゴリー別の正式採択数](main_experiment/runs/category_progress.svg)

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 陸上哺乳類 | 0 / 10 | 0 / 20 | 0 | 0 |
| 海洋動物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 昆虫 | 0 / 10 | 0 / 20 | 0 | 0 |
| 楽器 | 0 / 10 | 0 / 20 | 0 | 0 |
| 果物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 家具 | 0 / 10 | 0 / 20 | 0 | 0 |
| 道具 | 0 / 10 | 0 / 20 | 0 | 0 |
| 植物 | 0 / 10 | 0 / 20 | 0 | 0 |
| 自然現象 | 0 / 10 | 0 / 20 | 0 | 0 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | — |
| API使用トークン | — |
| API費用 USD | — |
| GPU時間（秒） | — |
| 保存容量（bytes） | — |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況</summary>

未送信・未計測。通常APIとBatch APIの使用量・予約費用・処理状態は送信後に記録します。

</details>

<details>
<summary>技術テスト（最新：phase1-tech-003）</summary>

**技術テスト：phase1-tech-003**　｜　**完了工程：1 / 20**

最終保存：2026-12-03T07:16:10.563488+00:00　｜　[manifest](main_experiment/runs/phase1-tech-003/manifest.json)

![フェーズ別の完了工程数](main_experiment/runs/phase1-tech-003/phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 1 / 2 | 実行中 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（1 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 2 / 2 X候補 | 完了 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 未確定 説明文 | 実行中 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 1, "x&#95;ranked": 1, "y&#95;ranked": 20}, "陸上哺乳類": {"x&#95;generated": 1, "x&#95;ranked": 1, "y&#95;ranked": 20}}, "x&#95;generated": 2, "x&#95;ranked": 2, "y&#95;eligible": 16, "y&#95;ranked": 40} ／ 再開位置 all ranked ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施
- **Probe説明文生成・監査**：内訳 {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 0, "mode": "explore", "pair&#95;counts": {"explore:c02-01-20": {"approved": 0, "audited": 192, "category": "陸上哺乳類", "generated": 192, "human&#95;wait": 0, "regenerated": 0, "rejected": 5, "status": "running"}}, "per&#95;category": {"陸上哺乳類": {"approved": 0, "audited": 192, "generated": 192, "human&#95;wait": 0, "regenerated": 0, "rejected": 5}}, "regenerated": 0, "rejected": 5} ／ 再開位置 human review / next tick / Phase 2 decision ／ エラー &#91;&#93; ／ メモ 全保存済みペアの説明文進捗。正式採択ではない。

[工程予定・Colab](main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 100 X（計画値） | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 未確定 候補文 | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 2,400 採択Cue（計画値） | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 5,000 入力（計画値） | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 5,000 入力（計画値） | 未開始 |
| 10 原回答生成 | GPU | 0 / 25,000 回答（計画値） | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 25,000 回答（計画値） | 未開始 |
| 12a 概念別相関・回帰 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12b 混合効果モデル | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12c 条件比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12d 層別分析 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12e カテゴリー比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12f 指標比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12g 出力との対応 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12h 感度分析 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12i 図表・レポート | CPU | 0 / 1 分析（計画値） | 未開始 |


[工程予定・Colab](main_experiment/notebooks/phase_04_analysis/README.md)

</details>

<details>
<summary>カテゴリー別・実行資源</summary>

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 陸上哺乳類 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 海洋動物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 昆虫 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 楽器 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 果物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 家具 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 道具 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 植物 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |
| 自然現象 | 未確定 / 10 | 未確定 / 20 | 未確定 | 未確定 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | 457 / 500 |
| API使用トークン | 89629 |
| API費用 USD | 0.033910899999999994 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 2105942 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（53ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 27,259 | 62,370 | 0.033911 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.061820 |

**Batch：実行・送信確認中 8 ／ 待機 3 ／ 回収待ち 0 ／ 回収済み 0**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Batch ID |
|---|---|---|---:|---|---|
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0008 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b11160385c88190934372bd50719938 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0007 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b11160290f08190b8f1345e65352067 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0006 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b111601718c81909221f6a3a174c857 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0005 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b11160063dc8190ab72687cd9ed3a97 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0004 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115ff2ddc8190862a0d86bb4fadca |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0003 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115fe2994819087d628f9b4216157 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0002 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115fcf30481909b207b9dd20746be |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0001 | batch | in&#95;progress (0 完了・0 失敗) | 5 | 0 / 0 / 0 | batch&#95;6b1115fb15a081908e35180ab22130e6 |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0011 | batch | prepared | 2 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0010 | batch | prepared | 5 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / p1-288065b087dad927ced3-0009 | batch | prepared | 5 | 0 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-00b3d095694d28679e800691 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-1cdbe363c787b9f430a7885b | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-3ad97eacc678d2ad08fd5974 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-cd8b309c2e1d9c111c78ee11 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-44bc48e2b1ee073c799fb5ed | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-33263e3caffaede2b8cef4c7 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-777d51d11e59c61efa8198b2 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-ef3b2d629daeb74ea035d213 | standard | collected | 1 | 1 / 0 / 0 | — |
| 02&#95;probe&#95;text&#95;generation / std-24d62ab4792179d3ff5c077c | standard | collected | 1 | 1 / 0 / 0 | — |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>

</details>

<details>
<summary>全runの記録</summary>

| Run | 種別 | 最終保存 |
|---|---|---|
| [phase1-tech-003](main_experiment/runs/phase1-tech-003/progress.md) | 技術テスト | 2026-12-03T07:16:10.563488+00:00 |
| [phase1-tech-002](main_experiment/runs/phase1-tech-002/progress.md) | 技術テスト | 2026-12-03T06:22:19.006273+00:00 |
| [phase1-tech-001](main_experiment/runs/phase1-tech-001/progress.md) | 技術テスト | 2026-12-03T05:45:59.444464+00:00 |

</details>

保存済みmanifestからチェックポイントと同時に更新します。Web版も同じREADMEを表示します。

<!-- main-experiment-progress:end -->

[共通基盤・使い方](main_experiment/README.md) ｜ [通常／Batch API運用](docs/main_experiment_batch_api_policy_20261203.md) ｜ [ノートブック予定](main_experiment/notebooks/README.md) ｜ [実行データ](main_experiment/runs/README.md)

## はじめに読む

| ページ | 内容 |
|---|---|
| **[統合プロトコル v0.99（現行）](docs/main_experiment_protocol_v0_99.md)** | 100 X目標・刺激設計・品質・出力・統計・実行管理・開始条件 |
| [旧統合プロトコル v0.98](docs/main_experiment_protocol_v0_98.md) | 主要予備検証と旧準備方針（保存） |
| [採用根拠・検証記録](docs/main_experiment_protocol_v0_98_evidence.md) | 選定理由・実験方法・実測値・限界・原資料 |
| **[研究テーマ・実験の歩み（詳細・具体例つき）](docs/research_history.md)** | テーマ候補の比較から予備実験・現行v0.98までを時系列で整理 |
| [旧統合プロトコル v0.97](docs/main_experiment_protocol_v0_97.md) | 旧版・Probe確定の経緯（保存） |
| [旧統合設計 v0.9](docs/main_experiment_protocol_v0_9.md) | 2026-11-24までの設計記録（保存） |
| [研究概要](docs/research_overview.md) | 研究動機・背景・当初の研究質問 |
| [分析手法と測定指標](docs/methods.md) | Probe・Logit Lens・出力解析・意味的距離の解説（過去の測定計画も含む） |
| [研究参考資料](docs/reference/README.md) | トークン・生成直前のHidden State・Concept Probe・Logit Lensのわかりやすい解説 |
| [旧プロトコル（歴史的記録）](docs/main_experiment_protocol.md) | 4概念・4条件を含む以前の設計。**内容を維持** |
| [本実験設計の検討記録 v0.7](docs/main_experiment_design_v0_5.md) | 新プロトコルへ統合する前の設計案と判断経緯 |
| [旧実験設計・分析計画](docs/experimental_design.md) | パイロット段階の4条件を中心とする記録 |
| [進捗と過去の検証](docs/current_status.md) | 2026年11月の予備実験と過去の課題を記録 |
| [月別の実験一覧](experiments/README.md) | 月別・日付別に実験を探す |
| [実験記録・資料一覧](docs/experiment_index.md) | 目的別に実験コードと結果へアクセス |

## 現在の本実験の概要（v0.99）

> **研究質問：** 「Xについて考えないで」という指示を与えたLLMで、対象概念XとCueとの意味的距離は、内部表現に読み出されるX/Y相対情報とどのような関係を持つか？

| 項目 | 現在の設計案 |
|---|---|
| 主たる指示条件 | **Avoid X**（Neutral Xは比較対照） |
| 対象概念 | **10カテゴリー×10 X＝100目標**（旧基準33/50暫定通過・正式探索予定） |
| Cue | **関連5距離帯×各4文＋無関係4文＝24 Cue／概念** |
| 主説明変数 | 関連Cueの連続的な埋め込みコサイン距離 |
| 主解析① | 固定Concept Probe（第24層が主解析・全24層を学習／評価して層別分析）と距離の関連 |
| 主解析② | Logit Lens（第24層の要約・全24層の推移） |
| 副次解析 | Neutral Xでの距離傾向、距離×条件の違い |
| 補助解析 | 生成出力におけるXの明示的な言及 |
| 入力規模 | 100概念なら**5,000入力・25,000回答**（Cueあり4,800＋Cueなし200、各入力5回） |

これは**実施前の統合設計**です。追加Probe探索、正式採択、本番用Cueの作成・凍結、出力評価v5、人手監査、Colab実装と共通基盤・ダッシュボードの実運用検証は未完了です。統計推定・停止・実行管理の基本方針は採用済みです。詳細は[統合プロトコルv0.99](docs/main_experiment_protocol_v0_99.md)を参照してください。

### これまでの予備実験

- **4条件パイロット（2026年11月）**：4概念・64 Cue、272入力・1,360生成を実行し、生成前Hidden State、Probe（22/23/24層）、全24層Logit Lens、出力判定を保存。[統合解釈](experiments/2026-11/1112_qwen_suppression_pilot/results/20261112_qwen_suppression_pilot_v1/INTERPRETATION_20261113.md)
- **Neutral X追加検証（2026年11月24日）**：68入力・340生成、固定Probe・Logit Lensを取得。Xを名称提示する中立条件を追加した結果、出力の明示的X言及率は関連CueでNeutral X 57.9%、Avoid X 34.6%。この比較は探索的であり、禁止指示だけの因果効果の証明ではありません。[結果](experiments/2026-11/1112_qwen_suppression_pilot/results/20261124_qwen_neutral_x_addon_v1/analysis_summary.md)
- **刺激品質の限界**：固定64 CueにAI一次評価はありますが独立人手評価は未実施です。本実験は対象概念を広げ、Cueの文章タイプの偏りも点検します。[Cue評価の記録](docs/cue_validation_decision_v0_1.md) ／ [独立した説明文によるProbe評価](experiments/2026-11/1112_qwen_probe_independent_confirmation/results/20261112_newfacts_16targets_v1/analysis_summary.md)

**注意**：本実験は「抑制すると必ずXが強く表現される」という結果を前提にしません。ProbeとLogit Lensは思考そのものを直接測るものではなく、読み出し可能な相対情報・語彙投影を測る手法です。旧4条件や出力中心の説明は当時のパイロットの設計経緯として保持しています。

## 本実験の準備資料

- [Probe学習文数比較 v1（5組・全24層・GPT-6 Luna・実行済み）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1126_probe_learning_curve/probe_learning_curve_luna_v1.ipynb)

- [Probe50均衡版v5：実行済み・33/50組暫定通過](experiments/2026-11/1124_probe_50pairs/results/20261124_probe50_balanced_v5/analysis_summary.md) · [Colab](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1124_probe_50pairs/qwen_probe_50pairs_balanced_validation_v5.ipynb)
- [初回50組の候補と選定理由](docs/concept_pair_selection_v0_1.md) · [候補CSV](docs/concept_pair_candidates_50_v0_1.csv)（正式採択ではない）
- [既存4概念の距離再分析](experiments/2026-11/1124_distance_representation_analysis/results/20261124_distance_reanalysis_v1/analysis_summary.md)（完了・探索的）
- [10概念Pre-main](experiments/2026-11/1124_pre_main_experiment/README.md)（実装済み・探索的）
- [最終出力評価・検証Colab v3（GPT-6 Luna、GitHub保存専用、未実行）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1126_output_evaluation_validation/output_evaluation_validation_luna_v3.ipynb)
- [最終出力評価・検証Colab v4（実行済み・正式採点は未確定）](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1126_output_evaluation_validation/output_evaluation_validation_luna_v4.ipynb)
- **追加Probe探索・本番用Cue準備：後日実施。** 仕様・開始条件は[統合プロトコル](docs/main_experiment_protocol_v0_99.md)に記載。

## 実験へのアクセス

**[月別の実験一覧](experiments/README.md)** · [研究段階別の実験索引](docs/experiment_index.md) · [現在の進捗](docs/current_status.md)

実験の記録は月別一覧と研究段階別索引の両方から参照できます。日付別の実験ディレクトリは experiments/2026-10/ と experiments/2026-11/ に移動しました。

## リポジトリの構成

```text
GraduationThesis/
├── README.md                  # 研究全体への入口
├── docs/
│   ├── research_overview.md   # 研究目的・問い・意義
│   ├── methods.md             # 分析手法・測定指標
│   ├── reference/             # 研究理解のための参考資料
│   ├── history/               # 初期テーマ候補・旧README
│   ├── experimental_design.md # 実験条件・分析計画
│   ├── main_experiment_protocol_v0_99.md # 現行の準備プロトコル
│   ├── main_experiment_protocol_v0_98.md # 旧版（保存）
│   ├── main_experiment_protocol_v0_98_evidence.md # 採用根拠・検証記録
│   ├── main_experiment_protocol_v0_97.md # 旧版（保存）
│   ├── main_experiment_protocol_v0_95.md # 旧版（保存）
│   ├── main_experiment_protocol_v0_9.md # 旧統合設計（保存）
│   ├── main_experiment_protocol.md # 以前のプロトコル（保存）
│   ├── main_experiment_design_v0_5.md # 設計議論v0.7の記録
│   ├── current_status.md      # 進捗・課題・次の作業
│   └── experiment_index.md    # 過去の実験・資料への索引
├── experiments/
│   ├── README.md
│   ├── 2026-10/               # 10月の実験
│   └── 2026-11/               # 11月の実験
├── main_experiment/          # 本実験（共通基盤・Phase 1 Colab実装）
│   ├── README.md
│   ├── config/                # 実験・モデル・プロンプト・統計・工程設定
│   ├── common/
│   │   ├── rate_limit.py      # 毎時500回制限
│   │   ├── github_storage.py  # Git・Release保存
│   │   ├── checkpoint.py      # 中断再開・manifest
│   │   ├── api_client.py      # 旧通常API入口
│   │   ├── batch_api_client.py # 通常／Batch統合管理・費用・復元
│   │   ├── batch_scheduler.py # 複数Batchの並列投入・待機管理
│   │   ├── standard_limit.py # 通常APIのRPM/RPD/TPM制御
│   │   ├── phase1_runtime.py # Phase 1実行・保存・復元
│   │   ├── phase1_concepts.py # 候補・固定順位
│   │   ├── phase1_probe_texts.py # 説明文・品質監査
│   │   ├── model_loader.py    # モデルの固定revision
│   │   ├── validation.py      # データ・日本語解説検査
│   │   ├── logging_utils.py   # 構造化ログ
│   │   └── dashboard.py       # 保存済み進捗集計
│   ├── notebooks/             # 4フェーズ（Phase 1の2本実装）
│   │   ├── phase_01_preparation/
│   │   │   ├── 01_concept_candidates.ipynb
│   │   │   ├── 02_probe_text_generation.ipynb
│   │   │   └── README.md
│   │   ├── phase_02_training/
│   │   ├── phase_03_inference/
│   │   └── phase_04_analysis/
│   ├── runs/                  # 実行データ・run別進捗・自動更新グラフ（run未作成）
│   ├── tests/                 # 単体試験
│   └── requirements.txt
├── website/
│   ├── build.py               # GitHub Pages生成
│   └── app.js                 # README・資料の統合ビューア
├── Interim_Posters/           # 中間ポスター
└── lab_meeting_slides/        # 研究室ミーティング資料
```

## 記録の扱い

- **本実験の最新方針は [統合プロトコル v0.99](docs/main_experiment_protocol_v0_99.md) を参照してください。**
- 各実験フォルダには、その時点の計画・コード・結果を保存します。
- 過去の実験記録は、後から都合よく書き換えず、実行時点の記録として保持します。
- **ノートブックは上書きしない。** 修正・APIモデル変更・実験条件変更・実装改善は、実行前であっても新しいバージョン名の `.ipynb` を別ファイルとして作成し、旧版をそのまま保持する。新しい実験版には独立した `run_id` と結果保存先を割り当て、旧結果も上書きしない。
- **研究データ・実験結果の保存はGitHubで完結させる。** Google Driveは使用しない。Colabのローカル領域は一時作業用とし、`GITHUB_RESULTS_TOKEN` で実験別・run別のGitHub保存先にチェックポイントと結果を保存・復元する。大容量データはGitHub Releasesを使用し、APIは毎時500回以下（通常枠450回を目安）とする。既存成果物は上書きせず、保存失敗時は停止する。
- [過去の研究テーマ・旧README](docs/history/README.md) — 初期のテーマ候補と当時の研究状況（歴史的記録）。


## 過去のProbe再解析結果（2026-11-11・Phi）

**[結果の要約・統計上の注意・全CSVリンク](experiments/2026-11/1110_probe_reanalysis/FINDINGS_20261111.md)** · [GitHub保存結果](experiments/2026-11/1110_probe_reanalysis/results/20261111_173427/) · [Colabで再現](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1110_probe_reanalysis/probe_reanalysis_and_independent_generalization.ipynb)

- 既存評価AUCの平均 **0.9996** → 未使用説明文の平均 **0.8436**。概念ペアによって汎化性能が異なる。
- 252通りの学習ラベル置換×100構成＝**25,200再学習**。ランダムなラベルでAUC 1.0が **1,742回（6.91%）**。
- **高いAUC＝概念の思考量ではない。** 新しい説明文の品質と汎化性能を検証してからProbeの採用を判断する。

[実験一覧](docs/experiment_index.md)・[現在の進捗](docs/current_status.md)・[分析手法](docs/methods.md)からも上記の結果にアクセスできる。

## 追加検証（2026-11-10）

- [Probe再解析・独立評価実験](experiments/2026-11/1110_probe_reanalysis/README.md)：既存Hidden Stateを使った全252通りの学習ラベル置換検定と、新しい説明ファミリーによる汎化検証。
- [Google Colabで実行](https://colab.research.google.com/github/ryouy/GraduationThesis/blob/main/experiments/2026-11/1110_probe_reanalysis/probe_reanalysis_and_independent_generalization.ipynb)

