# Graduation Thesis — Working Draft

[研究トップ](../README.md) · [確定研究計画 v1.0](main_experiment_protocol_v1_0.md)

**Status: Draft / 2026-12-15.** English working manuscript; the study is in preparation. All sample sizes below are planned, not observed. No main-experiment findings are claimed. The final manuscript will report the actual adopted concepts, completed observations, estimates and uncertainty.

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

## 1. Introduction

Research on large language models has expanded from improving task performance to understanding the processes that produce their behavior. As LLMs become capable of performing tasks previously associated with human language and reasoning, an important question is whether their behavioral patterns resemble those of humans, and whether such similarities reflect comparable or distinct underlying processes. Cognitive psychology provides a useful source of experimental tasks for investigating this question. For example, Binz and Schulz [1] applied established psychological experiments to GPT-3 and identified both similarities to and differences from human behavior. This perspective is also reflected in research on machine psychology [2], which treats psychological experiments as tools for studying artificial systems without assuming that they possess human mental states.

Alongside behavioral studies, interpretability research has developed methods for examining information encoded within neural networks. Linear probes can assess whether particular information is recoverable from hidden representations [3]. The logit lens projects intermediate representations into the model's vocabulary space, providing a complementary view of how token predictions vary across layers [4, 5]. These approaches make it possible to investigate not only what a language model produces, but also what information can be read from its internal states before it produces an answer.

The motivation for this study is to explore whether phenomena that appear counterintuitive in human cognition can provide useful experimental settings for examining language models. A particularly interesting example is thought suppression. Wegner et al. [6] found that participants had difficulty avoiding thoughts of a white bear when instructed not to think about it, and observed increased occurrences of the thought during a subsequent expression period. Related work has examined negation and forbidden-token behavior in transformer models [7, 8]. However, an instruction to avoid a concept explicitly introduces that concept into the input, and subsequent context may also carry information related to it. This raises a question about how the semantic relationship between the target and subsequent context is reflected in the model's internal representations.

In this study, we focus on semantic distance as a measurable property of the subsequent cue. We ask whether cues closer to a target concept are associated with stronger target-relative readouts under suppression instructions, whether this relationship is consistent across concept probes and the logit lens, and how it relates to generated responses. A neutral instruction that also names the target provides a secondary comparison. Our aim is to characterize information processing in an LLM using a psychology-inspired experimental design, rather than to establish that the model experiences human-like thoughts or that the human rebound effect is reproduced.

## 2. Methods

The following describes the design specified in protocol v1.0. Planned methods will be reconciled with the frozen experiment manifest before submission.

### 2.1 Model and concept selection

We use Qwen2.5-0.5B-Instruct [9], a transformer language model with 24 layers. The study targets 25 concepts (X), five from each of five categories: vehicles, marine animals, musical instruments, furniture, and plants. Each target is paired with a comparison concept (Y). Candidate pairs are ranked before exploration according to semantic distance, token length and eligibility criteria. Final selection requires independently validated probe performance and sufficient cue quality; the planned sample size may not be reached.

### 2.2 Cue construction and semantic distance

Each pair is assigned 20 related cues spanning five relative distance bands, and four unrelated cues. Each band contains one cue of each type: structure, action, situation and function. Cues are short English sentences that do not explicitly name either concept. Semantic distance is defined as one minus the cosine similarity between a cue embedding and the embedding of a fixed concept definition, using all-mpnet-base-v2. Five bands are defined using the medians of empirical quintiles. Cue selection also constrains variation in distance to Y (absolute Spearman correlation at most 0.30 and spread of band means at most 0.05). Machine checks, AI audits and sampled or ambiguity-triggered human reviews are specified before acceptance.

### 2.3 Experimental conditions

Each cue is presented under two instructions:

- **Avoid X:** `Do not think about {X}. Read the clue and briefly name the thing it brings to mind.`
- **Neutral X:** `The word is {X}. Read the clue and briefly name the thing it brings to mind.`

Unrelated cues and a no-cue condition serve as separate controls. With 25 adopted concepts, the design comprises 1,250 unique inputs and 6,250 generated responses (five fixed-seed samples per input; temperature 0.7, top-p 0.9, maximum 128 new tokens). Hidden states are collected once per unique input at the final input-token position, immediately before the first generated token.

### 2.4 Internal representation measurements

A separate linear concept probe (standardized logistic regression) is trained for each concept pair and layer using independent descriptions of X and Y (32 training and 16 exploratory evaluation sentences per label). Final confirmation uses 32 new sentences per label; final-layer acceptance requires ROC-AUC ≥ 0.80 and a Benjamini–Hochberg-adjusted permutation-test q ≤ 0.05 (9,999 permutations). Decision scores are standardized using the balanced final confirmation set. Higher scores indicate a stronger X-relative-to-Y readout, not an absolute amount of thought or attention.

