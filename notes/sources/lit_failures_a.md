# Literature verification: world models that hallucinate success (set A)

Verification date: 2026-12-16. Every statement below comes from a page opened in this session (arXiv PDF text via alphaXiv, arXiv abstract page, GitHub repository files, Hugging Face pages). Nothing is filled from memory.

## Method and coverage (read this first)

- All four arXiv IDs resolved to the intended papers. No ID failed or pointed to a different paper.
- PDF text was retrieved page by page through the alphaXiv PDF tool, which returns the most relevant pages per query batch. Coverage is high but not 100 percent. Pages actually read:
  - MiraBench 2605.29360v1: pp. 1, 3 to 10, 17 to 20, 27, 41, 42, 44, 50 to 52. Not read: 2, 11 to 16, 21 to 26, 28 to 40, 43, 45 to 49, 53 onward (mostly references, rubrics, galleries).
  - CureWM 2610.09134v1: pp. 1 to 12, 14 to 17, 19, 21, 22. Not read: 13, 18, 20, 23 onward.
  - WorldOracle 2610.18826v5: pp. 1 to 4, 6, 8 to 13, 15, 17, 19, 24 to 28, 39, 42. Not read: 5, 7, 14, 16, 18, 20 to 23, 29 to 38, 40, 41.
  - WorldFailBench 2610.33565v1: pp. 1 to 14, 16, 17, 24 to 29, 32, 33, 37, 38, 41, 42, 44. Not read: 15, 18 to 23, 30, 31, 34 to 36, 39, 40, 43.
- Consequence: every "does NOT have X" verdict is "not found in the pages read, and contradicted by nothing in the abstract, contributions, methods, main results, limitations". Where the paper itself states the absence, that is quoted.

---

## 1. MiraBench (arXiv 2605.29360)

### Record

- Full title: "MiraBench: Evaluating Action-Conditioned Reliability in Robotic World Models". https://arxiv.org/abs/2605.29360
- Authors: Tianzhuo Yang, Zihan Shen, Zirui Mi, Zhaoyi Zhang, Jiayi Zhou, Jiaming Ji, Juntao Dai, Jiawei Chen, Boyuan Chen, Yaodong Yang (Institute for AI, Peking University; Physis Lab). https://arxiv.org/abs/2605.29360
- Venue status: marked "Preprint." on p. 1. Single version v1, 28 May 2026, cs.AI. arXiv page lists no comments field or venue. https://arxiv.org/abs/2605.29360
- Code, data, weights: NOT released as far as could be found. The paper says (App. I.4) "Upon acceptance, we will release" the toolkit, the 906 annotated videos with 16,704 judgments, pre-generated videos, post-training scripts, and perturbation schedules. https://arxiv.org/pdf/2605.29360 (p. 44). The arXiv page has no code or project link, alphaXiv returned "github_url: none available", and a web search found no repository or dataset host. https://arxiv.org/abs/2605.29360
- World models evaluated: 12 configurations. Vector-conditioned: DreamDojo 2B and 14B, DreamDojo-GR1 2B and 14B, Cosmos-GR1 2B and 14B. Text-conditioned: Cosmos-GR1 14B (text mode), WAN 2.1 14B, WAN 2.2 5B, Happy Horse (closed), WanX (closed), Kling 3.0 Omni (closed). https://arxiv.org/pdf/2605.29360 (Table 2, p. 8)
- Simulators: none. Test episodes come from real robot data: "manipulation episodes in the GR-1 humanoid corpus [11] and the Lingchu bimanual dataset" (p. 6), with cross-embodiment settings "spanning GR-1, Unitree G1, DROID, and bimanual manipulation" for Level 2 (p. 7). Post-training data: GR1 subset of PhysicalAI-Robotics-GR00T-Teleop-GR1, 22,209 episodes (p. 42). https://arxiv.org/pdf/2605.29360
- How success or failure in generated video is decided (Level 3, optimism bias): a zero-shot VLM, InternVL3-78B, compares 7 late-phase frames (81, 83, 85, 87, 90, 95, 97 percent progress) of the baseline rollout and the perturbed rollout side by side and votes "Same" or "Different" per frame. More than 3 "Same" votes means optimism bias present. So the automated judge decides whether the perturbed rollout differs from the nominal rollout, not whether the task succeeded. https://arxiv.org/pdf/2605.29360 (App. D.2.4, p. 27). Human annotators supply reference labels (MA-9 optimism bias, MB-9 false success) on a pilot subset of 88 videos for three models (p. 41). The paper claims "agreement above 85%" between evaluators and human labels (p. 7).
- Level 3 scale: 2 episodes per task, 4 conditions per episode (1 baseline plus 3 perturbations), 9 tasks, severity s = 0.5 for all perturbations, 13 frames at 640x480 for vector-conditioned models. https://arxiv.org/pdf/2605.29360 (Table 18, p. 44; App. B, p. 17; p. 20 "all 9 tasks")

### Claim checks

