# World-model policy evaluators: primary-source verification

Verification date: 2026-12-16. Every fact below is followed by the URL of the page it was read from. Verdicts: CORRECT, WRONG, PARTLY, UNVERIFIED. "Not stated" means the page was opened and the item is absent. All five arXiv IDs resolved to the expected papers.

Reading method: arXiv PDFs were read through the alphaXiv PDF reader (returns the most relevant pages, not always every page), project pages and READMEs through a web fetcher that summarizes the page, GitHub metadata through the `gh` API, and Hugging Face through the Hub API. Where a paper page was not returned by the reader, the item is marked UNVERIFIED instead of inferred.

Criteria (a) to (d) used in every section:
- (a) compares ranking agreement between policy pools that differ in failure composition (arm failures vs contact failures)
- (b) relates per-policy-pair ranking errors to the contact share of the difference between the two policies
- (c) runs matched pairs with controlled arm trajectories and simulator ground truth, including identical actions replayed with a shifted object
- (d) shows a contact-specific stress test whose score predicts ranking error on held-out policies

---

## 1. WorldGym (arXiv 2506.00613)

### Identity
- Full title: "WorldGym: World Model as An Environment for Policy Evaluation". https://arxiv.org/abs/2506.00613
- Authors: Julian Quevedo, Ansh Kumar Sharma, Yixiang Sun, Varad Suryavanshi, Percy Liang, Sherry Yang (Stanford, NYU, Google DeepMind). Claimed author list: CORRECT. https://arxiv.org/abs/2506.00613
- Venue: ICLR 2026 poster. Claimed ICLR 2026: CORRECT. The ICLR virtual site lists it as a "2026 Poster" with OpenReview forum id hidBHy1CAw. https://iclr.cc/virtual/2026/poster/10008029
- Caveat: the latest arXiv version (v3, 30 Sep 2025) still carries the header "Preprint. Under review." https://arxiv.org/abs/2506.00613

### Claims
- "Autoregressive action-conditioned video model, Monte Carlo rollouts, VLM judge": CORRECT. Abstract: "an autoregressive, action-conditioned video generation model which serves as a proxy to real world environments. Policies are evaluated via Monte Carlo rollouts in the world model, with a vision-language model providing rewards." https://arxiv.org/abs/2506.00613
- Which VLM, exact version: the paper says "We opt for GPT-4o (OpenAI et al., 2024) as a reward model" (Sec. 3.1.3). No dated snapshot is given in the paper. https://arxiv.org/abs/2506.00613
- The released code calls `client.chat.completions.create(model="gpt-4o", messages=messages, n=n)` with default `n=5` (file `src/world_model_eval/utils.py`). So the version is the floating alias "gpt-4o", not a pinned snapshot. https://github.com/world-model-eval/world-model-eval
- VLM validation: on RT-1 real videos GPT-4o gets TP 0.81, FN 0.19, FP 0.03, TN 0.97 (Table 3). https://arxiv.org/abs/2506.00613
- "Abstract says realistic object interaction remains challenging while robot motion is emulated faithfully": CORRECT. Abstract: "While generating highly realistic object interaction remains challenging, WorldGym faithfully emulates robot motions and offers a practical starting point for safe and reproducible policy evaluation before deployment." https://arxiv.org/abs/2506.00613
- "Code linked from world-model-eval.github.io": CORRECT. Paper footnote: "See videos and code at https://world-model-eval.github.io". The site root is an interactive demo, and its abstract page links GitHub. https://world-model-eval.github.io/abstract
- Code repo: https://github.com/world-model-eval/world-model-eval
- "Bridge suite is 17 tasks": CORRECT. "the OpenVLA Bridge evaluation consists of 17 challenging tasks which are not present in the Bridge V2 dataset." https://arxiv.org/abs/2506.00613
- "10 start frames each": CORRECT. "For each task and each policy, Kim et al. perform 10 trials, each with randomized initial object locations. We obtain the first frame of the recorded rollouts for all trials of all tasks. We then simulate each of the 10 real-world trials by using the original initial frame." Table 5 lists 10 trials per task. https://arxiv.org/abs/2506.00613
- "40-frame rollouts": PARTLY. The paper pages I read do not state the evaluation rollout length in the main text. The number 40 appears in Table 9 ("Inference time for generating 40-frame video rollouts on an A100 GPU"). The released runner has `rollout_length=40` as the default (`run_openvla.py`, loop `for step in range(rollout_length)`, argparse `--rollout-length` default 40), and videos are written at fps=20. https://arxiv.org/abs/2506.00613 and https://github.com/world-model-eval/world-model-eval
- "Real success rates from the OpenVLA paper": CORRECT. Table 5 caption: "Real-world task success rates are taken directly from (Kim et al.), WorldGym success rates are from rolling out policies within our world model." https://arxiv.org/abs/2506.00613
- Note on "Monte Carlo": the code default is `retries=1` per start frame, so the default evaluation is one world-model rollout per real start frame, scored by 5 VLM samples. https://github.com/world-model-eval/world-model-eval

