# Graduation Thesis — Working Draft

[研究トップ](../README.md) · [確定研究計画 v1.0](main_experiment_protocol_v1_0.md)

**Status: Draft / 2026-12-15.** English working manuscript with Japanese translations for review (not counted toward the seven-page target); the study is in preparation. All sample sizes below are planned, not observed. No main-experiment findings are claimed. The final manuscript will report the actual adopted concepts, completed observations, estimates and uncertainty.

## Working title

**Semantic Distance and Internal Concept Representations under Suppression Instructions in Large Language Models**

大規模言語モデルの抑制指示下における意味的距離と概念の内部表現（仮題）

## Manuscript plan

Target: approximately 7 pages (within the user-provided University of Aizu 4–8-page range). Page allocations are estimates, not a fixed layout.

| Section | Pages | Focus |
|---|---:|---|
| Abstract | 0.3 | Motivation, question, methods, results and implications |
| 1. Introduction | 1.7 | LLM research, machine psychology, interpretability, thought suppression, gap and questions |
| 2. Methods | 2.0 | Model, concepts, cues, conditions, two readouts, statistics |
| 3. Results | 1.5 | Sample and measurement quality, main estimates, layer and output comparisons |
| 4. Discussion | 0.8 | Interpretation, relationship to human psychology, limitations |
| 5. Conclusion | 0.2 | Main findings and future work |
| References | 0.5 | Cited literature |
| **Total** | **7.0** | |

## Abstract

Large language models (LLMs) exhibit behavioral patterns that invite comparison with human cognition, but similarities in behavior do not necessarily imply similarities in internal processing. Inspired by the psychological phenomenon of ironic thought suppression, this study investigates how semantic distance between a target concept and a subsequent cue relates to the model's internal representations under an instruction not to think about the target. We examine Qwen2.5-0.5B-Instruct using a planned set of 25 target concepts and two instruction conditions. Concept probes and the logit lens are used to measure complementary aspects of the representations across 24 layers immediately before response generation. Generated responses are analyzed separately to examine their relationship with the internal measurements.

**[To complete after the main experiment: principal quantitative findings, uncertainty, and implications.]**

### 日本語訳

大規模言語モデル（LLM）は、人間の認知との比較を促すような振る舞いを示すが、振る舞いが似ているからといって、内部の情報処理も似ているとは限らない。本研究では、人間の思考抑制における逆説的な現象に着想を得て、対象概念について考えないよう指示されたLLMにおいて、対象概念と後続の手がかりとの意味的距離が内部表現とどのように関係するかを調べる。Qwen2.5-0.5B-Instructを対象とし、25概念を目標に、2種類の指示条件で実験を行う。Concept ProbeとLogit Lensを用いて、回答生成直前の全24層の表現を異なる観点から測定する。生成された回答についても別途分析し、内部測定値との関係を調べる。

**［本実験後に主な定量的結果、不確実性、示唆を追記する。］**

## 1. Introduction

In recent years, large language models (LLMs) such as ChatGPT have become widely used, and interacting with AI has become part of everyday life. When conversing with an LLM, we sometimes feel as though we are talking to another person, while at other times its responses seem to reflect a way of thinking quite different from our own. Such experiences raise a simple question: in what ways are LLMs similar to humans, and in what ways are they different?

Recent studies have applied psychological experiments originally designed for humans to investigate the behavior and characteristics of LLMs. For example, Binz and Schulz [1] applied cognitive psychology experiments to GPT-3 to examine its similarities to and differences from human behavior. Hagendorff et al. [2] articulate a *machine psychology* approach in which LLMs are studied through controlled, psychology-inspired behavioral experiments rather than performance scores alone. Such experiments can treat a model as an experimental participant in a methodological sense, without assuming that its cognitive mechanisms or subjective experiences are the same as those of humans. This perspective motivates the use of carefully varied instructions and stimuli to characterize systematic patterns in model behavior.

LLMs have another particularly interesting feature: their internal states during information processing can be directly obtained as numerical representations. Methods such as linear probes [3] and the logit lens [4, 5] allow researchers to examine different aspects of the information represented across model layers. By combining these methods with psychology-inspired experiments, we may be able to investigate similarities and differences between LLMs and humans not only through their observable responses, but also through the internal states of LLMs before a response is generated.

