# Main Experiment v0.100

研究プロトコル：[v1.1](../docs/main_experiment_protocol_v1_0.md)

## まず見る資料

1. [02〜05の実績・再現・固定コミット](COMPLETED_RUNS_02_05.md)
2. [現在使うNotebook一覧](notebooks/README.md)
3. [06・06.5・07の保存済み成果と未完了監査](notebooks/phase_02_training/README.md)
4. [08〜10本実験の準備状況](notebooks/phase_03_inference/README.md)
5. [01・02の技術・復旧手順](V0100_START.md)
6. [run一覧と保存記録](runs/README.md)

## データの区分

`runs/v0100-bg-main-001/`は01・02の正式元データ。03・04・05はそれぞれ独立runに保存済みです。06で5,320候補、06.5で1,140候補、07で38ペア×24文の**暫定数値選定**が別runに保存されています。07の監査と最終採択は未完了です。GitHub ReleasesのNPZ、元の監査ログ・APIジョブ・失敗／復旧記録は研究の証跡として保持してください。

古い`config/`や旧実験コード、試作Notebook、`experiments/`、`archive/`は現行の実行入口ではありませんが、再現性を損なわないよう削除していません。