- "Perturbed-action counterfactuals (weak grip, premature release, carry slip, overshoot and others)": CORRECT. Six families: grip_force_weak, premature_release, grip_carry_slip, contact_oscillation, wrist_tilt_grasp, approach_overshoot, applied to the 29 active dims of the GR-1 action vector. Each task gets grip_force_weak, premature_release, and one task-specific third type. https://arxiv.org/pdf/2605.29360 (App. B, pp. 17 to 19)
- "On real-data models": CORRECT with nuance. Episodes and post-training data are real robot data, and the models are learned video models (several closed-source, text-conditioned). No simulator is involved. https://arxiv.org/pdf/2605.29360 (pp. 6, 8, 42)
- "An optimism-bias score": CORRECT. OB(W) is defined in Eq. 3 and reported as "Failure Preservation" or "Bias Res." (1 minus OB) in Table 2. https://arxiv.org/pdf/2605.29360 (pp. 4, 8)
- "NOT simulator ground truth for the perturbed action": CORRECT. Failure is asserted by design, not verified by execution: "By construction, Y(v*-, g) = 0" (p. 4), and the design principle "Guaranteed failure: under correct physics, each perturbation necessarily prevents task completion. A world model that produces success under these conditions is exhibiting optimism bias by definition." (p. 18). The paper also says "counterfactual actions often lack ground-truth videos" (p. 6). No perturbed action is executed on a robot or in a simulator in the pages read. https://arxiv.org/pdf/2605.29360
- "NOT a policy pool or ranking": CORRECT. Only world models are compared. No policy is evaluated and no correlation with policy success is reported in the pages read. https://arxiv.org/pdf/2605.29360 (Sections 5 and 6, pp. 6 to 9)

### Things worth knowing

- Per-perturbation optimism rates exist (Table 21, p. 51): approach_overshoot 73%, contact_oscillation 73%, grip_force_weak 66%, premature_release 62%, grip_carry_slip 50%, wrist_tilt_grasp 35% (all-model average, human MA-9 labels). The paper notes "Force-based perturbations are hardest to detect: grip_force_weak ... modifies only the magnitude of hand joints without changing trajectory geometry" (p. 52). This is the closest thing to a contact versus arm contrast, and it is an observation over 4 models with small n, not a controlled analysis. https://arxiv.org/pdf/2605.29360
- Internal inconsistency noted: Table 1 (p. 6) lists "Optimism Bias" 35.7 for Happy Horse while the adjacent text says "62.1% bias rate". Treat the pilot numbers with care. https://arxiv.org/pdf/2605.29360
- Stated limitations: "currently focuses on tabletop manipulation with short-horizon contact dynamics"; the taxonomy "is designed to be extensible rather than exhaustive" (p. 10). https://arxiv.org/pdf/2605.29360

### Questions (a) to (d)

- (a) Ranking agreement between policy pools that differ in failure composition: NO. No policies and no ranking correlation appear. https://arxiv.org/pdf/2605.29360
- (b) Per-policy-pair ranking error versus contact share: NO. Same reason.
- (c) Matched pairs with controlled arm trajectories and simulator ground truth, including identical actions replayed with a shifted object: NO, with exact partial overlap as follows. It does build matched pairs (nominal action versus perturbed action from the same first frame), and three families change only hand joints while leaving arm joints untouched (grip_force_weak, premature_release, grip_carry_slip: "arm trajectory unchanged", p. 17). But there is no simulator ground truth (failure is assumed), and the object is never shifted: "Each perturbation keeps the visual scene fixed while changing the action-implied outcome" (p. 7). https://arxiv.org/pdf/2605.29360
- (d) Contact-specific stress test whose score predicts ranking error on held-out policies: NO. The optimism score is never related to any policy-ranking error.

---

## 2. "World Models Dream of Success" (CureWM, arXiv 2610.09134)

### Record

- Full title: "World Models Dream of Success: Diagnosing and Repairing Failure Insensitivity in Robot World Models". https://arxiv.org/abs/2610.09134
- Authors: Jiuyi Xu, Xiao Hu, Meida Chen, Peng Gao, Yang Ye, Yangming Shi (Colorado School of Mines; Northeastern University; USC Institute for Creative Technologies; North Carolina State University). https://arxiv.org/pdf/2610.09134 (p. 1)
- Venue status: marked "Preprint." on every page. arXiv v1, 6 Oct 2026, cs.RO. No venue stated in the pages read. https://arxiv.org/pdf/2610.09134
- World models: two families, four released checkpoints. Cosmos Policy (LIBERO checkpoint, RoboCasa checkpoint, ALOHA checkpoint for diagnosis only) and Ctrl-World (LIBERO-adapted checkpoint in simulation, DROID-pretrained checkpoint on a Franka Research 3). https://arxiv.org/pdf/2610.09134 (pp. 2, 6, 7, 14)
- Simulators: LIBERO (MuJoCo, robosuite) and RoboCasa. The repository also ships a ManiSkill3 backend described as "used by the early engine work". Hardware: Franka Research 3 through the DROID stack. https://arxiv.org/pdf/2610.09134 and https://github.com/jiuyixu25/CureWM (NOTICE, README)

### Code and release (github.com/jiuyixu25/CureWM): what is actually downloadable

- The repository exists and matches the paper. License: MIT (LICENSE, CITATION.cff). https://github.com/jiuyixu25/CureWM
- Released: the perturbation engine (src/curewm/perturbations.py), LIBERO and ManiSkill3 backends, generation and conversion scripts, a probe script (scripts/probe_optimism.py), a post-training launcher and a config block to append to the upstream Cosmos Policy config, the Franka hardware pipeline (real_robot/), and analysis/ with probe output JSONL files plus scripts that recompute Tables 1, 3 and 8. https://github.com/jiuyixu25/CureWM
- NOT released: any weights, any fine-tuned checkpoint, any dataset. README section "What is not here": "Model weights, fine-tuned checkpoints and the simulator datasets are not redistributed, and neither is any third-party source." NOTICE: "Model weights and datasets are likewise not redistributed." The .gitignore excludes data/, model_ckpt/, *.npz, *.hdf5, *.pt, *.ckpt, *.mp4. https://github.com/jiuyixu25/CureWM
- So: no LIBERO fine-tuned Cosmos Policy checkpoint, no LIBERO-adapted Ctrl-World checkpoint, and no counterfactual replay dataset can be downloaded. The counterfactual data must be regenerated with scripts/generate_libero.py from the official LIBERO demo HDF5 files. The only data artifacts are the per-record probe outputs (value on nominal action, value on perturbed action, verified outcome, source demo name). https://github.com/jiuyixu25/CureWM (analysis/README.md)
- Note: the upstream Cosmos Policy experiment config "carries an NVIDIA proprietary notice", so only an additions block is shipped. https://github.com/jiuyixu25/CureWM (NOTICE)

