# 05探索：Cue生成へ引き継いだ概念ペア38件

**状態：05前半のProbe探索通過。正式採択ではありません。** 06のCue生成、07の品質・距離監査、05での凍結・独立確認・BH補正が未完了です。

- 正本：[`05-cue-targets-ee7d0c2f0ef16928971bac33/data.json`](https://github.com/ryouy/GraduationThesis/blob/ce3fc4f5fe3dd7735cc2ed2e710bda6aff0ce17d/main_experiment/runs/v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e/checkpoints/05-cue-targets-ee7d0c2f0ef16928971bac33/data.json)
- 05 run：`v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e`
- 05 commit：`ce3fc4f5fe3dd7735cc2ed2e710bda6aff0ce17d`
- 04 source：`v0100-cpu04-bdbbfea8e88e670c44643aaf` @ `5dfb2d16c1b6914d1a75d852de986c6e8d5ae883`
- 検証：`targets` 38件、`missing_probes` 0件、`formal_adopted` false。

## 全38ペア（X：対象概念／Y：比較概念）

| カテゴリ | Pair ID | 対象X | 比較Y |
|---|---|---|---|
| 乗り物 | `c01-01-20` | car | fuel |
| 乗り物 | `c01-02-18` | bus | ticket |
| 乗り物 | `c01-04-18` | bicycle | guitar |
| 乗り物 | `c01-05-10` | airplane | subway |
| 乗り物 | `c01-06-19` | truck | fuel |
| 乗り物 | `c01-07-09` | motorcycle | traffic light |
| 乗り物 | `c01-08-02` | boat | lake |
| 乗り物 | `c01-10-19` | ship | clock |
| 海洋動物 | `c02-01-04` | whale | manatee |
| 海洋動物 | `c02-04-17` | octopus | penguin |
| 海洋動物 | `c02-05-13` | seal | beaver |
| 海洋動物 | `c02-07-20` | sea turtle | lighthouse |
| 海洋動物 | `c02-08-20` | jellyfish | sail |
| 海洋動物 | `c02-10-19` | squid | submarine |
| 楽器 | `c03-01-19` | guitar | bicycle |
| 楽器 | `c03-02-19` | piano | doorbell |
| 楽器 | `c03-03-15` | drum | loudspeaker |
| 楽器 | `c03-04-14` | violin | conductor |
| 楽器 | `c03-05-18` | flute | drum |
| 楽器 | `c03-08-19` | cello | bicycle |
| 楽器 | `c03-09-08` | electronic keyboard | drum set |
| 楽器 | `c03-10-10` | bass guitar | drum kit |
| 家具 | `c04-01-20` | chair | river |
| 家具 | `c04-02-20` | table | cloud |
| 家具 | `c04-03-18` | bed | river |
| 家具 | `c04-04-14` | sofa | television |
| 家具 | `c04-05-20` | desk | calendar |
| 家具 | `c04-06-19` | cabinet | bicycle |
| 家具 | `c04-07-19` | dresser | bicycle |
| 家具 | `c04-08-20` | bookshelf | piano |
| 植物 | `c05-01-20` | plant | clock |
| 植物 | `c05-02-19` | tree | cloud |
| 植物 | `c05-03-08` | flower | bee |
| 植物 | `c05-04-16` | leaf | paper |
| 植物 | `c05-05-20` | grass | house |
| 植物 | `c05-06-20` | fruit | basket |
| 植物 | `c05-07-16` | seed | button |
| 植物 | `c05-08-19` | root | anchor |

## 採択ステータスの読み方

この表は**探索Probeの閾値を満たした候補**の一覧です。「38概念の最終採択」ではありません。対象Xと比較Yの選び方も固定済みであり、後から有利なペアへ差し替えないでください。

06の実装では、上記の固定commit／run／handoフchunkのJSONを読み込んで生成対象を確定してください。主解析の事前計画（5カテゴリ×5概念）は維持し、追加候補を利用する場合は探索・感度分析として別に報告してください。

[固定実験と実行Notebookの詳細](../../COMPLETED_RUNS_02_05.md)
