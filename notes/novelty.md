# Novelty check (Phase 0)

Search date: 2026-12-16. This file is the synthesis. Per-fact evidence with a URL next to
every fact is in `notes/sources/`:

- `lit_evaluators.md` (WorldGym, WorldEval, dWorldEval, Ctrl-World, GigaWorld-1, Cosmos)
- `lit_failures_a.md` (MiraBench, CureWM, WorldOracle, WorldFailBench)
- `lit_failures_b_and_new.md` (WorldTruth, ProWorld, WorldEcho, and the wider search with the query list)

How this was done, and its limits:

- The source files were compiled by reading agents that opened the primary sources. PDFs were read through a page-retrieval tool, so coverage of each paper is high but not every page. Pages read are listed per paper in the source files. Every "does not do X" below means "not found in the abstract, methods, main results, limitations and the appendix pages read".
- I re-read WorldSimProbe (arXiv 2608.09298v2) myself, because it decides gate item (c). The other papers were not independently re-read by me.
- Papers in the wider search (Section 3) were mostly read as abstract plus keyword scans. ICLR 2027 submissions were read as abstracts only, because OpenReview PDFs were blocked. These are marked.
- All twelve arXiv IDs in Section 1.1 of the spec resolve to the intended papers.
- This search is repeated at the start of every later phase and appended at the bottom.

## 1. Corrections to the spec's Section 1.1

### Evaluator table

| Paper | Spec statement | Verdict | What the source says |
|---|---|---|---|
| WorldGym 2506.00613 | Authors, ICLR 2026, autoregressive, Monte Carlo rollouts, VLM judge | Correct | ICLR 2026 poster. Judge is GPT-4o, called by the floating alias `gpt-4o` (not a pinned version). Code default is one rollout per start frame scored by 5 VLM samples |
| | Abstract sentence on object interaction | Correct | "While generating highly realistic object interaction remains challenging, WorldGym faithfully emulates robot motions" |
| | Bridge suite: 17 tasks, 10 start frames, 40 frames, real rates from OpenVLA | Mostly correct | 17 tasks and 10 trials are stated. 40 frames is the code default and a timing-table length, not stated as the protocol in the pages read. Headline: per-task Pearson 0.78 over 3 policies |
| WorldEval 2505.19017 | Conditions on policy latents, cannot replay raw actions | Correct | Inference takes a file of precomputed policy embeddings. A separate world model is tuned per policy pool. Judge: Gemini 2.0 |
| dWorldEval 2604.22152 | Title, ICML 2026 | Partly | ICML 2026 spotlight. arXiv title is "dWorldEval: Scalable Robotic Policy Evaluation via Discrete Diffusion World Model" |
| | Progress token, no separate VLM judge | Correct, with a caveat | True at inference. The progress labels used in training come from a VLM |
| | Says prior evaluators "self-correct" failures | Partly | The intro says existing models "hallucinate successful outcomes". "Self-corrects" appears in one figure caption about WorldGym |
| | Release status unknown | Resolved | **Nothing released.** No code or weights found |
| Ctrl-World 2510.10125 | Multi-view, frame-level conditioning, DROID, ICLR 2026 | Correct | 3 views, 7-dim Cartesian actions, SVD base. Success in the paper is judged by humans |
| | Baseline in several 2026 benchmarks, fine-tuned on LIBERO by others | Correct | Baseline in dWorldEval, CureWM, WorldOracle, WorldFailBench, WorldTruth, WorldEcho, WorldSimProbe, ProWorld. **No LIBERO fine-tune is public** |
| | "Likely the most reusable released checkpoint" | Correct for DROID only | See `notes/availability.md` |
| GigaWorld-1 2607.02642 | 7 world models, paired real rollouts | Correct | |
| | "Pearson correlation is the headline metric" | **Wrong** | The headline is a 14.9% gain on an average of automatic rollout metrics. No Pearson between real and world-model success was found. Reported Pearson values are between automatic metrics and a human score |
| | Contact-sensitive optimism is an open problem | Correct | Stated as future work |
| | Full release | Partly | Stage-1 weights and code are out. Distilled weights and parts of WMBench are not |
| | Real embodiments only, large models | Partly | Evaluation is real-robot. Training includes sim-derived data. Models are 1.3B and 5B |