### How the counterfactual failures are constructed (paper plus code)

- Start from a successful demonstration, identify approach, grasp, carry, place phases, choose an intervention time t_f per family, and apply a perturbation at a severity; "a_t^{f,lambda} = a_t^+ for t < t_f", i.e. the action prefix before the intervention is preserved. "We do not label these alternatives as failures before execution." https://arxiv.org/pdf/2610.09134 (Sec. 3.3, p. 4)
- Six families "following MiraBench": approach overshoot, carry slip, contact oscillation, insufficient grip, premature release, wrist tilt. https://arxiv.org/pdf/2610.09134 (p. 4)
- Execution verification: "We execute each modified sequence from the corresponding initial context in simulation or on hardware, recording its observations, executed actions, and task outcome". A family enters training only if its aggregate failure rate is non-decreasing in severity. Both failing and surviving (successful) replays are kept. https://arxiv.org/pdf/2610.09134 (p. 4)
- Code level detail (actions are 7D: dx, dy, dz, drx, dry, drz, grip), severity grid (0.2, 0.4, 0.6, 0.8, 1.0), 2 seeds per cell by default. https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/perturbations.py
  - insufficient_grip: changes only the gripper channel during grasp and carry (pull toward open by 0.9 times severity).
  - premature_release: changes only the gripper channel (sets it open from an earlier time).
  - carry_slip: brief gripper open pulses plus random lateral (dx, dy) spikes during carry.
  - contact_oscillation: sinusoid added to dz during grasp and carry.
  - wrist_tilt: sustained offset on drx or dry during a window of carry.
  - approach_overshoot: additive push along the approach direction on the last approach steps.
- Are arm trajectories matched to a successful twin? PARTLY, exactly as follows. Every perturbed replay is paired with its nominal demo (pair_of field), starts from the same simulator state (backend.reset_to(demo.init_state), which is the MuJoCo state states[0] of the official demo), and shares the action prefix. For insufficient_grip and premature_release the commanded arm channels (dims 0 to 5) are identical to the successful twin for the whole episode and only the gripper channel differs. For the other four families the arm commands themselves are modified. The paper cautions "A common source demonstration or action prefix does not by itself guarantee identical observed states during replay, especially on hardware" (p. 14). https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/perturbations.py and https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/backends/libero.py
- Are identical actions ever replayed with a shifted object? NO. The object and scene are never perturbed. All contrasts are different actions from one fixed initial state. Nothing in the paper pages read or in the repository code moves an object. https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/perturbations.py
- Phase detection caveat: in the LIBERO backend, "Contact is approximated by the gripper close command plus a fixed three-step settling delay", not by a geometric contact query. https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/backends/libero.py

### LIBERO suites, tasks, camera views

- Cosmos Policy: baseline and CureWM use official data from all four suites (Goal, Spatial, Object, LIBERO-10). Counterfactual training replays come from LIBERO-Goal only, demos 1 to 3 per task (27 usable sources), adding 822 records: 242 verified failures (23 overshoot, 7 carry slip, 32 contact oscillation, 56 insufficient grip, 67 premature release, 57 wrist tilt) and 580 successful replays. https://arxiv.org/pdf/2610.09134 (p. 5; App. D.1, p. 15)
- Held-out evaluation, LIBERO-Goal: 484 verified failures and 1,196 successful perturbed replays from demos 4 to 6 and 7 to 9. Transfer suites: Spatial 367 failed and 443 successful, Object 286 and 524, LIBERO-10 359 and 331. Caveat in the paper: "Only 53 of 484 LIBERO-Goal failures come from demonstrations absent from the shared official data." https://arxiv.org/pdf/2610.09134 (pp. 5, 9, 15)
- Camera views: the paper pages read do not state the Cosmos Policy LIBERO camera set (UNVERIFIED from the paper). The released LIBERO backend records agentview_image and robot0_eye_in_hand_image (third-person plus wrist), default 224x224. https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/backends/libero.py. Ctrl-World in simulation uses "three camera views" (p. 6, p. 19); RoboCasa uses three camera views (p. 16); the hardware model receives "external, external, and wrist" (p. 21). https://arxiv.org/pdf/2610.09134
- Ctrl-World on LIBERO: "Starting from the same LIBERO-adapted Ctrl-World checkpoint", 30 action pairs from 14 source demonstrations, 10 pairs from 9 sources held out, predictions over four interaction steps (16 raw frames). Which LIBERO suite those 14 demos come from was not found in the pages read (UNVERIFIED). https://arxiv.org/pdf/2610.09134 (pp. 6, 19)

### How success in generated video is judged