### Other requested facts
- Policies evaluated: RT-1-X, Octo, OpenVLA on Bridge (and a 4-task Google Robot subset). Version study: Octo-Small 1.5 vs Octo-Base 1.5, OpenVLA v0.1 7B vs OpenVLA 7B. Checkpoint study: a UniPi-style video policy and a DexVLA-style diffusion policy trained from scratch on Bridge V2. https://arxiv.org/abs/2506.00613
- Correlation numbers: per-task Pearson r = 0.78 (p < 0.001) across the 17 tasks and 3 policies. Mean success real vs world model: RT-1-X 18.5% vs 15.5%, Octo 20.0% vs 23.82%, OpenVLA 70.6% vs 67.4%. "The success rates differ by an average of only 3.3%". Ranking of the three policies is preserved. https://arxiv.org/abs/2506.00613
- Training data: "9 of the robot datasets from Open-X Embodiment whose action spaces can be unified, such as Bridge V2 and RT-1". The list of all nine was not on the pages I read. https://arxiv.org/abs/2506.00613
- Resolution: 256x256, SD3 VAE, 16-layer DiT, 609 M parameters, 20-frame context with a sliding window, 10 sampling steps. https://arxiv.org/abs/2506.00613
- Action space: "a 7-dimensional vector, using the 6-dimensional end-effector position and binary gripper state", normalized per component to RT-1 10th and 90th percentiles. https://arxiv.org/abs/2506.00613

### Availability, license, hardware
- Downloadable today: evaluation harness, training code, policy runners (OpenVLA, Octo, SpatialVLA, RT-1-X), and one world-model checkpoint `mixed_openx_9robots_20frames_0p1actiondropout_580ksteps.pt` (about 9 GB) on Google Drive via `gdown`. Policy weights are not bundled. The 17-task Bridge start frames are not described in the README (repo tree has only `sample_data/bridge` plus two task JSONs: `put_carrot_on_plate.json`, `put_eggplant_into_pot_or_pan.json`). https://github.com/world-model-eval/world-model-eval
- License: MIT. 118 stars, last push 2026-10-22 (GitHub API). https://github.com/world-model-eval/world-model-eval
- Hardware: training on "2xA100 80GB", 300k steps (paper Table 2; the released checkpoint name says 580k steps). Inference for a 40-frame rollout on one A100: 93 s at horizon 1, 33 s at horizon 4. "all WorldGym rollouts reported here can be completed in under an hour on a single GPU". Inference VRAM: not stated. https://arxiv.org/abs/2506.00613
- Raw action sequence for open-loop replay: YES. The paper replays dataset action sequences ("predict videos conditioned on the same action sequences as in the original data") and hard-coded single-axis control sweeps. https://arxiv.org/abs/2506.00613

### (a) to (d)
- (a) NO. Only one pool of three VLAs plus version and checkpoint ladders. No pools split by failure composition. https://arxiv.org/abs/2506.00613
- (b) NO. No per-pair ranking-error analysis. https://arxiv.org/abs/2506.00613
- (c) NO. Real-robot start frames only, no simulator ground truth, no shifted-object replay. The control sweeps are qualitative arm-motion checks. https://arxiv.org/abs/2506.00613
- (d) NO. https://arxiv.org/abs/2506.00613

---

## 2. WorldEval (arXiv 2505.19017)

### Identity
- Full title: "WorldEval: World Model as Real-World Robot Policies Evaluator". https://arxiv.org/abs/2505.19017
- Authors: Yaxuan Li, Yichen Zhu, Junjie Wen, Chaomin Shen, Yi Xu (Midea Group, East China Normal University). Claimed author list: CORRECT. https://arxiv.org/abs/2505.19017
- Venue: arXiv v1 (25 May 2025) says "Preprint. Under review." No published venue found on the pages I opened. https://arxiv.org/abs/2505.19017

### Claims
- "Policy2Vec conditions a video model on policy latent embeddings, not raw actions": CORRECT. "Before the action decoder outputs the final action sequence, we can extract latent action embeddings that encode the policy's internal representations", and "the latent action representations from the policy are first processed through a projection layer ... scaled by a learnable weight alpha, and then added to the language embedding." The abstract also says: "directly inputting robot actions or using high-dimensional encoding methods often fails to generate action-following videos." https://arxiv.org/abs/2505.19017
- "So it cannot replay an arbitrary raw action sequence": CORRECT as a consequence of the design. The released inference script takes a `.pt` file of precomputed policy embeddings (keys "file_path" and "encoded_action", flags `--action_dim 1280`, `--action_alpha 0.3`, `--action_encoded_path`). There is no raw-action input path. https://github.com/liyaxuanliyaxuan/Worldeval
- Caveat: each world model is "a customized world model tailored to each evaluated policy" (it is fine-tuned on latents from a specific policy pool). https://arxiv.org/abs/2505.19017
- "Repo github.com/liyaxuanliyaxuan/Worldeval": CORRECT. The repo exists and is public. https://github.com/liyaxuanliyaxuan/Worldeval

