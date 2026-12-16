# Availability (Phase 0)

Checked 2026-12-16. This file is the synthesis. The per-fact evidence, with a URL next to
every fact, is in `notes/sources/lit_evaluators.md` and
`notes/sources/availability_sim_policies.md`. Those two files were compiled by reading
agents from primary sources (arXiv full text, GitHub, Hugging Face). Nothing was installed
or run for this file. "UNVERIFIED" means the page could not be opened or the fact was not
stated there. Statements about runtime behavior (determinism, EGL, VRAM) are untested until Phase 1.

## 1. World-model evaluators

| Model | Code | Weights downloadable | License | Accepts raw action sequence (Mode R) | Views, resolution | Hardware notes | Trained on |
|---|---|---|---|---|---|---|---|
| WorldGym (arXiv 2506.00613, ICLR 2026 poster) | github.com/world-model-eval/world-model-eval | Yes. One checkpoint, about 9 GB, Google Drive | MIT | Yes. 7-dim end-effector action | 1 view, 256x256 | 40-frame rollout in 33 to 93 s on one A100. Inference VRAM not stated | 9 Open-X datasets incl. Bridge V2, RT-1 |
| WorldEval (arXiv 2505.19017, preprint) | github.com/liyaxuanliyaxuan/Worldeval | Code, base and policy weights. No fine-tuned evaluator checkpoint found | MIT and Apache 2.0 | **No.** Input is a file of policy latent embeddings | WAN 2.1 14B base | Not stated | Real bimanual tasks |
| dWorldEval (arXiv 2604.22152, ICML 2026 spotlight) | **None found** | **No** | none | In principle. Nothing released | 256x256 multi-view | 8B model, 1.5 s per frame on H800 | LIBERO, RoboTwin, real |
| Ctrl-World (arXiv 2510.10125, ICLR 2026) | github.com/Robert-gyj/Ctrl-World | Yes. `yjguo/Ctrl-World`, 9.28 GB, **DROID only**. Needs SVD base weights (Stability license, UNVERIFIED) | MIT | Yes. 7-dim Cartesian end-effector pose, replay script included | 3 views (1 wrist, 2 third-person), 192x320 each | About 10 s (A100) or 5 s (H100) per 1 s interaction step. Training guidance from the author: several 80 GB GPUs | DROID |
| Ctrl-World fine-tuned on LIBERO | n/a | **No public checkpoint found.** CureWM and dWorldEval trained their own and did not release them | n/a | n/a | n/a | CureWM used 1,400 adaptation steps plus 3,600 comparison steps | n/a |
| GigaWorld-1 (arXiv 2607.02642, preprint) | github.com/open-gigaai/giga-world-1 | Stage-1 weights (1.3B, 5B). Distilled weights "coming soon". WMBench partly open | Apache-2.0 | Indirect only. Actions must be rendered into control videos (projected end-effector paths, ray maps) for a 3-camera dual-arm rig | 3 views stitched, 1920x480 | Claims under 24 GB VRAM | Real dual-arm data plus some sim-derived data |
| Cosmos Predict 2.5 action-conditioned | github.com/nvidia-cosmos/cosmos-predict2.5 (limited maintenance) | Yes, gated: `nvidia/Cosmos-Predict2.5-2B`, files `robot/action-cond/...` (4.25 GB) and `robot/policy/libero/model.pt` | Apache 2 code, NVIDIA Open Model License weights | Yes for `action-cond` (action format and training data not stated on pages opened) | Not stated | Ampere or newer. No multi-GPU for action-conditioned inference | UNVERIFIED |
| Cosmos Policy LIBERO | `nvidia/Cosmos-Policy-LIBERO-Predict2-2B` | Yes, ungated | NSCLv1, non-commercial | Predicts one future state 16 steps ahead next to its own actions. External raw-action conditioning on LIBERO is undocumented (CureWM's code probes it this way) | agentview and wrist, 224x224 | 6.8 GB VRAM | LIBERO, incl. failures |
| RynnVLA-002 world model (successor of WorldVLA) | github.com/alibaba-damo-academy/WorldVLA | Yes. `Alibaba-DAMO-Academy/RynnVLA-002`, folders `World_model_512/libero_{goal,object,spatial,10}` | **No license stated** on card or repo | Yes. Action plus current images to next images, one 7-dim LIBERO action per step | third-person and wrist, 512x512 | Chameleon / Lumina-mGPT 7B base. Speed not checked | LIBERO, per suite |
| WorldVLA | `Alibaba-DAMO-Academy/WorldVLA` | Yes, per suite, 256 and 512 | Apache-2.0 | World-model mode exists. Whether listed checkpoints are the right ones for it is UNVERIFIED | third-person | Chameleon 7B base | LIBERO |
| VLA-RFT world model | `VLA-RFT/WorldModel-Libero-Goal` | Yes, 508 MB | MIT | Stated as action-conditioned. Interface undocumented | UNVERIFIED | small (12 layers) | LIBERO |
| DINO-WM (E3 candidate) | `abyssrz/dino-wm-libero` | Yes | MIT | Yes, 7-dim delta actions | latent (DINOv2 features), front and wrist | small | LIBERO-Object only |

Consequences for the design:

1. **There is no released, LIBERO-trained, pixel world model from an evaluator paper.** The spec's first-choice E1 (Ctrl-World with a public LIBERO fine-tune) does not exist. dWorldEval is unreleased. CureWM ships code only.
2. E1 candidates that do exist, in my order of preference:
   - **RynnVLA-002 world model, LIBERO-Goal checkpoint.** Released by its authors, trained on LIBERO, takes raw actions and both views. Risks: no license statement, single-step autoregressive (long rollouts untested), 7B model so cost per rollout is unknown.
   - **WorldGym on SimplerEnv Bridge** as the secondary environment. It is the only released model that is itself an evaluator paper's artifact with a reproducible published table. Limited to 4 pick-and-place tasks.
   - **Ctrl-World DROID checkpoint, zero-shot on LIBERO renders.** Runs today, but the domain gap objection applies in full.
3. E2 base model candidates: Ctrl-World (SVD, 1.5B, MIT, has fine-tune instructions and was already adapted to LIBERO by two groups in a few thousand steps) is the natural choice. Cost must be measured: at 10 s per 1 s step on an A100, a 15 s LIBERO episode is about 2.5 GPU-minutes, above the 1.5 the budget assumes.
4. WorldEval and GigaWorld-1 are out for Mode R. Cosmos Policy is out as a dense-video evaluator.

## 2. Simulators

| Simulator | License | Tasks relevant here | Ground truth access | Determinism | Verdict |
|---|---|---|---|---|---|
| LIBERO (robosuite 1.4.x, MuJoCo) | MIT code. Data CC BY 4.0 per README, apache-2.0 per HF card | **LIBERO-Goal** has all needed categories: pick and place ("put the bowl on the plate"), push ("push the plate to the front of the stove", the only push task in LIBERO), articulated ("open the middle drawer of the cabinet"), transport of a tall object ("put the wine bottle on top of the cabinet", "put the wine bottle on the rack"), knob ("turn on the stove"). No close task | Object poses and contact pairs through `env.sim.data`. Contact forces need a direct `mujoco.mj_contactForce` call (not executed yet) | Reset from a saved flattened state is the supported path. Replaying demo actions diverges across machines (issue 16). Init states settle differently from MuJoCo 3.4.0 on (issue 141). Same-machine bit-exactness is not documented, so the Phase 1 test decides | **Primary** |
| SimplerEnv (main: SAPIEN, ManiSkill2. Branch: ManiSkill3) | MIT | Bridge: 4 tasks, all pick and place or stacking. Google Robot: 21 entries incl. drawers. No push anywhere. **The spec's memory was right.** | Not checked | Not checked | Secondary, only if WorldGym is used |
| ManiSkill 3 | Apache-2.0 code, CC BY-NC 4.0 assets | native tasks | `get_pairwise_contact_forces` | State replay required, action replay can fail | Not used |

LIBERO controller: `OSC_POSE`, delta, 7-dim in [-1, 1], 20 Hz, action magnitude 1 maps to 0.05 m and 0.5 rad per step, gripper last. Cameras: `agentview` and `robot0_eye_in_hand`, rendered at 256x256 by downstream evals. Segmentation is available (`SegmentationRenderEnv`). Python 3.8 and robosuite 1.4.x for the original package. LeRobot's port needs Python 3.12.

Known problems to design around:

- **MuJoCo version must be pinned below 3.4** and recorded, and all ground truth must be generated on one pinned stack.
- **Stock success predicates are loose** (issue 157: region checks ignore contact, orientation is never checked, success latches on the first true frame, many "successes" credited while the gripper still holds the object). This project computes its own success and failure labels from simulator state, which Section 5.7 already requires.
- Unity's GPU nodes are heterogeneous. If MuJoCo results differ across CPU types, ground truth generation must be constrained to one node type. Phase 1 tests this.
- Headless EGL on Unity is untested.

## 3. Policies on LIBERO-Goal

About 20 model families have public weights that cover LIBERO-Goal (full table with links, licenses, inputs and reported rates in the source file, section 2). Short list of those with an opened model card:

OpenVLA (third-person image only, single-step actions, 79.2 on Goal), OpenVLA-OFT (97.9), pi0.5 (openpi and LeRobot ports, 98), pi0 and pi0-FAST (LeRobot ports), SmolVLA, X-VLA, GR00T N1.7, Cosmos Policy (non-commercial), Cosmos3 Edge and Nano, MolmoAct2, VLA-JEPA, Evo-1, DM0.5, FastWAM, VLA-0 (CC BY-NC), VLA-Adapter, FLOWER, WorldVLA (about 83).

What the spec assumed that is wrong or shaky:

- **No official Octo, Diffusion Policy or ACT LIBERO weights exist.** Only community uploads (one ACT single-task model, one Diffusion Policy at 0% success).
- **Quality spread is the real problem.** Almost every released policy reports 93 to 100% on LIBERO-Goal. Verified lower points: OpenVLA 79.2, WorldVLA about 83, one Diffusion Policy at 0. A natural pool of 20 policies packed into 93 to 100% cannot support ranking analyses: ground-truth gaps would be inside sampling noise at 100 episodes.
- Multiple-checkpoint sources are thin: an undocumented, unlicensed pi0.5 series (`pmoller/pi05_libero_goal_002500` to `_060000`, 16.6 GB each), a deprecated SmolVLA series (5 checkpoints), one GR00T intermediate.
- Most policies need third-person plus wrist images plus 8-dim proprioception. OpenVLA needs only the third-person image. Cosmos3 needs two cameras and no state. This matters for Mode C (decision D19).
- Checkpoints are 1 to 17 GB each. Twenty policies is several hundred GB on scratch.
- Two Python stacks (3.8 for original LIBERO, OpenVLA, openpi client. 3.12 for LeRobot). Plan: a policy-server design, one simulator environment.

Options to get a usable spread for Pool N (needs Kushaan's call, see the Phase 0 report):

1. Train small policies ourselves (Diffusion Policy, ACT, SmolVLA fine-tunes) and keep early, middle and late checkpoints. The spec already allows this. Cheap, and gives full control of spread.
2. Use the undocumented checkpoint series after measuring them ourselves.
3. Evaluate every policy on perturbed initial states (object position shifts in the style of LIBERO-plus, where published totals drop to 16 to 70%). This spreads strong policies out and uses the same machinery as the object-shift pairs.

## 4. Datasets

| Dataset | Size | Use |
|---|---|---|
| Official LIBERO-Goal HDF5 (states, actions, both views), `yifengzhu-hf/LIBERO-datasets` | 6.37 GB | E2 training data (successes), oracle reference |
| OpenVLA modified RLDS (no no-ops, 256 px, successes only) | 10.2 GB | Policy training if needed |
| `lerobot/libero` (LeRobot v3, 1,693 episodes, 40 tasks) | 1.9 GB | Policy training if needed |
| CureWM repo | code only | Perturbation engine to compare against, no data |
| WorldFailBench dataset, `ACERobotics/WorldFailBench` | 999 MB | First frames, simulator labels, 120 boundary pairs with videos. No action logs |

## 5. Cluster

- Slurm account `pi_donghyunkim_umass_edu` (partitions listed for it: long, normal, short. GPU partitions seen: `gpu`, `gpu-preempt`, `gpu-highvram` with A100, H100, L40S, A40, plus `gpupod-l40s`). Which of these the account can submit to is tested with the first smoke job.
- Scratch workspace `/scratch4/workspace/knaskar_umass_edu-contactblind`, expires 2027-01-15 unless extended.