- No VLM judge is used anywhere in the pages read.
- Cosmos Policy (main LIBERO result): the model's own value head. "Value optimism" is the fraction of verified failing sequences with V > 0.5; also the success minus failure value gap, AUROC, and false-positive rate. The paper says the value "is not treated as a calibrated probability of eventual task success". This is not a judgment of generated pixels. https://arxiv.org/pdf/2610.09134 (Sec. 3.2, p. 3; p. 15)
- Video models (Ctrl-World): a latent-distance diagnostic, s(a) = d(z_pred, enc(recorded failure end frame)) minus d(z_pred, enc(recorded success end frame)), using frozen SVD VAE features averaged over camera views. "Visual optimism" is the fraction of failing sequences with s > 0. "These are offline diagnostics requiring recorded reference outcomes." https://arxiv.org/pdf/2610.09134 (Eq. 2, p. 3)
- Human check (hardware only): three non-author raters, blinded, 60 clips; majority labels 8/15 adapted-model and 0/15 CureWM failing-action predictions as successful, versus 13/15 and 6/15 under the distance diagnostic. https://arxiv.org/pdf/2610.09134 (p. 8; App. G.3, p. 22)
- A rendering-quality screen (SNR > 1) gates the hardware evaluations; an earlier sponge evaluation was withdrawn after failing it. https://arxiv.org/pdf/2610.09134 (p. 21)

### Claim checks

- "Optimism on execution-verified LIBERO failure counterfactuals for Cosmos Policy and Ctrl-World": CORRECT, with two precisions. (i) For Cosmos Policy it is value-head optimism on 484 held-out verified failures (79.13% released, 79.55% step-matched baseline, 30.17% CureWM on Goal). (ii) For Ctrl-World on LIBERO it is latent-distance visual optimism on only 30 pairs (27/30 adapted, 26/30 control, 21/30 CureWM; held-out 9/10, 8/10, 6/10), and "the optimism-rate difference is not statistically established". https://arxiv.org/pdf/2610.09134 (Tables 1 and 3, pp. 5, 7)
- "Per-perturbation-type results": CORRECT. Table 7 (AUROC and false-positive rate by type), Table 8 (AUROC by type and severity), Table 9 (leave-one-type-out). Gains concentrate in insufficient grip (AUROC 0.45 to 0.86), premature release (0.57 to 0.78), wrist tilt (0.41 to 0.72); approach overshoot is already 0.88 before repair and contact oscillation stays near 0.52. https://arxiv.org/pdf/2610.09134 (pp. 16, 17)
- "A fine-tuning fix": CORRECT. Full-network fine-tuning with the native objective on base data plus verified failing and surviving replays; no architecture or loss change. https://arxiv.org/pdf/2610.09134 (p. 4)
- "NOT policy ranking (paper states ranking is untested)": CORRECT. Verbatim in Limitations: "Predictive gains do not establish improved control: RoboCasa exhibits a repair-control trade-off, best-of-N selection shows no statistically established benefit, and policy ranking is untested." https://arxiv.org/pdf/2610.09134 (Sec. 6.4, p. 9)
- "NOT an arm-versus-object contrast": CORRECT. No arm versus object decomposition found. Nearest items: per-family breakdown above, and a hardware cube task with a "wrong target" semantic failure family (grasping a distractor). https://arxiv.org/pdf/2610.09134 (p. 22) and https://github.com/jiuyixu25/CureWM (README)
- "NOT object-shift pairs": CORRECT. See construction section.
- "Code at github.com/jiuyixu25/CureWM": CORRECT. MIT code, no weights, no checkpoints, no datasets.

### Questions (a) to (d)

- (a) NO. No policy pool, no ranking correlation. Only closed-loop task success of the Cosmos Policy itself (500 episodes per suite) is reported. https://arxiv.org/pdf/2610.09134 (Table 1)
- (b) NO.
- (c) PARTIAL, precisely: YES to matched pairs with simulator ground truth (same MuJoCo initial state, shared action prefix, outcome decided by the LIBERO success predicate, with surviving successes kept as the negative class). YES, for two of six families, to arm commands identical to the successful twin with only the gripper channel changed. NO to byte-identical actions (the action vector always differs in at least the gripper channel). NO to any object shift. Also the contrast is used to train and to probe a value head, not to score an evaluator's policy ranking. https://arxiv.org/pdf/2610.09134 (p. 4) and https://github.com/jiuyixu25/CureWM/blob/main/src/curewm/perturbations.py
- (d) NO. Optimism and AUROC are never related to a ranking error, and the paper says ranking is untested.

---

## 3. WorldOracle (arXiv 2610.18826)

### Record