### Failure-fidelity table

| Paper | Spec statement | Verdict | What the source says |
|---|---|---|---|
| MiraBench 2605.29360 | Perturbed-action counterfactuals, optimism score, no simulator ground truth, no ranking | Correct | Failure is assumed "by construction" and never executed. The judge votes "same or different" against the nominal rollout. It does not judge success. Three perturbation families change only hand joints with the arm unchanged. Nothing released |
| CureWM 2610.09134 | Execution-verified LIBERO counterfactuals for Cosmos Policy and Ctrl-World | Correct, with two precisions | The 484-failure headline is **value-head optimism of Cosmos Policy**, not a judgment of generated video. Ctrl-World on LIBERO is 30 pairs scored by latent distance, and the paper says the difference "is not statistically established" |
| | Per-perturbation-type results, fine-tuning fix | Correct | AUROC before repair: approach overshoot 0.88, insufficient grip 0.45, wrist tilt 0.41, contact oscillation 0.52, premature release 0.57. That is an arm-like versus contact-like gap, reported per family, not framed as one |
| | States ranking is untested, no arm-versus-object contrast, no object shift | Correct | "policy ranking is untested" is verbatim in the limitations. For insufficient grip and premature release, arm commands are identical to the successful twin and only the gripper channel differs |
| | Code at the given repo | Correct | MIT code. **No weights, checkpoints or data** |
| WorldOracle 2610.18826 | Real paired executions, arm and object fidelity separate | Correct | |
| | "Object fidelity far lower" | Partly | True for spatial alignment (for example IRASim: object 29.1, arm 78.8). In key-area fidelity the object score is often the higher one |
| | No ranking, no matched pairs | Correct | One policy. The repo has an unused policy-correlation module with no results |
| WorldFailBench 2610.33565 | Platforms, failure-type and stage agreement, correlation across policies, boundary pairs | Correct | Failure types are only two: task planning and action execution. Pools are small (5 RoboTwin policies, 3 LIBERO, 4 humanoid) |
| | Closed-loop only, no arm matching, no arm-versus-object, no per-mode recall | Correct | In boundary pairs the policy re-acts at each endpoint, 10 stochastic rollouts per side |
| | Judge and generator error not separated | Partly | Judge reliability is measured (97% human audit, 99.8% against simulator predicates on reference videos). World-model errors are not decomposed into judge and generator |
| | (code) | New | The repo has documentation only. The dataset (999 MB) has first frames, labels and boundary videos, no action logs |
| WorldTruth 2612.11851 | RoboTwin, 14 failure modes, reproduces the reference failure, optimistic judge, no ranking, no matched pairs | Correct | Judge precision on failure reproduction is 58.67% (action track). The paper says it tests failure reproduction "rather than detecting success hallucinations". One template keeps the arm path and changes only finger opening, but no paired score is reported |
| ProWorld 2610.15294 | Adds simulated failures to training | Correct | Only missed grasps (arm offset replays), 10% of the fine-tuning mix |
| | "A fix, not a validity test" | Partly | It also reports Pearson 0.95 and Spearman 0.94 over 3 policies and 4 tasks against real success, and 0.93 and 0.91 without failure data. Nothing released yet |
| WorldEcho / WorldSync 2608.24885 | Off-expert action following, scored on the end effector | Correct | It has a "Cross-State Replay" category: identical expert actions from a different initial state with simulator ground truth, but scored on the end effector only. Code and project links return 404 |

## 2. New papers the spec did not list

Closest first. Full details and more papers are in `notes/sources/lit_failures_b_and_new.md`.

