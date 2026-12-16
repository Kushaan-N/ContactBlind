# Decision log

Every design choice the spec left open, with one line of reasoning (ground rule 13).
Dates are absolute. "Spec" means Spec v2 as pasted by Kushaan on 2026-12-16.

## 2026-12-16: rulings on spec conflicts (Kushaan: "do what you think is optimal")

| # | Topic | Decision | Reason |
|---|---|---|---|
| D1 | Video counts exceed caps (Sections 7 and 7.1) | Caps are binding. Video counts are rescaled after the pilot measures real cost per video. The H5 extra configurations run a fixed stress-test subset of the pairs (target about 120 pairs), not the full pair set. The Mode R replay sample for E2 is the first thing to shrink (30 down to about 15 episodes per policy per task). The rescaled table goes to Kushaan before the main run. | The spec says caps are hard and counts are a guess. The stress test is meant to be cheap (under 2 GPU-hours), so a subset is also what gets released. |
| D2 | J-VLM: source-paper judge versus local open VLM (4.2 versus 7.1) | The confirmatory J-VLM is one local open VLM, the same for every evaluator, pinned by revision hash. If a source paper used an API judge, it is run on a capped random subsample as a robustness check and logged in `notes/protocol_deviations.md`. | One judge across evaluators keeps the generator comparison clean, and stays inside the 100 USD API cap. |
| D3 | Storage (rule 12 versus scratch policy) | `results/rollouts` is a symlink to the scratch workspace `contactblind` (path in env var `CB_SCRATCH`). Scores, judge outputs, pair tables, logs and the hand-labeled video subset are written under `results/` on /work. Videos are regenerable from seeds and configs. | Scratch has no recovery, so everything that a number in the paper depends on lives on durable storage. |
| D4 | E1 cannot test H3a | E1 runs four confirmatory tests (H1, H2, H3b, H4) with Holm over four. | E1 never runs Pool N (Section 7). |
| D5 | OP arm-change generator (5.4 versus 5.3) | Failing OP pairs use the AD generators (truncation, redirect, freeze at two different settings). Succeeding OP pairs use detour, speed and approach-direction changes, sampled so their mean d_arm distribution matches the AD pairs' distribution (matched by quantile bins). S_arm is reported for each subset and pooled. The pooled value is the one in SI. | AD generators fail by design, so they cannot produce succeeding OP pairs. Matching the distance distribution keeps the like-with-like intent. |
| D6 | NN floor size (5.5 versus 8.4) | An NN pair is one condition evaluated twice with two independent full-size sample sets (same K seeds, disjoint Monte Carlo sampling seeds). | Half-splits are noisier than the full-size OP differences they are subtracted from, which would bias S_arm and SI downward. |
| D7 | Pair definition (Section 2) | A pair is two conditions on the same task and the same seed list. For object-shift pairs the seed fixes everything except the edited object pose. For NN pairs the two members are the same condition (D6). | Rewording only. |
| D8 | Granularity at K = 5 | K and M for pairs are set in prereg_v1 from pilot variance. "Matched within 5 points" is kept as written. Brier score is the primary per-episode metric. ECE is reported with M stated. | At K = 5 the ground-truth gap can only be 0.8 or 1.0, so matching is exact by construction. Whether to raise K is a budget question for the pilot. |
| D9 | H4 and J-track | H4 is defined for the J-VLM verdict only. | J-track defines the shown outcome, so it has no judge error by construction. |
| D10 | H5 power | No design change. H5 stays exploratory and its interval is reported as is. | Flagged to Kushaan as low powered (tau on about 7 held-out policies). |
| D11 | "Across evaluators" claims | Stated per hypothesis, over the evaluators that can test it. H3a can replicate only on E2-M. | Follows from D4. |
| D12 | SI units | SI is computed as specified (S_obj normalized by the ground-truth gap, S_arm raw). A variant with unnormalized S_obj is reported in the appendix. | Gaps are near 1 by the 80% rule, so the two are close. |