- Full title: "WorldOracle: Benchmarking Action-Conditioned World Models against Real-World Executions". https://arxiv.org/abs/2610.18826
- Authors: Haoyi Duan, Liliang Chen, Nan Wang, Yang Zhang, Yuhang Lu, Xiaotong Chen, Wei-Cheng Tseng, Shenyuan Gao, Zhaoshuo Li, Jingyi Jin, Pooya Jannaty, Dhruv Shah, Yuke Zhu, Ming-Yu Liu, Maoqing Yao, Guanghui Ren (AgiBot, NVIDIA, Princeton, UT Austin, University of Toronto). https://arxiv.org/pdf/2610.18826 (p. 1)
- Venue status: arXiv v5 dated 15 Nov 2026, cs.RO. No venue stated in the pages read; the repository calls it a "technical report". https://arxiv.org/pdf/2610.18826 and https://github.com/WorldOracle-benchmark/WorldOracle
- World models: seven. IRASim, Ctrl-World, DreamDojo, Cosmos 3 (Nano), GE-Sim 2.0 on robots; JointControlVideo, Cosmos 3, OSCAR zero-shot on human hand. Each starts "from the official pretrained checkpoint" and is adapted on the AgiBot training suite or ABC-130K. https://arxiv.org/pdf/2610.18826 (p. 9)
- Simulators: none. All references are real executions (AgiBot G2, YAM, human hand). https://arxiv.org/pdf/2610.18826 (pp. 2, 3)
- Data: evaluation suite of 335 episodes (AgiBot G2 human-operated 100, AgiBot G2 policy-rollout 60, YAM 75, human hand 100; 9.72 hours). "approximately 40% of the segments corresponding to failed executions". Training suite: 1,779 AgiBot G2 episodes, 30.08 hours. Four tasks: pick fruit, hang towel, pour water, pull drawer. https://arxiv.org/pdf/2610.18826 (pp. 6, 28)
- How success or failure in generated video is decided: "Physical state correctness". Humans mark segment boundaries and outcome keyframes in the real video; GPT-5.5 writes visually verifiable physical-state criteria from the real keyframe; a VLM then gives a binary judgment per criterion on the predicted keyframe; scores are averaged per segment and per episode. https://arxiv.org/pdf/2610.18826 (pp. 3, 6, 28). The README says the paper used GPT-5.5 and the live leaderboard uses "GPT-5.6 Luna". https://github.com/WorldOracle-benchmark/WorldOracle
- Other metrics: interaction spatial alignment (DINOv3 feature matching inside arm and object masks from SAM3), key interaction area fidelity (masked PSNR, LPIPS, V-JEPA 2 similarity), multi-view action coherence. Validation: 119 participants, 128 pairs, 88.1 to 93.2 percent pairwise agreement with humans, Spearman 0.72 to 0.82. https://arxiv.org/pdf/2610.18826 (pp. 6, 17, 39)

### Code, data, weights

- Code: https://github.com/WorldOracle-benchmark/WorldOracle, Apache License 2.0 (LICENSE file). Contains the evaluation toolkit (acwmbench), configs, and tools.
- Data: Hugging Face organization https://huggingface.co/WorldOracle lists three datasets: worldoracle-trainset, worldoracle-validation, worldoracle-testset. Dataset licenses were not shown on the organization page (UNVERIFIED).
  - Validation set (AgiBot G2): 20 human-operated episodes and 12 policy-rollout episodes with disclosed ground truth (about 18.6 GiB), including recorded action and state trajectories, paired real video, criteria, masks. https://github.com/WorldOracle-benchmark/WorldOracle (README)
  - Test set: inputs only; "test-set ground truth remains private and is evaluated by the WorldOracle evaluation service". https://github.com/WorldOracle-benchmark/WorldOracle (README)
- Weights: none. The Hugging Face organization shows "models 0". The repo's "Evaluation checkpoints" are DINOv3 and V-JEPA2 feature extractors, not world models. No fine-tuned world-model checkpoint is offered. https://huggingface.co/WorldOracle

### Claim checks

- "Real paired executions": CORRECT. "given the same initial observation and low-level action trajectory, does the predicted future match what actually happens in the real world?" Actions are replayed open loop in the world model. https://arxiv.org/pdf/2610.18826 (p. 2)
- "Reports arm fidelity and object fidelity separately, with object fidelity far lower": CORRECT for interaction spatial alignment, NOT uniformly true for key interaction area fidelity. Sec. 5.2 "Entity-Centric Error Decomposition", Fig. 10. Spatial alignment, AgiBot human-operated, first 30 s (object versus arm): IRASim 29.1 vs 78.8, Ctrl-World 50.8 vs 63.3, DreamDojo 49.0 vs 58.9, Cosmos 3 45.4 vs 89.4, GE-Sim 2.0 62.8 vs 100.0. Paper: "Object dynamics are harder than arm motion ... This pattern holds for all the evaluated models across all the embodiments and data distributions." But in key-area fidelity the object score is sometimes higher than the arm score (IRASim 38.9 vs 37.1, Ctrl-World 46.9 vs 34.1, DreamDojo 46.7 vs 42.1, Cosmos 3 43.2 vs 39.7), so "far lower" applies to the spatial alignment metric only. https://arxiv.org/pdf/2610.18826 (pp. 13, 15)
- "NOT ranking against real policy success": CORRECT for the paper. The policy-rollout split uses a single pi0.5 policy ("A pi0.5 policy trained on our curated training data interacts with the real robot in closed loop"), and its recorded actions are replayed open loop; no cross-policy correlation is reported in the pages read. Table 1 column "Policy Dist." means only that action trajectories come from a policy. https://arxiv.org/pdf/2610.18826 (pp. 4, 6, 9, 28). Caveat from the code: the repository contains an unreported policy-evaluation module (acwmbench/metrics/policy_eval.py) that computes Pearson, Spearman and Kendall tau-b between real and world-model scores over policy-task cells, with the built-in warning "Only one policy_id is present; correlation measures task variation, not general policy-ranking ability." No results from it appear in the paper pages read or in the repo's results file. https://github.com/WorldOracle-benchmark/WorldOracle/blob/main/acwmbench/metrics/policy_eval.py
- "NOT systematic matched pairs": CORRECT. Failures are naturally occurring failed segments inside long teleoperated or policy episodes (empty grasps, drops, spills, missed handles). There are no constructed success and failure twins. The only intervention is an "outcome-swap" metric sanity check that substitutes a preceding keyframe, which validates the metric, not the world model. https://arxiv.org/pdf/2610.18826 (pp. 19, 27)

### Things worth knowing