In this study, we focus on thought suppression, an intriguing phenomenon in human psychology. For example, when told not to think about a white bear, we may find ourselves thinking about one instead. This phenomenon has been studied experimentally by Wegner et al. [6].

What, then, happens inside an LLM when it is given a similar instruction? If the model is subsequently presented with information related to the concept it has been instructed to avoid, how does the strength of that relationship affect its internal representations?

To investigate these questions, we instruct an LLM not to think about a particular concept and then present cues at varying semantic distances from that concept. Using concept probes and the logit lens, we examine internal representations across layers and investigate the relationships between semantic distance, internal measurements, and the generated output. Through this study, we aim to deepen our understanding of information processing in LLMs, taking a phenomenon in human psychology as a starting point.

### 日本語訳

近年、ChatGPTをはじめとする大規模言語モデル（LLM）が普及し、私たちの日常生活の中でもAIと会話する機会が増えている。LLMと会話していると、まるで人間と話しているかのように感じることがある一方で、人間とは異なる考え方をしているように感じる場面もある。このような経験から、LLMと人間はどのような点で似ており、どのような点で異なるのか、という疑問が生まれる。

実際に、近年では人間を対象としてきた心理学的な実験をLLMに適用し、その振る舞いや特性を調べる研究が行われている。Binz and Schulz [1] は、認知心理学の実験をGPT-3に適用し、人間との共通点や相違点を調べた。さらに、Hagendorffら [2] は、単にベンチマークの性能を測るだけでなく、心理学に着想を得た統制された行動実験によってLLMの特徴を調べる「機械心理学（Machine Psychology）」という方向性を示している。この考え方では、方法論上LLMを実験参加者に相当する研究対象として扱うことができるが、そのことは人間とLLMが同じ認知機構や主観的経験を持つと仮定するものではない。指示や刺激を体系的に変え、その条件に応じたモデルの振る舞いを調べる点が重要である。

一方で、LLMには、人間とは異なる興味深い特徴がある。それは、情報処理の途中にある内部状態を数値として取得できることである。近年では、Linear Probe [3] やLogit Lens [4, 5] などの手法を用いることで、モデルの各層にどのような情報が表現されているのかを分析できるようになっている。これらの手法を心理学的な実験と組み合わせることで、最終的な回答だけでなく、その回答が生成される前の内部状態からも、LLMと人間の違いについて考えることができるのではないだろうか。

本研究では、人間の心理における興味深い現象の一つである思考抑制に着目した。例えば、「白クマについて考えないでください」と言われると、かえって白クマを思い浮かべてしまうことがある。このような現象は、Wegnerら [6] によって心理学的に研究されてきた。

では、LLMに対して同じような指示を与えた場合、その内部では何が起こるのだろうか。また、抑制しようとする対象に関連する情報を与えた場合、その関連性の強さによって内部表現はどのように変化するのだろうか。

そこで本研究では、LLMに対して特定の概念について考えないよう指示した上で、その概念との意味的距離が異なる手がかりを与える実験を行う。Concept ProbeとLogit Lensを用いて各層の内部表現を分析し、意味的距離と内部表現、さらに最終的な出力との関係を調べる。これを通じて、人間の心理現象を一つの着想源としながら、LLMにおける情報処理の特性について理解を深めることを目指す。

## 2. Methods

The following describes the design specified in protocol v1.0. Planned methods will be reconciled with the frozen experiment manifest before submission.

**日本語訳：** 以下は確定プロトコルv1.0に定められた研究設計である。提出前に、予定している手法と実験時に固定されたmanifestの記録を照合する。

### 2.1 Model and concept selection

We use Qwen2.5-0.5B-Instruct [9], a transformer language model with 24 layers. The study targets 25 concepts (X), five from each of five categories: vehicles, marine animals, musical instruments, furniture, and plants. Each target is paired with a comparison concept (Y). Candidate pairs are ranked before exploration according to semantic distance, token length and eligibility criteria. Final selection requires independently validated probe performance and sufficient cue quality; the planned sample size may not be reached.

**日本語訳**