| Paper | What it does | Overlap with this project |
|---|---|---|
| **WorldSimProbe**, arXiv 2608.09298 (v2, 10 Dec 2026). Read by me | Five intervention suites on six action-conditioned world models and three simulators **including LIBERO** (6,300 LIBERO instances). Suite T4 builds no-contact pairs with simulator verification: (i) replay the original arm trajectory with the gripper clamped open, (ii) replay the original action stream with a distractor inserted, (iii) **relocate the target outside the arm's swept region**. A point tracker checks whether the object moves in the generated video. It also sweeps a control offset to the first simulator failure and compares video change at that step. Finding: "faithful arm motion fails to ensure faithful object dynamics". Arm-motion agreement is the same in passing and failing rollouts | **This is gate item (c), substantially.** Same idea as the object-shift and gripper-timing CD pairs, on the same simulator. What it does not have: a success verdict from an evaluator's judge, an outcome flip against the matched success member, the arm-differs controls (AD, OP) and noise floor, a hidden-parameter control, any policy pool or ranking. Its only downstream link is to the success of policies *trained* on world-model data (rho 0.94, n = 6, called descriptive) |
| **"Correlation Does Not Certify Reliable Evaluation: Identifiability Limits of World-Model-Based Robot Policy Selection"**, ICLR 2027 submission, OpenReview I73mIZL5we. **Abstract only, full text UNVERIFIED** | Evaluator scores "barely change under interventions that make the task fail in the simulator". "Most of the score variance across candidates is instead explained by similarity to the world model's training demonstrations." Proposes a screening metric | **The closest paper in message.** Its claim (correlation does not certify sensitivity to consequences) is the frame of this paper's introduction, and its "similarity to training demonstrations" result is a shortcut finding next to H2. The abstract does not mention contact, an arm-versus-contact split, pools of differing composition, or per-pair contact share. Kushaan should open the PDF in a browser |
| WALL-SS, arXiv 2608.26239 | 5 checkpoints, 6 real tasks. Notes remaining optimism is "concentrated at contact/insertion stages" | A stage-level remark that supports H3a's premise. No pair-level analysis |
| "Learning from What Goes Wrong", ICLR 2027 submission POnyUknwIe. Abstract only | Simulator-verified, scene-matched success and failure trajectories as training data. Pearson 0.93 to 0.94 over five policies | A fix. Overlaps E2-M. No pool comparison |
| Beyond the Happy Path (WorldReforge), arXiv 2611.33925. Abstract | 62k simulated trajectories from perturbed grasps (position, orientation, closure timing) with ground truth. Reports that object-motion error of five models is barely better than a static copy | Training data like E2-M's. Its perturbations are the same family as CD methods 1 and 2 |
| The Flip Test, arXiv 2611.19822. Abstract and keyword scan | "Visual minimal pairs": two nearly identical frames whose futures differ. Best model 18.3% pair accuracy | Same logic as object-shift pairs, for unconditioned video models. Not robot actions, not evaluators |
| One Touch, Two Futures, arXiv 2612.11970. Abstract | Same action replayed under a changed hidden friction field | The inverse of the HID control: they test whether a model can infer a hidden contact property from a touch. Latent models, not evaluators |
| "Every Failure Is a Timeout", ICLR 2027 submission 8GyKjbTQUd. Abstract only | Failure-mode homogeneity lets episode duration alone separate success from failure for VLM judges | **A leak to guard against here.** Arm-failure episodes (truncation, freeze) may differ in length or motion energy. Judges must not be able to use duration. Added to the design notes below |
| "Ninety-Six Percent Correct", arXiv 2611.41627. Abstract | Worst-case regret implied by a reported correlation | Supports the framing that a headline correlation guarantees little |
| "World Models Need Not Be Right to Rank Policies Right", arXiv 2611.01139. Abstract | Pairwise ranking-error decomposition in latent RL (no contact notion) | Adjacent to (b) in form only |
| Fixes that report one pooled correlation: PhysCanvas 2610.28613, AFFECT 2611.25980, GroundedDream 2611.36926, GRIPWorld 2612.04926, SC3-Eval 2606.18610, RoboWorld 2607.01060, PiL-World 2606.05773, WoVR+ 2610.17922. Abstracts | Each reports a single Pearson or Spearman on one pool | These are the "adopted on aggregate correlation" examples for the introduction |

## 3. Gate (Section 10, Phase 0)