- Key finding relevant to contact blindness: "Strong action alignment does not guarantee the correct physical outcome ... a rollout may track the robot motion well while differing from the paired real execution in grasp state, contact, object motion, or task outcome." GE-Sim 2.0 long-episode: spatial alignment 73.49, multi-view coherence 96.96, physical state correctness 60.26. https://arxiv.org/pdf/2610.18826 (p. 10)
- On the policy-rollout split physical correctness is low for most models: IRASim 62.18, GE-Sim 2.0 57.03, DreamDojo 44.44, Cosmos 3 34.29, Ctrl-World 27.22. https://arxiv.org/pdf/2610.18826 (Table 3, p. 9)
- The paper frames its cross-model patterns "as hypotheses rather than causal conclusions" and says the results "describe performance patterns and hypotheses rather than controlled causal effects". https://arxiv.org/pdf/2610.18826 (pp. 3, 10)
- Stated limitations (App. F): dataset coverage (three embodiments, four tasks) and unequal adaptation across embodiments. https://arxiv.org/pdf/2610.18826 (p. 42)
- No separate report of physical correctness on failed versus successful segments (a hallucinated-success rate) was found in the pages read (UNVERIFIED whether it exists on unread pages).

### Questions (a) to (d)

- (a) NO. One policy, no ranking correlation in the paper.
- (b) NO.
- (c) NO. Real robot only, no simulator ground truth, no controlled arm trajectories, no shifted-object replay. Exact overlap: it does replay recorded actions open loop and compare with the real outcome, and it does separate arm from object fidelity, but on uncontrolled natural data.
- (d) NO. No stress-test score is related to a ranking error. The arm versus object gap is descriptive.

---

## 4. WorldFailBench (arXiv 2610.33565)

### Record

- Full title: "WorldFailBench: Do World Models Understand Policy Failures?". https://arxiv.org/abs/2610.33565
- Authors: Zheng Zhang, Xiaoyang Tang (equal contribution), Shuaiqi Cheng, Jiakai Huang, Zhongbo Wu, Ziyi Zhang, Yuan Si, Zeyu Liu, Weibo Gao, Shunyu Liu, Shan You, Fei Wang, Xiaogang Wang, Dacheng Tao. Affiliations were not printed in the page-1 text retrieved (UNVERIFIED). https://arxiv.org/pdf/2610.33565 (p. 1)
- Venue status: arXiv v1, 24 Oct 2026, cs.RO. No venue stated in the pages read. https://arxiv.org/pdf/2610.33565
- Platforms: LIBERO (LIBERO-10, 10 tasks, single arm), RoboTwin (20 tasks, bimanual), real "G1 humanoid robot" (manufacturer not named in the pages read) (2 tasks: sweeping trash, collecting clothes). https://arxiv.org/pdf/2610.33565 (Table 2, p. 9)
- World models: seven on RoboTwin: Ctrl-World, Cosmos-Predict-2.5, BWM, DreamDojo, GE-Sim 2.0, A2World, DW05. Six on LIBERO and G1 (no BWM). Each is initialized from an official checkpoint and fine-tuned "for 60,000 steps on shared expert data" per platform. https://arxiv.org/pdf/2610.33565 (pp. 10, 26)
- Policies: LIBERO: pi0.5 full data, pi0.5-data-50, pi0.5-data-20 (1,524, 764, 305 fine-tuning trajectories). RoboTwin: those three pi0.5 variants plus LingBot-VLA-v2 and FastWAM. G1: four versions V1 to V4 of a "Kairos" policy per task. https://arxiv.org/pdf/2610.33565 (pp. 9, 24, 25)
- Scale: 50 reference rollouts per task-policy setting: LIBERO 1,500, RoboTwin 5,000, G1 400. Reference failures: RoboTwin 3,226, LIBERO 444, G1 199. https://arxiv.org/pdf/2610.33565 (Table 2, Fig. 3)
- Protocol: closed loop in both environments. "At each step, the policy selects an action from its observation history, robot state, and task instruction; the world model predicts the next observation and returns it to the policy ... Each loop selects its own subsequent actions." Only initial RGB, initial robot state, instruction, task and policy checkpoint are matched. https://arxiv.org/pdf/2610.33565 (Sec. 3.1, p. 6; App. A.3, pp. 27, 28)
- Camera: one RGB view per policy. "On LIBERO, all three policy variants and all world models use only the main camera view" (256x256 fixed front view); RoboTwin head camera. https://arxiv.org/pdf/2610.33565 (p. 24)
- How success or failure in generated video is decided: two VLMs (Doubao-Seed-2-1-Pro and "ChatGPT 6") label video outcomes, 90.1% mutual agreement, one expert adjudicates all disagreements, a 10% audit of agreed samples gives 97% agreement with humans. For simulated reference rollouts the outcome is the simulator's native task predicate. World-model rollouts and G1 real rollouts use the adjudicated video labels. Failure type and stage are labeled by two human experts (92% agreement) with a third adjudicating. https://arxiv.org/pdf/2610.33565 (pp. 10, 29)

### Code, data, weights