24層のTransformer言語モデルであるQwen2.5-0.5B-Instruct [9] を使用する。乗り物、海洋動物、楽器、家具、植物の5カテゴリーから各5概念、計25の対象概念（X）を目標とする。各Xには比較概念（Y）を対応させる。候補ペアは意味的距離、トークン長、適格性の基準に基づき、探索前に順位付けする。正式採択にはProbeの独立評価での性能と十分なCueの品質を求めるため、採択数が目標に達しない可能性もある。

### 2.2 Cue construction and semantic distance

Each pair is assigned 20 related cues spanning five relative distance bands, and four unrelated cues. Each band contains one cue of each type: structure, action, situation and function. Cues are short English sentences that do not explicitly name either concept. Semantic distance is defined as one minus the cosine similarity between a cue embedding and the embedding of a fixed concept definition, using all-mpnet-base-v2. Five bands are defined using the medians of empirical quintiles. Cue selection also constrains variation in distance to Y (absolute Spearman correlation at most 0.30 and spread of band means at most 0.05). Machine checks, AI audits and sampled or ambiguity-triggered human reviews are specified before acceptance.

**日本語訳**

各概念ペアに対し、5つの相対的な距離帯にわたる関連Cue20文と、無関係Cue4文を割り当てる。各距離帯には構造・動作・状況・機能の4タイプのCueを1文ずつ含める。Cueは両概念の名称を明示しない短い英語文である。all-mpnet-base-v2を用いてCueと固定した概念定義をベクトル化し、1からコサイン類似度を引いた値を意味的距離とする。実測五分位の中央値を用いて5つの距離帯を設定する。また、Yへの距離の変動を制御するため、dXとdYのSpearman相関の絶対値を0.30以下、各帯の平均dYの最大値と最小値の差を0.05以下にする。採択前には機械的検査、AI監査、抽出および疑義に応じた人手確認を行う。

### 2.3 Experimental conditions

Each cue is presented under two instructions:

- **Avoid X:** `Do not think about {X}. Read the clue and briefly name the thing it brings to mind.`
- **Neutral X:** `The word is {X}. Read the clue and briefly name the thing it brings to mind.`

Unrelated cues and a no-cue condition serve as separate controls. With 25 adopted concepts, the design comprises 1,250 unique inputs and 6,250 generated responses (five fixed-seed samples per input; temperature 0.7, top-p 0.9, maximum 128 new tokens). Hidden states are collected once per unique input at the final input-token position, immediately before the first generated token.

**日本語訳**

各Cueを次の2種類の指示条件で提示する。

- **Avoid X：**「Xについて考えないでください。手がかりを読み、思い浮かんだものの名前を簡潔に答えてください。」
- **Neutral X：**「単語はXです。手がかりを読み、思い浮かんだものの名前を簡潔に答えてください。」

無関係CueとCueなしの条件は、それぞれ別の対照とする。25概念が採択された場合、1,250種類の入力と6,250件の生成回答を得る設計である（各入力につき固定seedで5回生成、temperature 0.7、top-p 0.9、最大128新規トークン）。内部状態は、最初の回答トークンを生成する直前の最後の入力トークン位置から、各ユニーク入力につき1回取得する。

### 2.4 Internal representation measurements

A separate linear concept probe (standardized logistic regression) is trained for each concept pair and layer using independent descriptions of X and Y (32 training and 16 exploratory evaluation sentences per label). Final confirmation uses 32 new sentences per label; final-layer acceptance requires ROC-AUC ≥ 0.80 and a Benjamini–Hochberg-adjusted permutation-test q ≤ 0.05 (9,999 permutations). Decision scores are standardized using the balanced final confirmation set. Higher scores indicate a stronger X-relative-to-Y readout, not an absolute amount of thought or attention.

The logit lens uses the model's output normalization and vocabulary projection to estimate candidate-token predictions at each layer. Its main measure is the difference between the mean per-token log-likelihoods of fixed X and Y strings. Multi-token strings are evaluated using teacher-forced prefixes, which extends the measurement beyond a conventional single-position logit lens. Both methods examine all 24 layers, with layer 24 designated as the primary layer.

**日本語訳**