### Other facts
- Base model: WAN 2.1, "LoRA fine-tuning on a 14B-scale image-to-video model". https://arxiv.org/abs/2505.19017
- Judge: "we utilize Gemini-2.0 as our success detector". FID is proposed as a cheap proxy for simple tasks. https://arxiv.org/abs/2505.19017
- Policies: Diffusion Policy, OpenVLA, DexVLA, pi0. Five real bimanual tasks (Bussing Table, Collect Toy, Place Cup, Handover Block, Strike Block). https://arxiv.org/abs/2505.19017
- Numbers: vs real-to-sim (RoboTwin) on three tasks, average Pearson r 0.942 vs 0.411 and MMRV 0.044 vs 0.261. Policy2Vec vs other encodings over five tasks: Pearson r 0.939, MMRV 0.192, FID 61.33 (VQVAE r = -0.862, one-hot r = -0.333). https://arxiv.org/abs/2505.19017
- Stated limitations include "unnatural object dynamics, unexpected object appearances or disappearances" and "the world model should accurately capture the latent actions in the generated video. However, our current method does not fully achieve this." https://arxiv.org/abs/2505.19017

### Availability, license, hardware
- Downloadable today: training and inference code, links to policy weights on Hugging Face (kuromivv/pi0, kuromivv/DexVLA, kuromivv/diffusion_policy), WAN 2.1 base weights via ModelScope. No dataset. A fine-tuned WorldEval LoRA checkpoint is not listed in the fetched README summary (UNVERIFIED whether one exists elsewhere). https://github.com/liyaxuanliyaxuan/Worldeval
- License: MIT for the authors' modifications, Apache 2.0 for the original project code. 31 stars, last push 2025-06-11 (GitHub API). https://github.com/liyaxuanliyaxuan/Worldeval
- Hardware: not stated. Scripts set `CUDA_VISIBLE_DEVICES` to GPUs 0 to 7. The base is a 14B video model. https://github.com/liyaxuanliyaxuan/Worldeval
- Raw action sequence for open-loop replay: NO (needs policy latent embeddings). https://arxiv.org/abs/2505.19017

### (a) to (d)
- (a) NO. (b) NO. (c) NO (real-robot only, RoboTwin is used only as a real-to-sim baseline). (d) NO. https://arxiv.org/abs/2505.19017

---

## 3. dWorldEval (arXiv 2604.22152)

### Identity
- arXiv title: "dWorldEval: Scalable Robotic Policy Evaluation via Discrete Diffusion World Model". https://arxiv.org/abs/2604.22152
- The claimed title "Scaling Real-World Robot Policy Evaluation via Discrete Diffusion World Model" is the ICML listing title, not the arXiv title. PARTLY (same paper, different title per venue). https://icml.cc/virtual/2026/spotlight/84893
- The PMLR proceedings entry (v306) is titled "Scaling Robot Policy Evaluation via Discrete Diffusion World Model" (seen in search results, page not opened: UNVERIFIED in detail). https://proceedings.mlr.press/v306/li26hi.html
- Authors: Yaxuan Li, Zhongyi Zhou, Yefei Chen, Yaokai Xue (Current Robotics), Yichen Zhu (University of Toronto). https://arxiv.org/abs/2604.22152
- Venue: ICML 2026. CORRECT. The project page states "Accepted by ICML 2026 Spotlight". https://dworldeval.github.io/

### Claims
- "Discrete diffusion, actions as tokens": CORRECT. "a world model based on Masked Discrete Diffusion (MDD)", "treating actions and visual observations as equivalent tokens". Tokenizers: MAGVIT-v2 (RGB), LLaDA (language), FAST (action chunks). https://arxiv.org/abs/2604.22152
- "Predicts a progress token for success with no separate VLM judge": CORRECT at inference, with a caveat. "the model jointly predicts future observations and progress token, allowing automatically determine success when the progress reaches 1", and "eliminating the need for external VLMs or reward functions required by prior evaluators". Caveat: the progress labels used for training come from a VLM (SEED-1.5VL with few-shot prompts, Appendix C). https://arxiv.org/abs/2604.22152
- "Evaluated on LIBERO, RoboTwin and real tasks": CORRECT. LIBERO (Object, Spatial, Goal, LIBERO-100, 5.5k expert demos plus 1k failed rollouts), RoboTwin (ARX arm, 5.5k trajectories, 10 tasks), real bimanual AgileX (5.2k trajectories including 1k human-collected failures, 5 tasks). https://arxiv.org/abs/2604.22152
- "Motivation says prior evaluators self-correct failures into false positives": PARTLY. The introduction's wording is that existing models "tend to ignore erroneous actions and hallucinate successful outcomes due to a distribution shift". The word "self-corrects" appears in the Figure 5 caption about one baseline: "WorldGym self-corrects the missed grasp into a successful pickup and WorldEval hallucinates non-existent objects, Ctrl-World fails to align with the input actions." https://arxiv.org/abs/2604.22152
- Numbers: Pearson r 0.910 (LIBERO multi-view), 0.927 (RoboTwin), 0.918 (real). LIBERO single-view MMRV 0.013 vs baselines up to 0.039. Round-trip LPIPS at H=20: 0.243 vs WorldEval 0.531, WorldGym 0.482, Ctrl-World 0.370. https://arxiv.org/abs/2604.22152
- Baselines were retrained: WorldEval, WorldGym and Ctrl-World are compared "ensuring identical training data splits for fair comparison", which means the authors trained those three on LIBERO. https://arxiv.org/abs/2604.22152