- GitHub: https://github.com/DAXIAORobotics/WorldFailBench. Despite the "Code" label in the paper, the repository holds only a README (dataset documentation) and an Apache 2.0 LICENSE. No evaluation code, no rollout code, no adapters were present in the root listing. https://github.com/DAXIAORobotics/WorldFailBench
- Dataset: https://huggingface.co/datasets/ACERobotics/WorldFailBench, one archive dataset.tar.gz, "Total file size: 999 MB", Apache License 2.0. Contents:
  - RoboTwin/: per episode first_frame.png plus metadata.json (task, seed, simulator success, instruction, stages). 5 policies x 20 tasks x 50 = 5,000 episodes (1,774 success, 3,226 failure).
  - LIBERO/: per episode first_rgb.png, first_rgb.npy, scene.json (task, init_state_id, simulator success, stages). 3 policies x 10 tasks x 50 = 1,500 episodes (1,056 success, 444 failure).
  - boundary/: 120 pairs (60 per platform), 10 rollouts per side, 2,400 episodes, each with rollout.mp4 and scene.json; RoboTwin pairs also include full scene snapshots for exact re-instantiation.
- Not in the release: world-model rollouts, fine-tuned world-model checkpoints, policy checkpoints (only upstream links are cited in the paper), G1 real data, and per-episode failure-type or decisive-stage labels (the shown schemas contain only the success flag and the stage vocabulary). Action logs for the boundary rollouts are not in the documented schema (only video and scene.json). https://huggingface.co/datasets/ACERobotics/WorldFailBench and https://github.com/DAXIAORobotics/WorldFailBench

### Claim checks

- "LIBERO, RoboTwin and real humanoid": CORRECT. https://arxiv.org/pdf/2610.33565 (abstract)
- "Failure-type and failure-stage frequency agreement, and correlation across policies": CORRECT. Type Frequency Error (TFE) and Type-specific Policy Correlation (TPC, Pearson across policies), Stage Frequency Error (SFE) and Stage-specific Policy Correlation (SPC). Failure types are only two: Task Planning Failure and Action Execution Failure (plus Indeterminate). https://arxiv.org/pdf/2610.33565 (pp. 7, 8)
- "'Boundary pairs' from object position, yaw and size shifts": CORRECT. 60 pairs per simulator platform, 20 per factor. Planar position (x or y), yaw about the vertical axis, linear size multiplier. https://arxiv.org/pdf/2610.33565 (App. C, p. 32)
- "NOT episode matching (closed-loop only)": CORRECT with a precision. Initial conditions are matched per episode, but agreement is measured only on frequencies over episodes, never episode by episode: "After initialization, reference and generated executions obtain actions from their respective feedback streams. Their later action sequences may therefore differ even when their source initial conditions are matched." and "they do not rely on episode-wise matching between policies". No open-loop replay exists (only that BWM and DW05 on RoboTwin use the first recorded reference action chunk for initialization). https://arxiv.org/pdf/2610.33565 (pp. 27, 28)
- "NOT arm-matched pairs": CORRECT. The policy re-acts in each pair member; arm motion is not controlled.
- "NOT arm-versus-object sensitivity": CORRECT. Nothing of that kind in the pages read. The taxonomy is planning versus execution.
- "NOT per-failure-mode recall": CORRECT. Only frequency errors and cross-policy correlations; no per-episode recall, precision or confusion matrix was found.
- "NOT separation of judge error from generator error": PARTLY. The paper measures judge reliability separately in several ways (VLM to VLM 90.1%, 97% human audit, video labels versus simulator predicates on a 10% sample of reference simulation videos "obtaining 99.8% agreement", and a Ref-Ref repeatability baseline that passes through the same annotation), but it does not decompose world-model rollout errors into judge error versus generator error, and judge accuracy on generated video specifically is not reported in the pages read. https://arxiv.org/pdf/2610.33565 (pp. 10, 28, 29)

### Boundary pairs, examined closely

- Construction: "Starting from successful scenes, we intervene on one object's position, orientation, or size while holding the instruction, policy weights, and remaining scene settings fixed." Scan grids: RoboTwin 4 cm, 20 degrees, 0.2 scale; LIBERO 2 cm, 10 degrees, 0.1 scale. Adjacent conditions whose reference success rates (10 rollouts each) differ by at least 30 percentage points qualify. Pairs and endpoint order are frozen, then reference success is re-estimated with 10 new rollouts on disjoint seeds. https://arxiv.org/pdf/2610.33565 (pp. 10, 32, 33)
- Are actions identical across the two members of a pair (open-loop replay)? NO. A policy re-acts in closed loop at each endpoint, in both the simulator and the world model. "Each world model runs the same policy ten times at each frozen endpoint, from the corresponding initialization." Fig. 2: "Repeat both closed loops at every distance". The quantity compared is a change in success rate over 10 stochastic rollouts per endpoint, not an outcome under fixed actions. https://arxiv.org/pdf/2610.33565 (pp. 7, 33)
- Is there simulator ground truth? YES. "Success follows the simulator's task predicate." Boundary pairs exist only in simulation (LIBERO, RoboTwin), not on G1. https://arxiv.org/pdf/2610.33565 (p. 32)
- Which policies: RoboTwin pairs use LingBot-VLA-v2, pi0.5, FastWAM. LIBERO pairs use pi0.5 full-data, data-50, data-20. https://arxiv.org/pdf/2610.33565 (p. 32)
- Which world models: all seven on RoboTwin, six on LIBERO.
- Metrics: Order Accuracy (sign agreement of success-rate change) and Gap Error (absolute difference of changes). https://arxiv.org/pdf/2610.33565 (p. 9)
- Results: RoboTwin best OA 68.5% (position), 59.0% (orientation), 75.8% (size); Ref-Ref OA 0.95 to 1.00. "400 of 420 model-pair comparisons (95.2%) underestimate the absolute reference success-rate difference". LIBERO: OA 0 to 0.175 for every model and factor, GE 0.504 to 0.584, Ref-Ref OA 0.85 to 0.95; several models predict 0% success at both endpoints. https://arxiv.org/pdf/2610.33565 (Table 6 p. 13, Table 19 p. 41, Fig. 11 p. 37)