## 2026-12-16: rulings on open assumptions

| # | Topic | Decision | Reason |
|---|---|---|---|
| D13 | Which judge is confirmatory | J-VLM. J-track results are reported next to it as a robustness check for H1, H2, H3a, H3b. | An evaluator as used in practice has a VLM judge. |
| D14 | H2 decision rule | H2 is supported if the 95% bootstrap lower bound of SI exceeds 0.5. | The spec gives a prediction but no rule. |
| D15 | HID pairs | The two members use independent sampling seeds. | With shared seeds, byte-identical inputs give all ties and 0.5 by construction, so the control could not fail. Independent seeds exercise the whole pipeline. |
| D16 | E2-M reporting | CD results for E2-M are split into construction methods seen in training and the held-out method. | The held-out method is the generalization test. |
| D17 | Pilot task reuse | The pilot task may be in the main run with disjoint seeds. | Rule 6 restricts data and seeds, not tasks. |
| D18 | H3a pool | All of Pool N, including the held-out third. | H3a is not stress-test design. |
| D19 | Mode C observations | The evaluator must generate every camera view the policy consumes. Proprioception is integrated from the commanded actions. Policies whose inputs the evaluator cannot supply are excluded from Mode C and listed. | Confirmed by Kushaan on 2026-12-16. |
| D20 | Wrappers in Mode C | Wrappers are functions of the policy's action stream only (for example shift the gripper channel by n steps, add an offset in a window anchored on the first gripper-close command). | There is no simulator state inside the evaluator, and the wrapper must apply identically in both places (Section 6.1). |
| D21 | "Precision on successes" (8.3) | Implemented as `success_hit_rate`: fraction of true successes called successes, as the spec defines it. | The spec's definition is a true positive rate. The function name says what is computed. |
| D22 | Evaluator ties in H3a | A policy pair with equal evaluator scores and a non-tied ground truth counts as D = 0.5. | Consistent with ties counting one half in Section 8.2. |
| D23 | H3a logistic fit | Newton fit with a ridge of 1e-4 on non-intercept coefficients. | Keeps bootstrap replicates finite under separation. The ridge is negligible at the planned sample size. |
| D24 | Bootstrap p-values | One-sided bootstrap p (share of replicates at or below the null, plus-one corrected) feeds Holm. Intervals and effect sizes are always reported with it. | Section 9 asks for Holm but does not say where p-values come from. |

## 2026-12-16: infrastructure

| # | Topic | Decision | Reason |
|---|---|---|---|
| D25 | Slurm account | `pi_donghyunkim_umass_edu`. | The repo lives under that PI's /work directory. Other associations exist (hzamani, sniekum) and are not used. |
| D26 | Job submission | Claude submits jobs without asking (Kushaan, 2026-12-16: "u are allowed to submit jobs. just be smart about it"). The spec's cost gate (rule 4) and the per-line caps still apply. | The user lifted the cluster default, not the spec's budget rules. |
| D27 | Scratch | Workspace `contactblind` at `/scratch4/workspace/knaskar_umass_edu-contactblind`, allocated 2026-12-16 for 30 days (expires 2027-01-15, must be extended with `ws_extend contactblind 30`). Holds venvs, caches, datasets, checkpoints, generated videos. | User's global storage rule. |
| D28 | Environments | One environment per role with a lockfile under `envs/<name>/`. `analysis` (Python 3.11, CPU) is first. Built with uv. | Rule 11. |
| D29 | Node type for ground truth | All simulator ground truth runs on Intel CPU nodes (`--constraint=intel`). | Determinism test: Intel types agree bit for bit, AMD EPYC differs (results/phase1/determinism/). |
| D30 | Software pins for the simulator | Python 3.8.20, MuJoCo 3.2.3, robosuite 1.4.1, numpy 1.22.4, LIBERO commit 8f1084e. | MuJoCo below 3.4 because init states settle differently from 3.4.0 on (LIBERO issue 141). Versions follow the openpi LIBERO lock. |