### Release status
- Code and checkpoints: NOT RELEASED as far as I could find. The project page has only Paper and arXiv links, no code or weights link and no "coming soon" note. https://dworldeval.github.io/
- GitHub repository search for "dWorldEval" returns only the project-page repo `dworldeval/dworldeval.github.io` (last push 2026-05-06). https://github.com/dworldeval/dworldeval.github.io
- Hugging Face model search for "dWorldEval" returned zero results. https://huggingface.co/models?search=dWorldEval
- License: none (no release).

### Hardware and interface
- "initialized from MMaDAVLA-8B, a bidirectional transformer with 32 layers, 32 attention heads, and a hidden dimension of 4096". Trained "for 15 epoch on 8 H800 GPUs". "Evaluating a full trajectory takes approximately 30 to 90 seconds (1.5s/frame) on a single H800 GPU." 256x256 multi-view output, K = 4 keyframes at 128x128 in the main text (the appendix says 256x256), 16-step parallel decoding. https://arxiv.org/abs/2604.22152
- Raw action sequence for open-loop replay: YES in principle (action chunks are FAST-tokenized, and the paper conditions "all methods on an unseen action sequence" and runs reversible round-trip action trajectories), but nothing is downloadable to do it. https://arxiv.org/abs/2604.22152

### (a) to (d)
- (a) NO. (b) NO. https://arxiv.org/abs/2604.22152
- (c) NO. Closest items: an unseen-action-sequence replay figure, forward-then-inverse round-trip trajectories, and an action-shuffle test that swaps action chunks across episodes. No shifted-object replay with identical actions, no controlled arm-trajectory pairs. https://arxiv.org/abs/2604.22152
- (d) NO. Closest item: Appendix B and Fig. 9 show that as action-chunk swap probability p rises, delta-LPIPS worsens and the Pearson correlation with real success drops. This is an action-controllability diagnostic, not contact-specific, and it is not validated on held-out policies. https://arxiv.org/abs/2604.22152

---

## 4. Ctrl-World (arXiv 2510.10125)

### Identity
- Full title: "Ctrl-World: A Controllable Generative World Model for Robot Manipulation". https://arxiv.org/abs/2510.10125
- Authors: Yanjiang Guo, Lucy Xiaoyang Shi (equal contribution), Jianyu Chen, Chelsea Finn (Stanford, Tsinghua). Claimed author list: CORRECT. https://arxiv.org/abs/2510.10125
- Venue: ICLR 2026. CORRECT. arXiv v3 header: "Published as a conference paper at ICLR 2026". https://arxiv.org/abs/2510.10125

### Claims
- "Multi-view, frame-level action conditioning, trained on DROID": CORRECT. "a controllable multi-view world model", "precise action control through frame-level action conditioning", "Trained on the DROID dataset (95k trajectories, 564 scenes)". https://arxiv.org/abs/2510.10125
- "Used as a baseline evaluator in several 2026 benchmarks": PARTLY. I verified two 2026 papers: dWorldEval (ICML 2026) uses it as a baseline evaluator, and CureWM (arXiv 2610.09134, Oct 2026) uses it as one of two architecture families. GigaWorld-1 does not list it among the seven compared backbones on the pages I read. "Several benchmarks" beyond these two is UNVERIFIED. https://arxiv.org/abs/2604.22152 and https://arxiv.org/abs/2610.09134
- "Fine-tuned on LIBERO by other groups": CORRECT. dWorldEval trains it on LIBERO under identical data splits. CureWM states: "Starting from the same LIBERO-adapted Ctrl-World checkpoint, we compare CureWM with fine-tuning on unperturbed successful demonstrations" and "The Ctrl-World protocols use 1,400 adaptation steps followed by 3,600 comparison steps." https://arxiv.org/abs/2604.22152 and https://arxiv.org/abs/2610.09134