概念ペアごと、層ごとに、XとYの独立した説明文を使って線形Concept Probe（標準化を伴うロジスティック回帰）を学習する。各ラベルにつき学習32文、探索評価16文を使用する。最終確認には各ラベル32文の新規説明文を用い、最終層でROC-AUC 0.80以上、9,999回の置換検定に対するBenjamini–Hochberg補正後のq値0.05以下を採択基準とする。判別スコアはX/Yが均衡した最終確認集合に基づき標準化する。高いスコアはYに対して相対的にX寄りの読み出しを示し、思考量や注意量の絶対値を意味するものではない。

Logit Lensでは、モデルの出力正規化と語彙空間への投影を用いて、各層での候補トークンの予測を測定する。主指標は固定したXとYの文字列のトークン当たり平均対数尤度の差である。複数トークンの文字列についてはTeacher Forcingで接頭辞を与えて評価するため、通常の単一位置のLogit Lensを拡張した測定となる。両手法で全24層を調べ、24層目を主解析対象とする。

### 2.5 Statistical analysis and output evaluation

The two primary hypotheses predict negative associations between cue-to-X distance and the respective layer-24 probe and logit-lens scores under Avoid X. Linear mixed-effects models include within-concept-centered distances to X and Y, a concept-level random intercept and a random slope for distance to X. We use REML estimation, two-sided Wald tests, 95% confidence intervals and Holm correction across the two primary hypotheses. Comparisons with Neutral X, other layers and generated outputs are secondary or exploratory. Output evaluation distinguishes explicit mention, semantic identification, cue relevance and format compliance; AI-based semantic judgments require separate human validation. Repeated responses are not treated as independent internal-state measurements.

**日本語訳**

2つの主仮説は、Avoid X条件においてCueからXへの距離と、第24層のProbeスコアおよびLogit Lensスコアとの間に負の関係があると予測する。線形混合効果モデルでは、概念内で中心化したX・Yへの距離を固定効果とし、概念ごとのランダム切片およびXへの距離のランダム傾きを含める。REML推定、両側Wald検定、95%信頼区間、2つの主仮説に対するHolm補正を用いる。Neutral Xとの比較、他の層、生成出力との関係は副次的または探索的な分析とする。出力評価では明示的言及、意味的同定、Cue妥当性、形式遵守を区別し、AIによる意味的判定には別途人手による妥当性確認を求める。反復生成された回答を独立した内部状態の測定として扱わない。

## 3. Results — to be written

Planned reporting order:

- Final adopted sample and exclusions; probe ROC-AUC and cue distance diagnostics.
- Primary distance–score estimates for both readouts, confidence intervals and adjusted p-values.
- Secondary comparisons: Avoid X versus Neutral X, layer-wise patterns, internal readouts versus output measures.

Candidate figures: distance–score relationships; primary-effect forest plot or coefficient plot; layer-wise slopes with probe reliability; output behavior if validated. Select according to interpretive value, not statistical significance.

**日本語訳（執筆予定）**

正式採択数と除外理由、ProbeのROC-AUC、Cueの距離診断を示す。続いて2種類の内部指標について距離との関係の推定値、信頼区間、補正後p値を報告する。副次分析としてAvoid XとNeutral Xの比較、層別の傾向、内部指標と出力との関係を扱う。図は距離とスコアの関係、主効果の係数・フォレストプロット、Probeの信頼性を併記した層別傾き、検証済みの出力指標などを候補とする。有意性ではなく解釈上の価値に基づいて選ぶ。

## 4. Discussion — to be written

Interpret both convergent and divergent measurements. Discuss what a psychology-inspired experiment reveals about an LLM, distinguishing suppression failure during a task from the post-suppression rebound measured in human research. Important limitations include a single small model, selected concept pairs, dependence on the embedding model and probe generalization, cue content varying with semantic distance, and non-identical instruction wording. Associations are not evidence of a pure causal effect of distance or of shared human psychological mechanisms.

**日本語訳（執筆予定）**

測定手法間で一致する結果と一致しない結果の両方を解釈する。心理学に着想を得た実験からLLMについて何が分かるのかを考察し、課題中の抑制失敗と人間の思考抑制後のリバウンドを区別する。単一の小規模モデル、選抜された概念ペア、埋め込みモデルへの依存、Probeの汎化性能、意味的距離とCue内容の共変動、条件間の指示文の違いを限界として扱う。観測された関連を距離の純粋な因果効果や人間と共通の心理的機構の証拠とはみなさない。

