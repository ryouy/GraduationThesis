# GitHubブランチ管理表（2026-12-17）

**対象：`ryouy/GraduationThesis`。** 現時点の一覧から用途を分けたものです。ブランチの削除・改名・強制更新はしていません。GitHub上のブランチはcommitと独立した参照ですが、古いColabはcommit SHA固定なので、まず成果物への影響を検証してください。

**集計：** 65本（mainと本整理ブランチを含む）、マージ済みPRの作業ブランチ35本、未完了PRのブランチ12本、用途を追加確認すべきその他16本。

## 維持する入口

- **`main`**：卒論のREADME、実験記録、現在の正規ドキュメントの入口。
- [05で選定した38ペア](../main_experiment/PHASE05_CUE_CANDIDATE_PAIRS.md) と [実績・再現ガイド](../main_experiment/COMPLETED_RUNS_02_05.md)：用途別の入口はブランチでなくmainにまとめる。
- 成功した03/04と05のNotebookは**実行済みcommit SHA**で直接参照し、ブランチのHEADに追従しない。

## 保持する未完了・正式実行に関わるブランチ

| ブランチ | 理由 |
|---|---|
| [`fix/phase0304-archive-member-lookup-20261217`](https://github.com/ryouy/GraduationThesis/tree/fix/phase0304-archive-member-lookup-20261217) | 03/04成功版コードを保持。固定Colabがコミットを参照。 |
| [`fix/phase05-colab-manifest-refresh-20261217`](https://github.com/ryouy/GraduationThesis/tree/fix/phase05-colab-manifest-refresh-20261217) | 05成功版コードを保持。固定Colabがコミットを参照。 |
| [`agent/06-v0100-cue-generation`](https://github.com/ryouy/GraduationThesis/tree/agent/06-v0100-cue-generation) | 06開発途中・PR #34。次工程に必要。 |
| [`agent/05-concept-selection-v0100`](https://github.com/ryouy/GraduationThesis/tree/agent/05-concept-selection-v0100) | 05後半のCue監査・凍結・BH実装案、PR #33。 |
| [`feat/phase05-colab-github-only-20261217`](https://github.com/ryouy/GraduationThesis/tree/feat/phase05-colab-github-only-20261217) | 05 Colab実装の元ブランチ。成果物参照を検証するまで維持。 |
| [`agent/05-06-integrated-colab-20261217`](https://github.com/ryouy/GraduationThesis/tree/agent/05-06-integrated-colab-20261217) | 05/06 fixture技術検証版。06本番の再現性のため当面保持。 |
| [`fix/phase0304-api-third-20261217`](https://github.com/ryouy/GraduationThesis/tree/fix/phase0304-api-third-20261217) | 03/04 API削減版の履歴。固定版と比較に使用。 |

## マージ済みPR由来のブランチ：削除候補

以下はマージ済みPRに紐づくため**整理候補**です。履歴自体は通常mainとPRから追跡できますが、各HEADに未共有の追加コミットがないことを最終確認してから削除してください。**削除済みではありません。**

- `agent/01-local-handoff` — merged PR #12
- `agent/02-audit-hardening-proposal` — merged PR #15
- `agent/02-m015-json-recovery` — merged PR #18
- `agent/02-m017-response-audit` — merged PR #23
- `agent/02-m019-migration` — merged PR #27
- `agent/02-manifest-capacity-main-20261216` — merged PR #47
- `agent/02-recovery-audit-wait` — merged PR #29
- `agent/02-recovery-registry` — merged PR #25
- `agent/02-response-validation` — merged PR #24
- `agent/02-structured-outputs` — merged PR #26
- `agent/04-v0100-training` — merged PR #30
- `chore/organize-successful-02-05-20261217` — merged PR #50
- `master/fix-local-checkpoint-claim` — merged PR #10
- `master/m013-pin-and-restart` — merged PR #14
- `master/m013-run-migration` — merged PR #13
- `master/m014-pin-and-start` — merged PR #17
- `master/m014-probe-handoff` — merged PR #16
- `master/m015-midrun-recovery` — merged PR #19
- `master/m015-pin-and-resume` — merged PR #20
- `master/m016-delegation-live-progress` — merged PR #21
- `master/m019-notebook-recovery` — merged PR #28
- `master/main-experiment-20261215` — merged PR #40
- `master/persistent-cross-mac-policy-20261216` — merged PR #45
- `master/pin-local-claim-fix` — merged PR #11
- `master/production-resilience-20261216` — merged PR #43
- `master/production-resilience-m019-guard-20261216` — merged PR #44
- `master/v0100-background-ci` — merged PR #8
- `master/v0100-background-local` — merged PR #7
- `master/v0100-colab-notebooks` — merged PR #3
- `master/v0100-generation-fast` — merged PR #2
- `master/v0100-github-checkpoints` — merged PR #4
- `master/v0100-idle-default` — merged PR #6
- `master/v0100-paid-defaults` — merged PR #5
- `master/01-native-input-fix` — merged PR #39
- `master/01-production-notebook-ui` — merged PR #38

## 未完了PRのブランチ：現段階では削除しない

- `agent/MASTER-incident-knowledge-20261217` — open PR #49
- `agent/01-main-count-recovery-20261215` — open PR #42
- `agent/01-production-launch-status-20261215` — open PR #41
- `agent/03-v0100-contract-m016` — open PR #22
- `agent/04-v0100-auto-input` — open PR #31
- `agent/04-v0100-integrated-03` — open PR #46
- `agent/04-v0100-provisional-test` — open PR #32
- `agent/05-concept-selection-v0100` — open PR #33
- `agent/06-v0100-cue-generation` — open PR #34
- `fix/02-server-error-recovery` — open PR #48
- `master/handoff-audit-20261210` — open PR #9
- `master/initial-audit-20261209` — open PR #1

## その他：用途を確認するまで保管

- `agent/02-finalize-20261217`
- `agent/02-manifest-capacity-20261216`
- `agent/05-06-integrated-colab-20261217`
- `analysis/exact-probe-permutations-20261110`
- `backup/main-before-merge-20261127`
- `chore/group-experiments-by-month-20261115`
- `chore/reorganize-repository`
- `experiments/concept-pair-selection-v1`
- `experiments/cue-selection-luna-v1`
- `feat/phase05-colab-github-only-20261217`
- `fix/phase05-colab-manifest-refresh-20261217`
- `fix/phase0304-api-third-20261217`
- `fix/phase0304-archive-member-lookup-20261217`
- `fix/phase0304-tree-verify-20261217`
- `master/v0100-local-notebooks`
- `review/02-server-retry-base-98ca5564`

## 安全な整理手順

1. 正式run（01/02/03/04/05）のmanifest/checkpoints/Releasesは**一切削除しない**。
2. 開いているPRや06・07開発用ブランチは維持する。
3. マージ済みPRの旧ブランチは、未マージ差分がないか検査し、必要なら保全タグを作った後に削除する。
4. そのほかの古いブランチは、Gitの比較で固有の成果物や固定コードがないことを確認するまで維持する。
5. ブランチ削除後も固定SHAのColabリンクと研究データの再取得が可能か確認する。

> この接続で使えるGitHub操作にはブランチ削除が含まれていないため、**現在は安全な仕分けと文書化まで**です。削除を実行したとは扱わないでください。