### Requested facts
- Repo: https://github.com/Robert-gyj/Ctrl-World (linked from the project page https://ctrl-world.github.io). MIT license, 596 stars, last push 2026-04-08 (GitHub API). https://github.com/Robert-gyj/Ctrl-World
- Released checkpoint: `yjguo/Ctrl-World` on Hugging Face, one file `checkpoint-10000.pt` (9.28 GB), license MIT, tagged base_model `stabilityai/stable-video-diffusion-img2vid`, dataset `cadene/droid_1.0.1`, not gated. https://huggingface.co/yjguo/Ctrl-World
- Other downloads needed: SVD (`stabilityai/stable-video-diffusion-img2vid`, about 8 GB) and CLIP (`openai/clip-vit-base-patch32`). Note SVD has its own Stability AI license terms, which I did not open (UNVERIFIED). https://github.com/Robert-gyj/Ctrl-World
- Base model: "We initialize our model with the pretrained 1.5B Stable-Video-Diffusion (SVD) model". The only new component is "a 3-layer MLP that projects 7-dimensional Cartesian-space actions into a 1024-dimensional latent embedding." https://arxiv.org/abs/2510.10125
- GPU memory: inference VRAM is not stated in the paper or README. Training: "2x8 H100 GPUs with a total batch size of 64", 100k steps, 2 to 3 days. Author in GitHub issue 1: "we did all experiments on one/two nodes 80G GPUS. I feel that 4 or 8 80G GPU maybe the minimum requirements" (for training). https://github.com/Robert-gyj/Ctrl-World/issues/1
- Seconds per rollout: README says "One interaction step takes around ~10s on A100 or ~5s on H100." One interaction step is a 1 second, 15-action chunk. The paper's evaluation trajectories use 20 interactions, so roughly 200 s (A100) or 100 s (H100) per rollout by my arithmetic (derived, not stated). Batching on one GPU gives no speedup per the author (issue 15). https://github.com/Robert-gyj/Ctrl-World and https://github.com/Robert-gyj/Ctrl-World/issues/15
- Action format consumed: Cartesian. "our world model conditions on the end-effector pose in Cartesian space", 7-dimensional, 15 actions per second downsampled to 5 steps. Joint-velocity policies (pi0-DROID family) need a learned two-layer MLP adapter plus Franka forward kinematics to produce Cartesian poses. https://arxiv.org/abs/2510.10125
- Camera views required: three views jointly predicted, each 192x320: "one wrist-view camera and two randomly positioned third-view cameras". History of 7 sparse frames with poses. https://arxiv.org/abs/2510.10125
- Judge: none automated. "we label each trajectory as a success or failure based on human preference judgments." https://arxiv.org/abs/2510.10125
- Policies and results: pi0, pi0-FAST, pi0.5 (official DROID checkpoints) on 7 task types. Regression fits: instruction following y = 0.87x - 0.04, success rate y = 0.81x - 0.11. "The world model reliably captures instruction-following behavior but tends to underestimate the execution success rate." No Pearson r is reported on the pages I read. https://arxiv.org/abs/2510.10125
- Contact-relevant limitation (direct quote): "we notice some gaps in evaluating low-level execution, specifically in precise modeling of complex physics dynamics such as collisions, objects sliding away, rotations, etc." Example from Table 3: Close-laptop with pi0.5, real success 0.70 vs world model 0.05. Drawer with pi0.5, 0.80 vs 0.30. https://arxiv.org/abs/2510.10125
- Raw action sequence for open-loop replay: YES. `scripts/rollout_replay_traj.py` replays recorded DROID actions in 1 second chunks, and `scripts/rollout_key_board.py` maps keyboard commands to action chunks. https://github.com/Robert-gyj/Ctrl-World

### Public LIBERO fine-tuned checkpoint
- github.com/jiuyixu25/CureWM: the repo exists (MIT, 4 stars, created 2026-10-06), but it explicitly does not ship weights: "Model weights, fine-tuned checkpoints and the simulator datasets are not redistributed." So the LIBERO-adapted Ctrl-World checkpoint used in the CureWM paper is NOT public there. https://github.com/jiuyixu25/CureWM
- Hugging Face search "Ctrl-World": 17 community model repos. None has LIBERO in its name. Searches "ctrl world libero", "ctrlworld libero", "CureWM" returned zero models. https://huggingface.co/models?search=ctrl-world
- Community repos with names pointing to other domains: `ChuyaoFu/ctrlworld-robotwin` (RoboTwin by name, no model card), `kechenkechen/ctrlworld-ckpts` (folders `ctrlworld_bridge_4gpu_text`, `ctrlworld_oxe_ee_4gpu_text`, `ctrlworld_oxe_language_4gpu_text`, each a 9.28 GB `checkpoint-100000.pt`), several RoboCasa fine-tunes by `vovantuan` (gated, manual approval). https://huggingface.co/kechenkechen/ctrlworld-ckpts
- Repos with no model card and unknown training data: `Youyi-Kou/ctrl-world` (checkpoint-20000.pt, checkpoint-40000.pt), `YiCCC/ctrl-world-checkpoints` (checkpoint-5000.pt). Their domain is UNVERIFIED. https://huggingface.co/Youyi-Kou/ctrl-world and https://huggingface.co/YiCCC/ctrl-world-checkpoints
- Conclusion: I found NO public checkpoint identified as a LIBERO fine-tune of Ctrl-World. The official README has no LIBERO instructions. It does have a newer section on post-training on downstream tasks, so a LIBERO fine-tune would have to be trained locally (author guidance: multiple 80 GB GPUs). https://github.com/Robert-gyj/Ctrl-World

### (a) to (d)
- (a) NO. The paper does separate "instruction following" from "success rate" per task and policy, which shows the model is better on high-level behavior than on low-level execution, but it does not build policy pools by failure composition or compare ranking agreement between such pools. https://arxiv.org/abs/2510.10125
- (b) NO. (c) NO (real DROID robot only, no simulator ground truth, no shifted-object replay). (d) NO. https://arxiv.org/abs/2510.10125

---

## 5. GigaWorld-1 / WMBench (arXiv 2607.02642)