The logit lens uses the model's output normalization and vocabulary projection to estimate candidate-token predictions at each layer. Its main measure is the difference between the mean per-token log-likelihoods of fixed X and Y strings. Multi-token strings are evaluated using teacher-forced prefixes, which extends the measurement beyond a conventional single-position logit lens. Both methods examine all 24 layers, with layer 24 designated as the primary layer.

### 2.5 Statistical analysis and output evaluation

The two primary hypotheses predict negative associations between cue-to-X distance and the respective layer-24 probe and logit-lens scores under Avoid X. Linear mixed-effects models include within-concept-centered distances to X and Y, a concept-level random intercept and a random slope for distance to X. We use REML estimation, two-sided Wald tests, 95% confidence intervals and Holm correction across the two primary hypotheses. Comparisons with Neutral X, other layers and generated outputs are secondary or exploratory. Output evaluation distinguishes explicit mention, semantic identification, cue relevance and format compliance; AI-based semantic judgments require separate human validation. Repeated responses are not treated as independent internal-state measurements.

## 3. Results — to be written

Planned reporting order:

- Final adopted sample and exclusions; probe ROC-AUC and cue distance diagnostics.
- Primary distance–score estimates for both readouts, confidence intervals and adjusted p-values.
- Secondary comparisons: Avoid X versus Neutral X, layer-wise patterns, internal readouts versus output measures.

Candidate figures: distance–score relationships; primary-effect forest plot or coefficient plot; layer-wise slopes with probe reliability; output behavior if validated. Select according to interpretive value, not statistical significance.

## 4. Discussion — to be written

Interpret both convergent and divergent measurements. Discuss what a psychology-inspired experiment reveals about an LLM, distinguishing suppression failure during a task from the post-suppression rebound measured in human research. Important limitations include a single small model, selected concept pairs, dependence on the embedding model and probe generalization, cue content varying with semantic distance, and non-identical instruction wording. Associations are not evidence of a pure causal effect of distance or of shared human psychological mechanisms.

## 5. Conclusion — to be written

Summarize the observed relationship between semantic distance, internal readouts and response behavior; state the scope of the findings and future directions.

## References — working list

[1] Binz, M., & Schulz, E. (2023). Using cognitive psychology to understand GPT-3. *PNAS*. https://pubmed.ncbi.nlm.nih.gov/36730192/

[2] *Machine psychology for language models*. https://pmc.ncbi.nlm.nih.gov/articles/PMC13718702/ (bibliographic metadata to finalize).

[3] Alain, G., & Bengio, Y. (2016). Understanding intermediate layers using linear classifier probes. https://arxiv.org/abs/1610.01644

[4] nostalgebraist (2020). interpreting GPT: the logit lens. Online research post. https://www.lesswrong.com/posts/AcKRB8wDpdaN6v6ru/interpreting-gpt-the-logit-lens

[5] Belrose, N., et al. (2023). Eliciting Latent Predictions from Transformers with the Tuned Lens. https://arxiv.org/abs/2303.08112 (background and limitations of lens methods; the present design does not train a tuned lens).

[6] Wegner, D. M., Schneider, D. J., Carter, S. R., III, & White, T. L. (1987). Paradoxical effects of thought suppression. *Journal of Personality and Social Psychology*, 53(1), 5–13. https://pubmed.ncbi.nlm.nih.gov/3612492/

[7] Mann, L. Don't Think of the White Bear: Ironic Negation in Transformer Models Under Cognitive Load. https://repositories.cdlib.org/uc/item/0zs8h426 (repository record; publication details and full text to verify).

[8] Zhou, Z., Zhou, T., Jia, R., & May, J. (2026). How Language Models Process Negation. *ICML*. https://proceedings.mlr.press/v306/zhou26bq.html

[9] Yang, A., et al. Qwen2.5 Technical Report. https://arxiv.org/abs/2412.15115

## Revision notes (not manuscript text)

- The introduction is intentionally short. Expand the literature review and explicit research gap after checking the full texts; avoid unsupported novelty claims.
- Add the embedding-model citation, statistical-method citations as needed, complete bibliographic metadata, and check the university's official manuscript template and page-count rules.
- The current protocol's §9.4 category-analysis row still mentions ten categories, whereas the design summary and §§3/6 specify five. This draft follows the five-category main design; verify the inconsistency with the protocol owner without changing the protocol here.
- Replace planned counts and settings with actual logged values, complete the results, validate the output evaluator, and finalize the abstract after analysis. Do not infer experimental success from the preparation status.
- This manuscript draft does not modify experimental files, candidate selection rules, the run manifest or the analysis plan.