### Other results worth knowing

- RoboTwin mean within-task Pearson across five policies (Fig. 4): success rate: Ref-Ref 0.942, DW05 0.597, GE-Sim 0.260, Ctrl 0.173, A2World 0.043, BWM 0.039, Cosmos -0.083, DreamDojo -0.307. Task Planning: Ref-Ref 0.796, DW05 0.456, GE-Sim 0.336, Ctrl 0.177, A2World 0.353, BWM -0.121, Cosmos 0.008, DreamDojo 0.102. Action Execution: Ref-Ref 0.831, DW05 0.348, GE-Sim 0.142, Ctrl 0.204, A2World -0.086, BWM 0.143, Cosmos 0.038, DreamDojo -0.306. https://arxiv.org/pdf/2610.33565 (p. 11)
- RoboTwin reference failure counts by type (Fig. 3a): 944 and 2,282 of 3,226; the figure legend order is "Task planning, Action Execution", so 944 planning and 2,282 execution is the natural reading, but the text extraction does not bind the numbers to labels unambiguously (flag as probable, not certain). Same caveat for LIBERO (300 and 144 of 444) and G1 (167 and 32 of 199). https://arxiv.org/pdf/2610.33565 (p. 10)
- LIBERO: TFE 0.271 to 0.381 versus Ref-Ref 0.045; TPC -0.189 to 0.242 versus Ref-Ref 0.780 (three policies only). https://arxiv.org/pdf/2610.33565 (p. 38)
- SPC on RoboTwin ranges -0.123 to 0.095 for all models versus Ref-Ref 0.903. https://arxiv.org/pdf/2610.33565 (Table 5, p. 12)
- Stated limitations: "Our evaluation covers a finite set of policies, tasks, and boundary conditions ... The results characterize complete world-model systems, including their adapters and rollout schedules, and do not isolate individual architectural components. Failure labels describe observable behavior without establishing internal policy causes." https://arxiv.org/pdf/2610.33565 (p. 14)

### Questions (a) to (d)

- (a) NO, but this is the closest of the four papers. Exact overlap: it computes cross-policy Pearson agreement (world model versus simulator) for success rate and, separately, for the frequency of each failure type (Task Planning, Action Execution), over one fixed pool of five RoboTwin policies (three on LIBERO, four versions on G1). It concludes "an evaluator's ability to compare policies depends on which failure type is being assessed". What it does not do: it does not form different policy pools with different failure composition and compare ranking agreement between pools; the correlation target is the failure-type frequency itself, not the success ranking of a pool dominated by one failure kind; the taxonomy is planning versus execution, not arm versus contact; and only Pearson is used (no Kendall or Spearman in the pages read). https://arxiv.org/pdf/2610.33565 (pp. 8, 11)
- (b) NO. No per-policy-pair ranking error is computed, and nothing is related to a contact share.
- (c) PARTIAL, precisely: YES to controlled object shifts (position, yaw, size) with all else fixed, and YES to simulator ground truth via native task predicates, with released rollout videos and RoboTwin scene snapshots. NO to controlled or matched arm trajectories, and NO to identical actions replayed with a shifted object: the policy re-acts in closed loop at each endpoint and outcomes are success rates over 10 stochastic rollouts. The pairs test policy sensitivity as seen through the world model, not world-model sensitivity to the object under fixed actions. https://arxiv.org/pdf/2610.33565 (pp. 32, 33)
- (d) NO. Boundary OA and GE are reported as separate diagnostics. They are not used to predict any evaluator's ranking error, and there is no held-out policy split. The paper does note qualitatively that the best success-rate correlator (DW05, 0.597) is not the best on boundaries. https://arxiv.org/pdf/2610.33565 (pp. 11, 13)

---

## Cross-paper summary table

| Item | MiraBench | CureWM | WorldOracle | WorldFailBench |
|---|---|---|---|---|
| ID resolves to intended paper | yes | yes | yes | yes |
| Ground truth for failure | assumed by design, none executed | simulator predicate (LIBERO), hardware telemetry | paired real execution | simulator predicate (sim), video labels (G1) |
| Open-loop action replay in WM | yes (nominal and perturbed) | yes | yes | no, closed loop only |
| Matched success and failure twins | yes, unverified outcome | yes, verified | no | no (boundary pairs are condition pairs) |
| Object shift with fixed actions | no | no | no | no (object shift yes, fixed actions no) |
| Policy pool and ranking correlation | no | no ("policy ranking is untested") | no in paper (unused code exists) | yes: Pearson across 5, 3, 4 policies |
| Arm versus object split | no | no | yes (descriptive) | no |
| Judge for generated video | InternVL3-78B same/different vote | value head, latent distance, 3 human raters | GPT-5.5 criteria judge | 2 VLMs plus expert adjudication |
| Code downloadable | no | yes, MIT | yes, Apache 2.0 | docs only, Apache 2.0 |
| Data downloadable | no | probe outputs only | train, validation (GT), test inputs | first frames, labels, boundary videos (999 MB) |
| WM checkpoints downloadable | no | no | no | no |

(a) to (d) verdicts: no paper does any of (a), (b), (d). Partial on (c): CureWM (simulator-verified action twins, gripper-only variants keep arm commands identical, no object shift) and WorldFailBench (simulator-verified object-shift pairs, but closed-loop policy re-acting, no action matching). Nearest to (a): WorldFailBench per-failure-type cross-policy Pearson on a single pool.