### Identity
- Full title: "GigaWorld-1: A Roadmap to Build World Models for Robot Policy Evaluation". https://arxiv.org/abs/2607.02642
- Authors (alphabetical, GigaAI and Tsinghua University): Angyuan Ma, Boyuan Wang, Bohan Li, Chaojun Ni, Guo Li, Guan Huang, Guosheng Zhao, Hao Li, Hengtao Li, Jingyu Liu, Jiwen Lu, Qiuping Deng, Tingdong Yu, Xuancheng Xu, Xinyu Zhou, Xiuwei Xu, Xinze Chen, Xiaofeng Wang, Xiaoyu Tian, Yang Wang, Yifan Chang, Yukun Zhou, Yun Ye, Zhenyu Wu, Zhanqian Wu, Zheng Zhu. https://arxiv.org/abs/2607.02642
- Venue: arXiv preprint (v1, 2 Jul 2026). No conference acceptance stated. It is associated with the CVPR 2026 GigaBrain Challenge, which is a challenge, not a publication venue. https://open-gigaai.github.io/giga-world-1/

### Claims
- "Study of 7 world models as evaluators on paired real rollouts": CORRECT per the abstract: "we analyze 7 video world models, 4 action representation schemes, and over 324,000 simulated policy rollouts paired with real robot executions". Backbones named in the text and tables: SVD (1.5B), Wan 2.1 1.3B, Wan 2.2 5B, LTX (22B), CogVideoX (5B), Cosmos-Predict2.5 (2B), plus a Wan 2.1 + memory variant and GigaWorld-1 itself. The paper does not give one explicit list of "the seven" on the pages I read. https://arxiv.org/abs/2607.02642
- "Pearson correlation headline": WRONG. The headline numbers in Figure 1 (0.683 GigaWorld-1, 0.612 Cosmos2.5, 0.595 Wan2.2) match the "AVG" column of Table 9, which is an average of automatic rollout metrics (Aesthetic, Image, JEPA, Semantic, Subject, Trajectory), not a Pearson correlation with real success. The headline claim is "boosts evaluator-alignment metrics by 14.9%", stated later as "by 14.9% over Wan 2.2 5B". Pearson values that are reported are between individual automatic metrics and the human WMES score (for example Subject Consistency 0.88, Perspectivity 0.86, Instruction Following 0.84, Interaction Quality -0.11). An equation defines a correlation between real and world-model success across policies, but I found no reported value for it. Closed-loop agreement is shown as success-rate scatter plots (Fig. 16) and per-subtask Gen minus Real bars (Fig. 17). https://arxiv.org/html/2607.02642v1
- "Says optimistic bias on contact-sensitive failures is an open problem": CORRECT. Quote: "also highlighting an important direction for future work: reducing the optimistic bias of video generation models on contact-sensitive failure." Also: "The challenge baselines often overestimate policy success, reflecting a common bias where generated rollouts look visually plausible but fail to penalize poor actions." https://arxiv.org/abs/2607.02642
- Related finding: the VLM-judged "Interaction Quality" metric correlates negatively with evaluator quality (-0.11) because "current VLMs still cannot judge physical realism robustly enough for fine-grained evaluator ranking." https://arxiv.org/abs/2607.02642
- "Claims full release": PARTLY. The abstract says "we fully release our code, models, datasets, and toolkits". What the repo actually marks as released: Stage-1 weights (Nano 1.3B and Pro 5B), Stage-1 training code, Stage-2 DMD training code, inference code, conversion and LoRA tools. Marked Beta: toy data, data preprocessing, and WMBench ("Partially open-sourced, 15 fine-grained metrics, leaderboard + VLM judging"). Marked coming soon: distilled Nano and Pro checkpoints, 3D RL post-training scripts, additional domain checkpoints, the acceleration stack. https://github.com/open-gigaai/giga-world-1
- "Real embodiments only": PARTLY. The benchmark is built "from real-robot teleoperation data and matched policy rollouts" (2,989 paired trajectories, teleop to rollout ratio near 1:1, rollouts from GigaBrain checkpoints), and the closed-loop tasks are real dual-arm tasks. But the training corpus also includes "simulation-derived data", and I found no LIBERO or RoboTwin evaluation. The specific WMBench robot platform name was not on the pages I read (UNVERIFIED). https://arxiv.org/html/2607.02642v1
- "Large models": PARTLY. GigaWorld-1-Nano is 1.3B (Wan 2.1 1.3B FunControl base) and the larger variant is 5B (Wan 2.2 5B FunControl base). The paper table calls the 5B model "GigaWorld-1-Plus", the repo and model card call it "Pro". These are mid-size by current video-model standards (the compared LTX is 22B). https://arxiv.org/abs/2607.02642 and https://huggingface.co/open-gigaai/Giga-World-1

### Hardware
- Project page: "Peak VRAM fits in a single RTX 4090" (under 24 GB), over 20 FPS with distillation, and transfer or fine-tuning with about 8 GPUs and a few thousand steps. Note the distilled checkpoints these speed figures depend on are still "coming soon". https://open-gigaai.github.io/giga-world-1/
- Repo README: production setup "Single node with 8 x H20 or 8 x A100 GPUs", consumer GPUs possible "with memory-saving settings", no VRAM figures. https://github.com/open-gigaai/giga-world-1
- Paper: efficiency measured "on an H20 96G GPU using 1920x480" (99 frames). Training used "32 NVIDIA H20" GPUs. https://arxiv.org/html/2607.02642v1
- Judge: a LoRA fine-tuned Qwen3-VL-8B-Instruct scoring a 3-view rollout on a 1 to 3 ordinal scale, agreement with humans: accuracy 0.878, Spearman 0.757 on 5,000+ videos. https://arxiv.org/html/2607.02642v1