| Item | Taken? | Closest work | Gap that remains |
|---|---|---|---|
| (a) Ranking agreement compared between pools that differ in failure composition | **No** | WorldFailBench: per-failure-type Pearson (planning versus execution) on one small pool, and the sentence that an evaluator's ability to compare policies "depends on which failure type is being assessed" | No paper builds two pools, matches their success distributions, and compares ranking agreement. No arm-versus-contact taxonomy |
| (b) Per-policy-pair ranking error related to the contact share | **No** | WALL-SS stage-level bias | Nothing at the policy-pair level |
| (c) Matched pairs, controlled arm, simulator ground truth, identical actions with a shifted object | **Largely taken, by WorldSimProbe (LIBERO, RoboTwin, ManiSkill). Also partly CureWM (gripper-only twins with verified outcomes) and WorldEcho (cross-state replay)** | | Remaining: verdict-level outcome flips through an evaluator, the full 2x2 with arm-differs controls and noise floor, the Shortcut Index, identifiability checks, the hidden-parameter control |
| (d) Contact stress test predicting ranking error on held-out policies | **No** | WorldSimProbe correlates suite scores with success of policies trained on generated data (n = 6) | No paper predicts an evaluator's ranking error, and none uses held-out policies |

**Verdict: (c) alone is taken.** By the spec's rule, this is reported to Kushaan and the project continues with (a), (b) and (d) as the core. The gate does not stop the project.

## 4. What changes in the positioning

1. Contribution 2 in Section 1.2 of the spec ("a 2x2 matched-pair design ... including pairs with byte-identical actions and a shifted object") can no longer be claimed as new on the strength of the object-shift pairs. WorldSimProbe must be cited as the origin of simulator-verified no-contact replays. What is still new in the pair design is the **2x2 contrast as a measurement of an evaluator's verdict**: the same score is tested for response to an outcome flip with the arm fixed and to an arm change with the outcome fixed, against a noise floor and a hidden-parameter control.
2. The paper's weight moves further onto contributions 1, 3 and 5 (pool composition, localization of ranking errors, stress test that predicts ranking error). This matches what the spec already ranked first.
3. The related-work section must distinguish this paper from seven works, not five: add WorldSimProbe and, once readable, "Correlation Does Not Certify Reliable Evaluation".
4. H2 has a new competing explanation to rule out: score variance explained by similarity to training demonstrations (the ICLR submission's claim). OP pairs already vary the arm path with the outcome fixed. Adding "distance of the arm path from the nearest training demonstration" as a covariate in the secondary regression of Section 8.4 would separate "arm shortcut" from "familiarity shortcut". Proposed for prereg_v0 as a secondary analysis.
5. New leak to control: episode duration and motion energy must not identify arm failures to the judge. Proposed: AD failing members run for the same number of frames as their matched success member, and the judge precondition check includes a duration-only baseline classifier.

## 5. Statement of what is new

As of 2026-12-16, prior work has established that action-conditioned world models show successful outcomes for failed actions, that this is worse for object dynamics than for arm motion (WorldOracle, WorldSimProbe), that it can be probed with simulator-verified action perturbations and no-contact replays (CureWM, WorldSimProbe), and that training on failures reduces it (CureWM, ProWorld, dWorldEval). Several evaluator papers report a single correlation on a single policy pool, and one paper reports per-failure-type correlations on one small pool (WorldFailBench). No paper found tests what this does to policy ranking as a function of how the compared policies differ. Specifically, no paper (i) compares an evaluator's ranking agreement on an arm-diverse pool and a contact-diverse pool with matched ground-truth success distributions, (ii) relates the probability of mis-ordering a policy pair to the contact share of that pair's difference while controlling for the gap size, (iii) measures the evaluator's verdict in a 2x2 design that crosses arm change with outcome change and reports a bounded index with a noise floor, or (iv) shows that a cheap contact stress test predicts an evaluator's ranking error on held-out policies better than video metrics do. One ICLR 2027 submission makes a neighboring claim (correlation does not certify sensitivity to action consequences) and could only be read as an abstract, so point (iii) in particular should be rechecked against its full text.

## 6. Search log

- 2026-12-16: initial search. Queries listed at the end of `notes/sources/lit_failures_b_and_new.md`. Not browsed directly: CoRL, NeurIPS, ICML and RSS 2026 proceedings pages (covered through arXiv and citation lists of WorldGym, Ctrl-World and WorldEval via Semantic Scholar).
