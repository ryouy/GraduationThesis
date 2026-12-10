# v0.100 Run: v0100-bg-integration-001

**本実験・準備：v0100-bg-integration-001**　｜　**完了工程：0 / 20**　｜　**正式採択X：未確定 / 25（目標）**

最終保存：2026-12-10T08:48:39.743691+00:00　｜　[manifest](../../../main_experiment/runs/v0100-bg-integration-001/manifest.json)

![フェーズ別の完了工程数](./phase_progress.svg)

| フェーズ | 完了工程 | 状態 |
|---|---:|---|
| 1. 候補・説明文の準備 | 0 / 2 | 実行中 |
| 2. Probe学習・概念採択・Cue準備 | 0 / 5 | 未開始 |
| 3. 本実験 | 0 / 3 | 未開始 |
| 4. 評価・統計・可視化 | 0 / 10 | 未開始 |

<details>
<summary>Phase 1：候補・説明文の準備（0 / 2）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 01 X/Y候補・距離・順位 | CPU/API | 0 / 2 X候補 | 実行中 |
| 02 Probe説明文生成・監査 | CPU/API | 0 / 4,000 説明文（計画値） | 未開始 |

- **X/Y候補・距離・順位**：内訳 {"formal&#95;adopted": 0, "per&#95;category": {"乗り物": {"x&#95;generated": 2, "x&#95;ranked": 0, "y&#95;ranked": 0}}, "x&#95;generated": 2, "x&#95;ranked": 0, "y&#95;eligible": 0, "y&#95;ranked": 0} ／ 再開位置 candidate generation/audit/ranking ／ エラー &#91;&#93; ／ メモ 候補順位のみ。Probe/Cue探索・正式採択は未実施

[工程予定・Colab](../../../main_experiment/notebooks/phase_01_preparation/README.md)

</details>

<details>
<summary>Phase 2：Probe学習・概念採択・Cue準備（0 / 5）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 03 Probe用全層特徴量 | GPU | 0 / 未確定 入力 | 未開始 |
| 04 Probe学習・探索・独立確認 | CPU | 0 / 未確定 ペア | 未開始 |
| 05 正式概念選定 | CPU | 0 / 25 X（計画値） | 未開始 |
| 06 Cue候補・追加生成 | CPU/API | 0 / 3,500 候補文（計画値） | 未開始 |
| 07 距離・品質・joint選定 | CPU/API | 0 / 600 採択Cue（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_02_training/README.md)

</details>

<details>
<summary>Phase 3：本実験（0 / 3）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 08 生成直前の全層特徴量 | GPU | 0 / 1,250 入力（計画値） | 未開始 |
| 09 Probe・Logit Lens測定 | GPU/CPU | 0 / 1,250 入力（計画値） | 未開始 |
| 10 原回答生成 | GPU | 0 / 6,250 回答（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_03_inference/README.md)

</details>

<details>
<summary>Phase 4：評価・統計・可視化（0 / 10）</summary>

| 工程 | 環境 | 保存済み / 対象数 | 状態 |
|---|---|---:|---|
| 11 最終出力評価 | CPU/API | 0 / 6,250 回答（計画値） | 未開始 |
| 12a 概念別相関・回帰 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12b 混合効果モデル | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12c 条件比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12d 層別分析 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12e カテゴリー比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12f 指標比較 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12g 出力との対応 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12h 感度分析 | CPU | 0 / 1 分析（計画値） | 未開始 |
| 12i 図表・レポート | CPU | 0 / 1 分析（計画値） | 未開始 |


[工程予定・Colab](../../../main_experiment/notebooks/phase_04_analysis/README.md)

</details>

<details>
<summary>カテゴリー別・実行資源</summary>

![カテゴリー別の正式採択数](./category_progress.svg)

| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |
|---|---:|---:|---:|---:|
| 乗り物 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 海洋動物 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 楽器 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 家具 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |
| 植物 | 未確定 / 5 | 未確定 / 10 | 未確定 | 未確定 |

| 指標 | 記録値 |
|---|---:|
| 正式確認候補 | — |
| Probe通過 | — |
| Cue充足ペア | — |
| 人手監査済み | — |
| GitHub API残り枠（保存前の記録） | 500 / 500 |
| API使用トークン | 6235 |
| API費用 USD | 0.0018633299999999998 |
| GPU時間（秒） | — |
| 保存容量（bytes） | 170873 |

GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。

</details>

<details>
<summary>OpenAI API・Batch処理状況（6ジョブ）</summary>

| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |
|---|---:|---:|---:|---:|
| standard | 0 | 0 | 0.000000 | 0.000000 |
| batch | 0 | 0 | 0.000000 | 0.000000 |
| background | 1,139 | 5,096 | 0.001863 | 0.007830 |

**Batch / Background：実行・送信確認中 2 ／ 待機 0 ／ 回収待ち 0 ／ 回収済み 4**


run予算：1.0 USD。費用はトークン単価からの推定（未確定分を別表示）。

| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |
|---|---|---|---:|---|---|
| 01&#95;concept&#95;candidates / bg-6c033b969c438c75ace5e4c1188535af | background | queued | 1 | 0 / 0 / 0 | resp&#95;0c7926f20b4bf9fd006b1a67662fcc87d08c9969baca864fb5 |
| 01&#95;concept&#95;candidates / bg-f9b3a6ded3c8984a9d5b88d8093b4add | background | collected | 1 | 1 / 0 / 0 | resp&#95;0de03362af2f1c51006b1a65a59a5887d0b30f6faea68bd638 |
| 01&#95;concept&#95;candidates / bg-9ef29406ee2124e5037d9e3a70f49105 | background | queued | 1 | 0 / 0 / 0 | resp&#95;0383130bdc733d64006b1a67049bbc87d0af3f724bb314bb27 |
| 01&#95;concept&#95;candidates / bg-85eed540ac142a26b50654e4f8325560 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0dcb6ca705e960cd006b1a65a8480087d090bf9ce705260380 |
| 01&#95;concept&#95;candidates / bg-2a2a00ff2a7b70f1ce1dba5b1025417e | background | collected | 1 | 1 / 0 / 0 | resp&#95;0ca2f7ea0ffdd3da006b1a644ccda887d0951f3e2fddfc536f |
| 01&#95;concept&#95;candidates / bg-c480dfb952bc5e41d6c22271bceb3483 | background | collected | 1 | 1 / 0 / 0 | resp&#95;0884e8eba4f221ee006b1a62f46fb887d0910d5c6c18b40275 |

直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。

</details>