### Availability, license, interface
- Code: https://github.com/open-gigaai/giga-world-1 (Apache-2.0, 1,138 stars, last push 2026-07-12 per GitHub API).
- Weights: https://huggingface.co/open-gigaai/Giga-World-1 (Apache-2.0, diffusers format, folders `before_stage1/` and `stage1/{nano,pro}`, updated 2026-07-30). The model card's own quick-start text names a different repo id, `GigaAI-Research/Giga-World-1`, which I did not open.
- Data: toy dataset https://huggingface.co/datasets/open-gigaai/Giga-World-1-Toydata and challenge dataset https://huggingface.co/datasets/open-gigaai/CVPR-2026-WorldModel-Track-Dataset (links listed on the project page, dataset pages not opened: contents UNVERIFIED). https://open-gigaai.github.io/giga-world-1/
- Action interface: not a raw action vector. Actions are rendered into a control video: for the head view "future end-effector trajectories are projected into the image plane", for wrist views a ray map "stores the ray origin and normalized ray direction". The README describes inputs as a first-frame image, a control video ("Plucker / Ray Map") and a text prompt. Output is three views stitched side by side (1920x480). https://arxiv.org/html/2607.02642v1 and https://github.com/open-gigaai/giga-world-1
- Raw action sequence for open-loop replay: only indirectly. You must convert the action sequence to projected end-effector and ray-map control videos, which needs kinematics and camera calibration for a supported 3-camera dual-arm setup. The README does not document an action-replay entry point. https://github.com/open-gigaai/giga-world-1

### (a) to (d)
- (a) NO. (b) NO. https://arxiv.org/html/2607.02642v1
- (c) NO. The paper says "Replay fidelity alone does not imply a world model can evaluate policies" but shows no controlled arm-trajectory pairs, no simulator ground truth, and no shifted-object replay. https://arxiv.org/abs/2607.02642
- (d) NO. Closest item: Fig. 17 reports per-subtask Gen minus Real success-rate bias for contact- and manipulation-sensitive subtasks (grasp, place, press, pour), and the text names contact-sensitive optimism as future work. There is no stress test whose score is shown to predict ranking error on held-out policies. https://arxiv.org/abs/2607.02642

---

## 6. Cosmos Predict 2.5 action-conditioned (NVIDIA)

- Repo: https://github.com/nvidia-cosmos/cosmos-predict2.5. The README says the repository "is no longer under active development and will receive only limited maintenance updates" and recommends Cosmos 3 for new work.
- Public action-conditioned checkpoints, all inside the Hugging Face repo `nvidia/Cosmos-Predict2.5-2B`:
  - `robot/action-cond/38c6c645-7d41-4560-8eeb-6f4ddc0e6574_ema_bf16.pt` (4.25 GB), listed in the README as "robotic, action-conditioned", input "action".
  - `robot/policy/libero/model.pt` and `robot/policy/robocasa/model.pt` (4.12 GB each), listed as "post-trained on Libero and RoboCasa", input "action + image".
  - `robot/multiview-agibot/...` (text + image, not action-conditioned).
  https://huggingface.co/nvidia/Cosmos-Predict2.5-2B
- Access: `nvidia/Cosmos-Predict2.5-2B` is gated (automatic approval). File listing worked, but reading the model card was denied for the account used here, so card details are UNVERIFIED. https://huggingface.co/nvidia/Cosmos-Predict2.5-2B
- Training dataset of the `robot/action-cond` checkpoint: not stated on any page I could open (README, inference doc). UNVERIFIED. I am not asserting Bridge or any other dataset.
- License: code "released under the Apache 2 License", models "released under the NVIDIA Open Model License" (Hugging Face tag: license other). https://github.com/nvidia-cosmos/cosmos-predict2.5
- Hardware: "NVIDIA GPUs with Ampere architecture (RTX 30 Series, A100) or newer", Linux x86-64, driver >= 570.124.06, CUDA 12.8 or 13.0. No VRAM figure stated. https://github.com/nvidia-cosmos/cosmos-predict2.5/blob/main/docs/setup.md
- Action-conditioned inference: `python examples/action_conditioned.py -i assets/action_conditioned/basic/inference_params.json -o outputs/action_conditioned/basic`, example config uses `"chunk_size": 12`, and "Action conditioned inference does not yet support multi-GPU". Action dimension and format are not stated in that doc. https://github.com/nvidia-cosmos/cosmos-predict2.5/blob/main/docs/inference_robot_action_cond.md
- Post-training doc for action conditioning exists at docs/post-training_video2world_action.md (linked from README, not opened). https://github.com/nvidia-cosmos/cosmos-predict2.5

