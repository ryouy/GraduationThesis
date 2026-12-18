# Main Experiment v0.100

研究プロトコル：[v1.1](../docs/main_experiment_protocol_v1_0.md)

## まず見る資料

1. [02〜05の実績・再現・固定コミット](COMPLETED_RUNS_02_05.md)
2. [現在使うNotebook一覧](notebooks/README.md)
3. [06・06.5・07の成果と研究者例外承認による07終了](notebooks/phase_02_training/README.md)
4. [08〜10本実験の準備状況](notebooks/phase_03_inference/README.md)
5. [01・02の技術・復旧手順](V0100_START.md)
6. [run一覧と保存記録](runs/README.md)

## データの区分

`runs/v0100-bg-main-001/`は01・02の正式元データ。03・04・05はそれぞれ独立runに保存済みです。06で5,320候補、06.5で1,140候補、07の暫定数値選定が別runに保存されています。2026-12-18、研究者は未実施の品質監査および仕様差異を明記して[912文を例外採択・07を正式終了](runs/v0100-cue07-override-freeze-20261218/PHASE07_CLOSURE.md)しました（監査合格ではありません）。05の最終独立確認・BH補正は未完了です。GitHub ReleasesのNPZ、元の監査ログ・APIジョブ・失敗／復旧記録は研究の証跡として保持してください。

古い`config/`や旧実験コード、試作Notebook、`experiments/`、`archive/`は現行の実行入口ではありませんが、再現性を損なわないよう削除していません。

## 09・10の実績（2026-12-18）

09は1,900入力のLogit Lens・探索Probe raw値を8チャンクに保存済み（manifest: `complete_lens_probe_exploratory_only`）。05独立確認・BH・正式Probeは未完了。10は1,900入力×5反復＝9,500回答を8チャンクに保存し、研究者が別Colabで全件展開・独立検証を実施しPASS（欠損・重複・想定外ID各0、SHA-256全8一致、各seed 1,900件、各条件4,750件、08入力属性・トークン数一致、GET 19回・書込み0）。生成契約の乱数方式は訂正記録に明記し既存成果物は維持。11の意味同定・Cue妥当性・人手評価は未実施、12は未実施。07監査免除・05後半未完了を引き継ぐ。09の圧縮データの独立全件検証は本更新では未実施。

[09 manifest](runs/v011-09-main-20261218/phase09/manifest.json)・[10 manifest](runs/v011-10-main-20261218/phase10/manifest.json)・[10独立検証](runs/v011-10-main-20261218/phase10/independent_verification.json)・[生成契約訂正](runs/v011-10-main-20261218/phase10/generation_contract_erratum.md)