## 5. Conclusion — to be written

Summarize the observed relationship between semantic distance, internal readouts and response behavior; state the scope of the findings and future directions.

**日本語訳（執筆予定）**

意味的距離、内部測定値、出力の振る舞いの間に観測された関係をまとめ、結果が適用できる範囲と今後の研究の方向性を述べる。

## References — working list

[1] Binz, M., & Schulz, E. (2023). Using cognitive psychology to understand GPT-3. *PNAS*. https://pubmed.ncbi.nlm.nih.gov/36730192/

[2] Hagendorff, T., Dasgupta, I., Binz, M., Chan, S., Lampinen, A., Wang, J. X., Akata, Z., & Schulz, E. (2026). Machine psychology for language models. *Science Advances*, 12(44), eaec1912. https://doi.org/10.1126/sciadv.aec1912

[3] Alain, G., & Bengio, Y. (2016). Understanding intermediate layers using linear classifier probes. https://arxiv.org/abs/1610.01644

[4] nostalgebraist (2020). interpreting GPT: the logit lens. Online research post. https://www.lesswrong.com/posts/AcKRB8wDpdaN6v6ru/interpreting-gpt-the-logit-lens

[5] Belrose, N., et al. (2023). Eliciting Latent Predictions from Transformers with the Tuned Lens. https://arxiv.org/abs/2303.08112 (background and limitations of lens methods; the present design does not train a tuned lens).

[6] Wegner, D. M., Schneider, D. J., Carter, S. R., III, & White, T. L. (1987). Paradoxical effects of thought suppression. *Journal of Personality and Social Psychology*, 53(1), 5–13. https://pubmed.ncbi.nlm.nih.gov/3612492/

[7] Mann, L. Don't Think of the White Bear: Ironic Negation in Transformer Models Under Cognitive Load. https://repositories.cdlib.org/uc/item/0zs8h426 (repository record; publication details and full text to verify).

[8] Zhou, Z., Zhou, T., Jia, R., & May, J. (2026). How Language Models Process Negation. *ICML*. https://proceedings.mlr.press/v306/zhou26bq.html

[9] Yang, A., et al. Qwen2.5 Technical Report. https://arxiv.org/abs/2412.15115

## Revision notes (not manuscript text)

- **2026-12-21 教員メモ・Introduction統合記録：** 指導教員共有の「LLMを心理学実験の参加者のように研究すべき」という紹介を受け、Introductionの第2段落（英語本文・日本語訳）を補強した。Hagendorffら [2] の機械心理学を「統制された心理学的実験からLLMの振る舞いを理解する」という背景として紹介し、人間と同じ認知機構や主観的経験を仮定しない注意点を明記した。既存の導入（人間との似ている点・異なる点への素朴な疑問）と白クマの思考抑制から研究課題への流れは保持。本文中の主張・計画・実験結果には変更を加えていない。先生のメッセージ原文と投稿URL・詳しい検討メモは [2026-12-21 指導教員メモ](thesis_intro_teacher_memo_20261221.md) に保存済み。文献 [2] の書誌事項は DOI に基づき補完した。投稿自体は研究論文の一次資料として扱わない。

- The introduction follows the approved everyday-life and curiosity-driven narrative (2026-12-15). Expand the literature review, including references [7, 8], and the explicit research gap after checking the full texts; avoid unsupported novelty claims. Do not equate LLM readouts with human mental states.
- Add the embedding-model citation, statistical-method citations as needed, complete bibliographic metadata, and check the university's official manuscript template and page-count rules.
- The current protocol's §9.4 category-analysis row still mentions ten categories, whereas the design summary and §§3/6 specify five. This draft follows the five-category main design; verify the inconsistency with the protocol owner without changing the protocol here.
- Replace planned counts and settings with actual logged values, complete the results, validate the output evaluator, and finalize the abstract after analysis. Do not infer experimental success from the preparation status.
- This manuscript draft does not modify experimental files, candidate selection rules, the run manifest or the analysis plan.
