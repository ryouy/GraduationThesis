# Phase 1｜01・02 正式データの準備

**01・02は正式run `v0100-bg-main-001` にて完了。** 02は研究者による全件採用の早期終了で、生成3,746文から固定スロット3,648文を03の入力としました。品質評価や除外は後続工程の対象です。

| 工程 | 実際の入口 | 状態 |
|---|---|---|
| 01 X/Y概念候補・順位 | [`01_concept_candidates_v0100_production.ipynb`](01_concept_candidates_v0100_production.ipynb) | 完了 |
| 02 Probe文章生成・採用 | [`02_probe_text_generation_v0100_production.ipynb`](02_probe_text_generation_v0100_production.ipynb) | 完了 |

[02終了記録](../../runs/v0100-bg-main-001/PHASE02_CLOSURE.md) ｜ [02〜05の実績・再現ガイド](../../COMPLETED_RUNS_02_05.md)

`01_concept_candidates.ipynb`、`02_probe_text_generation.ipynb`、`*_v0100.ipynb`、`*_local.ipynb`は過去版・開発版であり、**現在の正式runの再実行入口ではありません**。監査可能性と旧runの参照を維持するため保管しています。

保存データは`../../runs/v0100-bg-main-001/`のmanifestとcheckpoints。個別のAPI応答・人手監査・固定順位・文章IDを削除しないでください。