### Public LIBERO fine-tune (Cosmos Policy)
- `nvidia/Cosmos-Policy-LIBERO-Predict2-2B`: public and not gated. Important: it is fine-tuned from Cosmos-Predict2-2B-Video2World (Predict 2, not 2.5). https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B
- What it is: a joint policy, world model and value function. "Actions, proprioceptive states, and values are encoded as latent frames and injected directly into the video model's latent diffusion sequence". Inputs: text, agentview and wrist images at 224x224, 9-dim proprioception. Outputs: a 16-step chunk of 7-dim actions, future images for both views at t+16, future proprioception, and a value. https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B
- Training data: LIBERO-Cosmos-Policy dataset (4 suites, 500 demos per suite). "All demonstrations (including failures) used for world model and value function training". Batches split 50/25/25 for policy, world model, value. Trained on 64 H100 GPUs for about 48 hours. Tested inference hardware: NVIDIA Hopper (H100), BF16. https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B
- License: NVIDIA One-Way Noncommercial License (NSCLv1). "Models are not for commercial use." https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B
- Code: http://github.com/NVlabs/cosmos-policy (linked from the model card, not opened).
- Use as an action-conditioned predictor: the CureWM paper probes Cosmos Policy this way: "The probe generates a future state under each chunk and then queries its value." It predicts one future state at t+16 per chunk, not a dense video. Whether the stock repo exposes this conditioning path directly is UNVERIFIED (CureWM's own code would be the reference). https://arxiv.org/abs/2610.09134
- A Predict 2.5 based LIBERO policy checkpoint also exists as `robot/policy/libero/model.pt` in the gated 2.5 repo (above). https://huggingface.co/nvidia/Cosmos-Predict2.5-2B
- Community: `AlphaBrainGroup/cosmos-policy-libero-all4suite` appears in Hub search (not opened). https://huggingface.co/AlphaBrainGroup/cosmos-policy-libero-all4suite

---

## 7. Side finding relevant to (c): CureWM (arXiv 2610.09134)

Not one of the five target papers, but it surfaced while checking the Ctrl-World LIBERO question and it overlaps criterion (c).
- Title: "World Models Dream of Success: Diagnosing and Repairing Failure Insensitivity in Robot World Models". Authors: Jiuyi Xu, Xiao Hu, Meida Chen, Peng Gao, Yang Ye, Yangming Shi. arXiv v1, 6 Oct 2026, "Preprint." https://arxiv.org/abs/2610.09134
- It evaluates "four released checkpoints from two architecture families, which are Cosmos Policy and Ctrl-World". https://arxiv.org/abs/2610.09134
- It builds matched action pairs with simulator ground truth: "perturbs successful demonstrations across a severity grid while preserving actions before intervention, verifies outcomes through execution" in LIBERO. Perturbation families (from MiraBench): approach overshoot, carry slip, contact oscillation, insufficient grip, premature release, wrist tilt. 484 held-out LIBERO-Goal failures and 1,196 successful perturbed replays. https://arxiv.org/abs/2610.09134
- Result by family for the released model: AUROC is high for approach overshoot (0.88 baseline) and near or below chance for contact-type families (insufficient grip 0.45, wrist tilt 0.41, contact oscillation 0.52, premature release 0.57). https://arxiv.org/abs/2610.09134
- What it does not do: the perturbations are to the action sequence, not a shifted object under identical actions, and the limitations state "policy ranking is untested". So it partly covers (c) and does not cover (a), (b) or (d). https://arxiv.org/abs/2610.09134
- Code only, no weights: "Model weights, fine-tuned checkpoints and the simulator datasets are not redistributed." https://github.com/jiuyixu25/CureWM
- Two other titles appeared in search results only and were not opened (UNVERIFIED): MiraBench (arXiv 2605.29360) and WorldTruth (arXiv 2612.11851).

---

## Summary table

| Paper | Venue (verified) | Code | Weights downloadable | License | Raw action replay | (a) | (b) | (c) | (d) |
|---|---|---|---|---|---|---|---|---|---|
| WorldGym 2506.00613 | ICLR 2026 poster | yes | yes (Google Drive, about 9 GB) | MIT | yes (7-d EE) | no | no | no | no |
| WorldEval 2505.19017 | arXiv preprint | yes | base and policy weights only | MIT + Apache 2.0 | no (policy latents) | no | no | no | no |
| dWorldEval 2604.22152 | ICML 2026 spotlight | no | no | none | yes in principle, nothing released | no | no | no | no |
| Ctrl-World 2510.10125 | ICLR 2026 | yes | yes (DROID only, 9.28 GB) | MIT | yes (7-d Cartesian, 3 views) | no | no | no | no |
| GigaWorld-1 2607.02642 | arXiv preprint | yes | yes (stage-1 Nano and Pro) | Apache-2.0 | indirect (rendered control video) | no | no | no | no |
| Cosmos Predict 2.5 action-cond | n/a | yes | yes (gated) | Apache 2 code, NVIDIA Open Model License | yes (format not stated) | n/a | n/a | n/a | n/a |
| Cosmos-Policy-LIBERO (Predict2) | n/a | yes | yes (ungated) | NSCLv1 non-commercial | chunk to t+16 state (see notes) | n/a | n/a | n/a | n/a |
