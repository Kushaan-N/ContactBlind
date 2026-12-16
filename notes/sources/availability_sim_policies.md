# Availability check: manipulation simulators, released policies, LIBERO world models

Checked on 2026-12-16. Every fact below was read from a page, file, or API listing opened during this check, and the URL follows it. Items marked UNVERIFIED were not opened or could not be confirmed. Items marked DERIVED are my own reading of opened source (for example classifying tasks by their names).

Nothing was installed, cloned, or downloaded. No simulator was run, so all statements about behavior come from source code, docs, and issue reports, not from execution.

## 0. Short answers

| Question | Answer |
|---|---|
| Primary environment | LIBERO (robosuite 1.4.x + MuJoCo), suite LIBERO-Goal |
| Does one suite cover all five task categories | Yes, LIBERO-Goal covers pick and place, push, open drawer, transport, and stove knob. It is the only suite with a push task. It has no "close" task. (DERIVED from https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/benchmark/libero_suite_task_map.py) |
| Distinct policy families with public weights that list LIBERO-Goal coverage | 20 with an opened model card or doc (section 2.1), plus about 12 more seen only in Hub listings (section 2.3) |
| Sources with multiple training checkpoints | Three found (section 2.2). All are weakly documented |
| Public LIBERO world model that takes actions | Yes: RynnVLA-002 / WorldVLA world model checkpoints per suite, plus smaller ones (section 5) |
| SimplerEnv Bridge has only four tasks, all pick and place, articulated only on Google Robot | True (section 3) |
| Main blockers | MuJoCo version sensitivity of init states, action replay is not reproducible across machines, loose success predicates, Python 3.8 vs 3.12 split between original LIBERO and LeRobot, noncommercial licenses on some weights |

---

## 1. LIBERO

### 1.1 License, versions, install

| Fact | Value | URL |
|---|---|---|
| Code license | MIT | https://github.com/Lifelong-Robot-Learning/LIBERO (README License table, and GitHub API license field) |
| Dataset license per README | CC BY 4.0 | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/README.md |
| Dataset license per HF card | apache-2.0 (conflicts with the README statement) | https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets |
| Last push to repo | 2025-03-15, 111 open issues | https://github.com/Lifelong-Robot-Learning/LIBERO |
| Python | README: `conda create -n libero python=3.8.13` | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/README.md |
| Torch in README | torch==1.11.0+cu113 | same |
| Pinned requirements | robosuite==1.4.0, numpy==1.22.4, robomimic==0.2.0, bddl==1.0.1, gym==0.25.2, transformers==4.21.1, hydra-core==1.2.0 | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/requirements.txt |
| MuJoCo pin | LIBERO itself does not pin mujoco. robosuite 1.4.0 requires `mujoco>=2.3.0` | https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/setup.py |
| robosuite license | MIT (LICENSE file at v1.4.0) | https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/LICENSE |
| Versions used by downstream evals | openpi LIBERO lock: Python 3.8, robosuite==1.4.1, mujoco==3.2.3, numpy==1.22.4 | https://github.com/Physical-Intelligence/openpi/blob/main/examples/libero/requirements.txt |
| | OpenVLA: robosuite==1.4.1 | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/libero_requirements.txt |
| | Cosmos3 LeRobot card: results measured with MuJoCo 2.3.7, robosuite 1.4.0, hf-libero 0.1.4. The card says the LeRobot lock file installs MuJoCo 3.8.1 and tells you to install 2.3.7 first | https://huggingface.co/lerobot/Cosmos3-Edge-Policy-LIBERO |
| LeRobot packaging | `requires-python = ">=3.12"`, extra `libero` installs `hf-libero>=0.1.6,<0.2.0` on Linux only | https://github.com/huggingface/lerobot/blob/main/pyproject.toml |

Headless rendering:

- robosuite 1.4.0 selects the GL backend from `MUJOCO_GL`. If GPU rendering is enabled and `MUJOCO_GL` is not `osmesa` or `glx`, it sets `egl` on Linux. Valid Linux values are `glx`, `egl`, `osmesa`. `MUJOCO_EGL_DEVICE_ID` must be one of `CUDA_VISIBLE_DEVICES`. https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/robosuite/utils/binding_utils.py
- LIBERO README training command exports `MUJOCO_EGL_DEVICE_ID=GPU_ID`. https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/README.md
- LeRobot docs: "export MUJOCO_GL=egl  # for headless servers (HPC, cloud)". https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx
- openpi suggests `MUJOCO_GL=glx` as the fallback "if you have egl errors". https://github.com/Physical-Intelligence/openpi/blob/main/examples/libero/README.md
- Open EGL issues exist in the LIBERO tracker: #115 "EGL ERROR" https://github.com/Lifelong-Robot-Learning/LIBERO/issues/115 , #91 "'NoneType' object has no attribute 'eglQueryString'" https://github.com/Lifelong-Robot-Learning/LIBERO/issues/91 , #56 "'MjRenderContextOffscreen' object has no attribute 'con'" https://github.com/Lifelong-Robot-Learning/LIBERO/issues/56 . I read the titles only, not the bodies.
- Whether EGL works on this specific cluster's GPU nodes is UNVERIFIED (nothing was run).

### 1.2 Controller and action space

| Fact | Value | URL |
|---|---|---|
| Robot and controller defaults | `robots=["Panda"]`, `controller="OSC_POSE"`, loaded through `suite.load_controller_config(default_controller=controller)` | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/env_wrapper.py |
| Control frequency | `control_freq=20` | same |
| Horizon | `horizon=1000`, `hard_reset=True` | same |
| OSC_POSE config (robosuite 1.4.0) | `control_delta: true`, `input_max: 1`, `input_min: -1`, `output_max: [0.05, 0.05, 0.05, 0.5, 0.5, 0.5]`, `output_min` the negatives, `kp: 150`, `damping_ratio: 1`, `impedance_mode: fixed`, `uncouple_pos_ori: true`, `ramp_ratio: 0.2`, `interpolation: null` | https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/robosuite/controllers/config/osc_pose.json |
| Sim timestep | `SIMULATION_TIMESTEP = 0.002` | https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/robosuite/macros.py |
| Action dimension | 7. README example uses `dummy_action = [0.] * 7`. LeRobot docs: "Continuous control in Box(-1, 1, shape=(7,)), 6D end-effector delta + 1D gripper" | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/README.md and https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx |
| No-op action used by evals | `[0, 0, 0, 0, 0, 0, -1]` | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/libero_utils.py |

DERIVED: an action of magnitude 1 on a position axis commands a 0.05 m delta target and on a rotation axis a 0.5 rad delta target per control step, and each 20 Hz control step spans 25 physics steps of 0.002 s. This follows from the config values above. I did not run it.

LeRobot's LIBERO wrapper also offers `control_mode` `relative` (default) or `absolute`. https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx

### 1.3 Cameras

| Fact | Value | URL |
|---|---|---|
| Wrapper default cameras | `camera_names=["agentview", "robot0_eye_in_hand"]`, `camera_heights=128`, `camera_widths=128`, depth off, segmentation optional | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/env_wrapper.py |
| Base domain default | `camera_names="agentview"`, 256x256. The scene also defines a `canonical_agentview` camera | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/bddl_base_domain.py |
| Resolution used by VLA evals | OpenVLA regenerates data at 256x256 and evaluates with `resolution=256`. openpi renders 256 and resizes to 224 | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/regenerate_libero_dataset.py and https://github.com/Physical-Intelligence/openpi/blob/main/examples/libero/main.py |
| LeRobot wrapper defaults | `observation_width=256`, `observation_height=256`, cameras `agentview_image,robot0_eye_in_hand_image` | https://github.com/huggingface/lerobot/blob/main/src/lerobot/sim/integrations/libero.py |
| Image orientation | OpenVLA rotates images 180 degrees (`img[::-1, ::-1]`) because the env returns them upside down on their platform | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/libero_utils.py |
| Segmentation | `SegmentationRenderEnv` gives instance segmentation | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/env_wrapper.py |

### 1.4 Ground truth access: poses, contacts, forces

- The wrapper exposes the simulator: `ControlEnv.sim` returns `self.env.sim`, and `get_sim_state()` returns `self.env.sim.get_state().flatten()`. https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/env_wrapper.py
- Object poses each step: LIBERO's own object sensors read `self.sim.data.body_xpos[...]` and `self.sim.data.body_xquat[...]`. https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/bddl_base_domain.py
- Contact pairs: robosuite `check_contact(geoms_1, geoms_2)` and `get_contacts(model)` both iterate `self.sim.data.contact[: self.sim.data.ncon]`. https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/robosuite/environments/base.py
- Raw MuJoCo handles: robosuite's `MjData` wraps `mujoco.MjData` as `_data`, and LIBERO already calls `mujoco.mj_step1(self.sim.model._model, self.sim.data._data)`. https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/robosuite/utils/binding_utils.py and https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/bddl_base_domain.py
- Contact forces: `mj_contactForce` is listed in the MuJoCo API reference. https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html . A GitHub code search for `mj_contactForce` inside robosuite returned no hits, so robosuite has no helper for it. Calling `mujoco.mj_contactForce(env.sim.model._model, env.sim.data._data, i, out)` per contact should work given the handles above, but this is DERIVED and was not executed.
- Wrist force/torque: robosuite single-arm robots expose `ee_force` and `ee_torque` properties. https://github.com/ARISE-Initiative/robosuite/blob/v1.4.0/robosuite/robots/single_arm.py
- Caveat on success labels: issue #157 (2026-09-26, open) audits all 130 tasks and reports that site-region `In()` ignores contact, orientation is never checked, and success is latched on the first true frame. It reports that on LIBERO-Spatial rollouts of pi0.5 and SmolVLA, 70% of successes (232/331) were credited while the gripper still held the bowl. https://github.com/Lifelong-Robot-Learning/LIBERO/issues/157 . These are the issue author's numbers, confirmed in a comment by a second user, not by me.

### 1.5 Determinism and replay

| Finding | URL |
|---|---|
| `set_init_state(init_state)` sets the flattened MuJoCo state, calls `sim.forward()`, then regenerates observations. Benchmark init states are loaded from `<task>.pruned_init` files with `torch.load` | https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/envs/env_wrapper.py and https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/benchmark/__init__.py |
| OpenVLA and openpi both carry the comment "IMPORTANT: seed seems to affect object positions even when using fixed initial state", and call `env.seed(...)` before use | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/libero_utils.py and https://github.com/Physical-Intelligence/openpi/blob/main/examples/libero/main.py |
| Evals wait 10 no-op steps after reset for objects to settle (`num_steps_wait = 10`) | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/run_libero_eval.py |
| Issue #16 "Issues with Playback" (open since 2024-03): replaying dataset actions diverges from logged states ("almost always at least 0.01 apart", sometimes above 1), and some replays fail where the logged demo succeeded. Maintainer reply: "The physics might be a bit different on different machines. If you want to replay data, you can directly reset to the sim state instead of replaying action sequences." | https://github.com/Lifelong-Robot-Learning/LIBERO/issues/16 |
| OpenVLA's regeneration script replays demo actions from `orig_states[0]`, drops no-op actions (all non-gripper dims below 1e-4 and gripper unchanged), and keeps only replays that end with `done`. Its header says "We filter out unsuccessful demonstrations." | https://github.com/openvla/openvla/blob/main/experiments/robot/libero/regenerate_libero_dataset.py |
| The count of demos lost to failed replay is not in the files I opened. The LeRobot docs give 1,693 episodes for the 40-task dataset, which is below 40 x 50 = 2,000 | https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx |
| Issue #141 (2026-04, open): the `on_the_ramekin` init state leaves the bowl above the ramekin. A commenter reports that with MuJoCo 3.2.7, 3.3.0, 3.3.7 the bowl seats (xy drift 1.45 cm), and with 3.4.0, 3.6.0, 3.8.1 it ends tilted on the rim (xy drift 3.72 cm), bit-identical across the 50 init states within each version | https://github.com/Lifelong-Robot-Learning/LIBERO/issues/141 |
| LeRobot: soft resets "are not bit-identical to hard resets after the environment's settling steps". It advises hard resets for benchmark reproduction, and the same `--seed` with `--env.init_states=true` to compare two policies on the same episodes | https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx |
| Issue #71: HDF5 `states` are flattened MuJoCo states, with a different length per scene | https://github.com/Lifelong-Robot-Learning/LIBERO/issues/71 |

Reading of the above: resetting from a saved flattened state is the supported and reliable path. Open-loop replay of demonstration actions is not reliable across machines or MuJoCo versions. Same-machine, same-version bit reproducibility of a rollout is not stated anywhere I opened, so treat it as UNVERIFIED until tested.

### 1.6 Task language strings

`task.language` is built from the BDDL file name by replacing underscores with spaces (and stripping the scene prefix for LIBERO-10/90). https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/benchmark/__init__.py . The strings below are therefore exact as policies see them through the benchmark API.

Note: the BDDL `(:language ...)` field can differ. For `open_the_middle_drawer_of_the_cabinet` it reads "Open the middle layer of the drawer". https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/bddl_files/libero_goal/open_the_middle_drawer_of_the_cabinet.bddl

LIBERO-Goal, all 10 tasks, in file order (source: https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/libero/libero/benchmark/libero_suite_task_map.py). Categories are DERIVED from the task names.

| File index | Language string | Category |
|---|---|---|
| 0 | open the middle drawer of the cabinet | (iii) articulated open |
| 1 | put the bowl on the stove | (i) pick and place |
| 2 | put the wine bottle on top of the cabinet | (i), (iv) transport of a tall object |
| 3 | open the top drawer and put the bowl inside | (iii) + (i) |
| 4 | put the bowl on top of the cabinet | (i), (iv) |
| 5 | push the plate to the front of the stove | (ii) push |
| 6 | put the cream cheese in the bowl | (i) |
| 7 | turn on the stove | (v) stove knob |
| 8 | put the bowl on the plate | (i) |
| 9 | put the wine bottle on the rack | (i), (iv) |

Goal predicates read from BDDL: push task `(On plate_1 main_table_stove_front_region)`, stove task `(Turnon flat_stove_1)`, drawer task `(Open wooden_cabinet_1_middle_region)`. https://github.com/Lifelong-Robot-Learning/LIBERO/tree/master/libero/libero/bddl_files/libero_goal

A model card for a single-task ACT policy refers to "put the bowl on the plate" as `libero_goal`, `task_id = 8`, which matches the file order above. https://huggingface.co/Harrysunshine/libero-act-sim-goal

Other suites (same source file):

| Suite | Tasks | Categories present (DERIVED) |
|---|---|---|
| LIBERO-Spatial (10) | All are "pick up the black bowl ... and place it on the plate" with 10 spatial variants (between the plate and the ramekin, next to the ramekin, from table center, on the cookie box, in the top drawer of the wooden cabinet, on the ramekin, next to the cookie box, on the stove, next to the plate, on the wooden cabinet) | (i), (iv) only |
| LIBERO-Object (10) | "pick up the X and place it in the basket" for X in alphabet soup, cream cheese, salad dressing, bbq sauce, ketchup, tomato sauce, butter, milk, chocolate pudding, orange juice | (i), (iv) only |
| LIBERO-10 (10) | "turn on the stove and put the moka pot on it" (v + i), "put the black bowl in the bottom drawer of the cabinet and close it" (i + iii close), "put the yellow and white mug in the microwave and close it" (i + iii close), plus seven two-object pick and place tasks | (i), (iii close only), (iv), (v). No push |
| LIBERO-90 (90) | Articulated: "close the top drawer of the cabinet", "open the bottom drawer of the cabinet", "open the top drawer of the cabinet", "close the bottom drawer of the cabinet", "close the bottom drawer of the cabinet and open the top drawer", "close the microwave", "open the microwave". Stove: "turn on the stove", "turn off the stove", "turn on the stove and put the frying pan on it". Many pick and place and stacking tasks | (i), (iii open and close, drawer and microwave), (iv), (v). No push |

The string "push" appears only in LIBERO-Goal. So LIBERO-Goal is the single suite that covers all five categories. If "close" or the microwave is needed, add LIBERO-90 KITCHEN_SCENE6/7/10 tasks, but far fewer released policies are trained on LIBERO-90.

### 1.7 Demonstration datasets

| Dataset | Format | Size (summed from HF file metadata) | URL |
|---|---|---|---|
| Official LIBERO, libero_spatial | HDF5, one file per task | 10 files, 6.24 GB | https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets |
| libero_object | HDF5 | 10 files, 7.44 GB | same |
| libero_goal | HDF5 | 10 files, 6.37 GB (0.45 to 1.02 GB per task) | same |
| libero_10 | HDF5 | 10 files, 13.73 GB | same |
| libero_90 | HDF5 | 90 files, 66.66 GB | same |
| OpenVLA modified (no no-ops, 256 px, successes only) | RLDS | 10.23 GB (README says about 10 GB) | https://huggingface.co/datasets/openvla/modified_libero_rlds |
| lerobot/libero | LeRobot v3.0, MP4 | 1.9 GB. 1,693 episodes, 273,465 frames, 40 tasks, 2 cameras at 256x256, state 8, action 7 | https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx |
| HuggingFaceVLA/libero | LeRobot v3.0, PNG in parquet | 69.9 GB, same episodes | same |
| physical-intelligence/libero | used by openpi configs | size not checked | https://github.com/Physical-Intelligence/openpi/blob/main/src/openpi/training/config.py |

HDF5 contents: each demo has `states` (flattened MuJoCo state), `actions`, `robot_states`, and `obs` with `agentview_rgb`, `eye_in_hand_rgb`, `ee_states`, `gripper_states`, `joint_states`. Read from the keys used in https://github.com/openvla/openvla/blob/main/experiments/robot/libero/regenerate_libero_dataset.py and the layout quoted in https://github.com/Lifelong-Robot-Learning/LIBERO/issues/71 . Each suite has 50 demos per task, 500 per suite, per https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B .

Download command: `python benchmark_scripts/download_libero_datasets.py --datasets libero_goal --use-huggingface`. https://github.com/Lifelong-Robot-Learning/LIBERO/blob/master/README.md

### 1.8 Variants that perturb object positions

| Variant | What it adds | Status and license | URL |
|---|---|---|---|
| LIBERO-plus | 10,030 task variants over 7 perturbation dimensions: objects layout (confounding objects and target object displacement), camera viewpoints, robot initial states, language, light, background textures, sensor noise. Drop-in replacement for the `libero` package. Evaluation uses 1 trial per task variant. Leaderboard rows opened: OpenVLA 15.6 total, OpenVLA-OFT 69.6, OpenVLA-OFT_w 55.8, NORA 39.0, WorldVLA 25.0, UniVLA 43.9, pi0 53.6 | Repo pushed 2026-01-21. GitHub API shows no license | https://github.com/sylvestf/LIBERO-plus |
| LIBERO-plus data | Assets, RLDS, LeRobot, and per-suite datasets | sizes not checked | https://huggingface.co/datasets/Sylvest/LIBERO-plus , https://huggingface.co/datasets/Sylvest/libero_plus_rlds , https://huggingface.co/datasets/Sylvest/libero_plus_lerobot , https://huggingface.co/datasets/Sylvest/libero_plus_data_4suite |
| LIBERO-plus in LeRobot | Supported as an env. The four perturbed suites replace the originals in that fork, LIBERO-90 stays unperturbed | docs opened | https://github.com/huggingface/lerobot/blob/main/docs/source/libero_plus.mdx |
| LIBERO-plus policies | `Sylvest/openvla-7b-oft-finetuned-libero-plus-mixdata`, `lerobot/smolvla_libero_plus` | Hub listing only, cards not opened | https://huggingface.co/Sylvest/openvla-7b-oft-finetuned-libero-plus-mixdata , https://huggingface.co/lerobot/smolvla_libero_plus |
| LIBERO-Pro2.0 | 42 perturbation types (22 static, 20 runtime) over Condition, Environment, Observation, Execution, Robot, Language. 1,646 task-perturbation instances over 32 training tasks and 8 held-out tasks. 39,390 demonstration trajectories in native HDF5 (released 2026-10-14). Leaderboards for 17 policies | Repo pushed 2026-12-02. GitHub API shows no license. The README mentions a `LICENSE_NOTICE.md` inside the eval download, which I did not open | https://github.com/LIBERO-Pro-Team/LIBERO-Pro2.0 , data: https://huggingface.co/datasets/zhouxueyang/LIBERO-Pro2.0-Train and https://huggingface.co/datasets/zhouxueyang/LIBERO-Pro2.0-Eval |
| LIBERO-PRO (original) | Described in the Pro2.0 README as the earlier work on changes in task conditions, object configurations, and environments | Dataset repo exists (https://huggingface.co/datasets/zhouxueyang/LIBERO-Pro). Original code repo not opened: UNVERIFIED | https://github.com/LIBERO-Pro-Team/LIBERO-Pro2.0 |
| LIBERO-X | "Robustness Litmus for Vision-Language-Action Models", MIT, pushed 2026-04-28 | Search listing only, README not opened: UNVERIFIED | https://github.com/meituan/LIBERO-X |

---

## 2. Released policy checkpoints that run on LIBERO

All LIBERO policies below output 7-dim actions for the same OSC delta controller unless noted. "3p" means third-person agentview camera, "wrist" means `robot0_eye_in_hand`.

### 2.1 Policies with an opened card, README, or doc

| # | Policy | Weights | License | Suites | Inputs | Action chunk | Reported success (S / O / G / 10) | Size, VRAM |
|---|---|---|---|---|---|---|---|---|
| 1 | OpenVLA 7B LoRA fine-tunes | https://huggingface.co/openvla/openvla-7b-finetuned-libero-goal (also -spatial, -object, -10) | MIT (card) | One checkpoint per suite | 3p image only (eval code reads only `agentview_image`), language. No wrist, no proprio | Single step (README example calls `predict_action` for one 7-DoF action) | 84.7 / 88.4 / 79.2 / 53.7, avg 76.5, 3 seeds x 500 rollouts (https://github.com/openvla/openvla/blob/main/README.md) | 15.1 GB safetensors (file listing). VRAM not stated on the card |
| 2 | OpenVLA-OFT | https://huggingface.co/moojink/openvla-7b-oft-finetuned-libero-goal (also -spatial, -object, -10, and combined -spatial-object-goal-10) | MIT (card) | Per suite, plus one combined policy | 3p + wrist + 8-dim proprio (`num_images_in_input = 2`, `use_proprio = True`, `PROPRIO_DIM 8`) | 8 (`NUM_ACTIONS_CHUNK: 8`) | Avg 97.1 task-specific, 96.8 combined (https://github.com/moojink/openvla-oft/blob/main/LIBERO.md). Per suite 97.6 / 98.4 / 97.9 / 94.5 as quoted in the VLA-Adapter card table (https://huggingface.co/VLA-Adapter/LIBERO-Goal) | About 15.4 GB. "1 GPU with ~16 GB VRAM for LIBERO sim benchmark tasks" (https://github.com/moojink/openvla-oft/blob/main/README.md) |
| 3 | pi0.5 (openpi) | `gs://openpi-assets/checkpoints/pi05_libero` (https://github.com/Physical-Intelligence/openpi) | Repo Apache-2.0. Checkpoint license not stated in the files opened | One checkpoint for all four suites | 3p + wrist at 224 (resize with pad from 256) + state | Eval executes 5 of the predicted chunk (`replan_steps = 5`) | "pi0.5 @ 30k": 98.8 / 98.2 / 98.0 / 92.4, avg 96.85 (https://github.com/Physical-Intelligence/openpi/blob/main/examples/libero/README.md) | Inference "> 8 GB" (https://github.com/Physical-Intelligence/openpi/blob/main/README.md) |
| 4 | pi0.5 (LeRobot port) | https://huggingface.co/lerobot/pi05_libero_finetuned_v044 , base https://huggingface.co/lerobot/pi05_libero_base , also https://huggingface.co/lerobot/pi05_libero_finetuned_quantiles_v044 | gemma (card) | All four | Multi-view images + state + language | Docs evaluate with `n_action_steps=10` | 97.0 / 99.0 / 98.0 / 96.0, avg 97.5, 10 episodes per task (https://github.com/huggingface/lerobot/blob/main/docs/source/libero.mdx) | 7.47 GB |
| 5 | pi0 (LeRobot port) | https://huggingface.co/lerobot/pi0_libero_finetuned_v044 , base https://huggingface.co/lerobot/pi0_libero_base | gemma (card) | "trained and evaluated on LIBERO tasks" | Multi-view images + state + language | not read | Not on the card: UNVERIFIED | not checked |
| 6 | pi0-FAST (LeRobot port) | https://huggingface.co/lerobot/pi0fast-libero-v044 and https://huggingface.co/lerobot/pi0fast-libero | gemma (card) | All four | Multi-view images + state + language | FAST tokens, autoregressive | 70.0 / 100.0 / 100.0 / 60.0, avg 82.5 (https://github.com/huggingface/lerobot/blob/main/docs/source/pi0fast.mdx) | not checked |
| 7 | openpi pi0 and pi0-FAST LIBERO | Only training configs `pi0_libero`, `pi0_fast_libero` are in the repo. The README checkpoint table lists only pi0.5-LIBERO as a released LIBERO checkpoint | n/a | n/a | n/a | n/a | n/a | https://github.com/Physical-Intelligence/openpi/blob/main/README.md |
| 8 | SmolVLA | https://huggingface.co/lerobot/smolvla_libero (also https://huggingface.co/HuggingFaceVLA/smolvla_libero) | apache-2.0 (card) | Dataset `lerobot/libero` (40 tasks) | 2 cameras at 256x256 + 8-dim state (config.json) | `chunk_size 50`, `n_action_steps 10` | Not on the card: UNVERIFIED | 0.91 GB. VLM is SmolVLM2-500M |
| 9 | X-VLA | https://huggingface.co/lerobot/xvla-libero , original https://huggingface.co/2toINF/X-VLA-Libero | apache-2.0 | LIBERO | Multi-view images + state + language | flow matching, chunk not read | "Achieves 93% success rate on LIBERO benchmarks" (https://github.com/huggingface/lerobot/blob/main/docs/source/xvla.mdx) | 879.7M params |
| 10 | GR00T N1.7 (Isaac-GR00T format) | https://huggingface.co/nvidia/GR00T-N1.7-LIBERO (folders libero_spatial, libero_object, libero_goal, libero_10) | NVIDIA Open Model License (card) | One per suite | Images + proprio + language | flow matching action chunk | Spatial 97.65, Goal 97.5, Object 98.45, Long 94.35, at 20K steps (https://github.com/NVIDIA/Isaac-GR00T/blob/main/examples/LIBERO/README.md) | 6.9 GB per suite, 3B params |
| 11 | GR00T N1.7 (LeRobot format) | https://huggingface.co/nvidia/gr00t17-lerobot-libero_goal-640 (also _spatial, _object, _10) | apache-2.0 (card) | One per suite | wrist 256x256 + 3p 256x256 + state 8 | not read | 95 / 100 / 98 / 93 (https://github.com/huggingface/lerobot/blob/main/docs/source/groot.mdx) | 3144M params. 20,000 steps, batch 320 |
| 12 | Cosmos Policy | https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B | NVIDIA One-Way Noncommercial License (NSCLv1) | All four in one model | 3p 224 + wrist 224 + 9-dim proprio + language | 16 | 98.1 / 100.0 / 98.2 / 97.6, avg 98.5 | 2B params. 6.8 GB VRAM for LIBERO inference |
| 13 | Cosmos3-Edge-Policy and Cosmos3-Nano-Policy | https://huggingface.co/lerobot/Cosmos3-Edge-Policy-LIBERO , https://huggingface.co/lerobot/Cosmos3-Nano-Policy-LIBERO | openmdw1.1 (card) | All four in one model | 3p + wrist at 256, no state | 16, 10D internal action converted to 7D | Edge 98.6 / 99.4 / 97.2 / 96.6. Nano 98.0 / 99.4 / 97.4 / 96.8. 500 episodes per suite | not checked |
| 14 | MolmoAct2 | https://huggingface.co/allenai/MolmoAct2-LIBERO , LeRobot: https://huggingface.co/allenai/MolmoAct2-LIBERO-LeRobot | No license tag in Hub metadata | All four mixed | agentview + wrist + state | continuous flow matching | LeRobot 98.4 / 100.0 / 98.0 / 96.6, original 97.8 / 100.0 / 97.8 / 93.2 (https://github.com/huggingface/lerobot/blob/main/docs/source/molmoact2.mdx) | 5442M params |
| 15 | VLA-JEPA | https://huggingface.co/lerobot/VLA-JEPA-LIBERO | not read | Four suites evaluated | agentview + wrist | action dim 7 | 95.0 / 100.0 / 98.0 / 93.0, 100 episodes per suite (https://github.com/huggingface/lerobot/blob/main/docs/source/vla_jepa.mdx) | not checked |
| 16 | Evo-1 | https://huggingface.co/zuoxingdong/evo1_libero , original https://huggingface.co/MINT-SJTU/Evo1_LIBERO | not read | Four suites | not read | not read | 97.0 / 99.2 / 96.6 / 93.8 on 500 episodes per suite (https://github.com/huggingface/lerobot/blob/main/docs/source/evo1.mdx) | not checked |
| 17 | DM0.5 | https://huggingface.co/lerobot/dm05_libero | not read | All 40 tasks | front + wrist, `add_state false` | not read | 49/50, 50/50, 50/50, 48/50 (https://github.com/huggingface/lerobot/blob/main/docs/source/dm05.mdx) | 50,000 steps |
| 18 | FastWAM | https://huggingface.co/lerobot/fastwam_libero_uncond_2cam224 | not read | Four suites | 2 cameras at 224 | docs use `n_action_steps=10` | 97.6 / 99.0 / 95.0 / 94.0, 500 episodes per suite (https://github.com/huggingface/lerobot/blob/main/docs/source/fastwam.mdx) | not checked |
| 19 | VLA-0 | https://huggingface.co/ankgoyal/vla0-libero | CC BY-NC 4.0 plus Qwen Research License for the base (https://github.com/NVlabs/vla0) | One model, eval per suite and task | 2 camera images at 224 tiled, no state field in config | `horizon: 8`, eval uses action horizon 1 with ensemble of 8 | 94.7 avg (README). Per suite not read | 15.0 GB `model_last.pth`, Qwen2.5-VL-3B |
| 20 | VLA-Adapter | https://huggingface.co/VLA-Adapter/LIBERO-Goal (also -Spatial, -Object, -Long, and "-Pro" variants) | MIT | Per suite | image + text | not read | Own numbers were past the part of the card I read: UNVERIFIED | 1252.6M params |
| 21 | FLOWER VLA | https://huggingface.co/mbreuss/flower_libero_goal (also _spatial, _object, _10, _90) | MIT | Per suite, includes LIBERO-90 | static + gripper cameras + language | (B, T, 7) delta EEF | Goal 96.65 with per-task rates on the card (push the plate 94.07, open the top drawer and put the bowl inside 84.29, turn on the stove 100) | about 1B params |
| 22 | WorldVLA | https://huggingface.co/Alibaba-DAMO-Academy/WorldVLA (model_256 and model_512, per suite) | apache-2.0 | Per suite | image + text | not read | 256: 85.6 / 89.0 / 82.6 / 59.0. 512: 87.6 / 96.2 / 83.4 / 60.0 | Chameleon-7B base |
| 23 | MiniVLA | https://huggingface.co/Stanford-ILIAD/minivla-libero90-prismatic , -vq-, -history2-vq-, -wrist-vq- variants | MIT | LIBERO-90 only (not LIBERO-Goal) | 3p image, variants with history 2 or wrist | VQ action chunk variants | Not on the card or the README part I read: UNVERIFIED | 1B params |
| 24 | ACT, single task | https://huggingface.co/Harrysunshine/libero-act-sim-goal | apache-2.0 | LIBERO-Goal task 8 only (put the bowl on the plate) | 3p + wrist at 256 + state 8 | `chunk_size=100`, `n_action_steps=100` | 100% (10/10) on that one task | 51.7M params |
| 25 | Diffusion Policy (LeRobot), weak | https://huggingface.co/iFaz/diffusion-libero_goal-seed3-15000 | apache-2.0 | LIBERO-Goal | LeRobot defaults | LeRobot defaults | 0.0% over 10 episodes (card) | 15,000 steps, batch 8 |

Notes on the specific names in the request:

- Octo: I found no official Octo LIBERO checkpoint. OpenVLA's README reports "Octo fine-tuned" at 78.9 / 85.7 / 84.6 / 51.1 and "Diffusion Policy from scratch" at 78.3 / 92.5 / 68.3 / 50.5 but links weights only for OpenVLA. https://github.com/openvla/openvla/blob/main/README.md . Community repos exist in the Hub listing, cards not opened, UNVERIFIED: https://huggingface.co/akuramshin/octo-libero-100-finetuned , https://huggingface.co/cyrusneary/octo-finetuned-libero , https://huggingface.co/swn21/octo-libero-spatial-ft , https://huggingface.co/vrfai/octo-small-libero-gguf .
- Diffusion Policy and ACT: only community LeRobot checkpoints were found (rows 24 and 25, plus many unread ones such as https://huggingface.co/ttotmoon/diffusion-libero-v3 , https://huggingface.co/AmberHyunKIM/act_libero_goal_task0). No canonical release.
- GR00T N1.5 and N1.6: community repos only, UNVERIFIED: https://huggingface.co/youliangtan/gr00t-n1.5-libero-goal-posttrain , https://huggingface.co/0xAnkitSingh/GR00T-N1.6-LIBERO .

### 2.2 Sources that publish multiple training checkpoints (early, mid, late)

| Source | What is there | Caveats | URL |
|---|---|---|---|
| pmoller pi0.5 on LIBERO-Goal | 24 separate repos `pmoller/pi05_libero_goal_002500` through `_060000` in steps of 2,500, uploaded 2026-11-24 and 25. Config: `type pi05`, inputs two 256x256 images + state 8, action 7, `chunk_size 50`, `n_action_steps 50`, `pretrained_path lerobot/pi05_base`, float32 | No README, no license, no reported success rates, 16.6 GB each (about 400 GB for all). Single anonymous uploader | https://huggingface.co/pmoller/pi05_libero_goal_002500 ... https://huggingface.co/pmoller/pi05_libero_goal_060000 |
| HuggingFaceVLA SmolVLA checkpoints | One repo with folders 020000, 040000, 060000, 080000, 100000, each with `pretrained_model` and `training_state` | README says "DEPRECIATED. PLEASE USE: HuggingFaceVLA/smolvla_libero". Config differs from the current release: keys `image` and `wrist_image`, no state input, `n_action_steps 1`, VLM SmolVLM2-2.2B, 5.69 GB per checkpoint. May need key remapping in current LeRobot | https://huggingface.co/HuggingFaceVLA/smolvla_libero_ckpts |
| GR00T N1.7 LIBERO | `libero_goal/` contains a `global_step18000` folder next to the final weights and a `trainer_state.json` | One intermediate step only. Folder contents not listed | https://huggingface.co/nvidia/GR00T-N1.7-LIBERO |
| vla-ustc world model tunes | `..._8k_tune`, `_s4k`, `_s6k` variants | These are world models, not policies, mostly gated | https://huggingface.co/vla-ustc |

Other step-tagged or RL-stage repos seen in listings, cards not opened, UNVERIFIED: https://huggingface.co/Miical/pi05-libero-spatial-sft-step-100 , https://huggingface.co/RLinf/RLinf-Pi05-LIBERO-SFT , https://huggingface.co/RLinf/RLinf-OpenVLAOFT-GRPO-LIBERO-goal , https://huggingface.co/Haozhan72/Openvla-oft-SFT-libero-goal-traj1 (name suggests a one-trajectory fine-tune, likely a weak policy), https://huggingface.co/qrvmil/pi05-libero-goal-plate_front_stove-20261116 (single-task pi0.5 on the push task).

### 2.3 Further LIBERO policies seen only in Hub listings (cards not opened, all details UNVERIFIED)

NORA (https://huggingface.co/declare-lab/nora-finetuned-libero-goal and nora-long), InternVLA-M1 (https://huggingface.co/InternRobotics/InternVLA-M1-LIBERO-Goal), InternVLA-A1.5 (https://huggingface.co/InternRobotics/InternVLA-A1.5-Libero), BitVLA (https://huggingface.co/hongyuw/ft-bitvla-bitsiglipL-224px-libero_goal-bf16), MolmoAct-7B-D (https://huggingface.co/allenai/MolmoAct-7B-D-LIBERO-Goal-0812), Spatial Forcing (https://huggingface.co/haofuly/spatial-forcing-7b-finetuned-libero-goal), UniVLA (https://huggingface.co/qwbu/univla-7b-224-sft-libero), Xiaomi-Robotics-0 (https://huggingface.co/XiaomiRobotics/Xiaomi-Robotics-0-LIBERO, apache-2.0 per metadata), MemVLA (https://huggingface.co/shihao1895/memvla-libero-goal), CLIP-RT (https://huggingface.co/clip-rt/clip-rt-finetuned-libero-goal), StarVLA variants (https://huggingface.co/StarVLA/Qwen2.5-VL-OFT-LIBERO-4in1 and others), RynnVLA-002 VLA model (https://huggingface.co/Alibaba-DAMO-Academy/RynnVLA-002, folder VLA_model_256/libero_goal), UnifoLM-VLA (https://huggingface.co/unitreerobotics/UnifoLM-VLA-Libero), SimVLA (https://huggingface.co/YuankaiLuo/SimVLA-LIBERO), SANA-Robot-AR (https://huggingface.co/Efficient-Large-Model/SANA-Robot-AR-LIBERO), LingBot-VA (https://huggingface.co/lerobot/lingbot_va_libero_long, LIBERO-Long only by name).

### 2.4 Count for "about 20 distinct policies of varying quality on the same tasks"

On LIBERO-Goal, with an opened card or doc showing public weights: OpenVLA, OpenVLA-OFT (per suite and combined), pi0.5 openpi, pi0.5 LeRobot, pi0 LeRobot, pi0-FAST LeRobot, SmolVLA, X-VLA, GR00T N1.7 (two formats), Cosmos Policy, Cosmos3 Edge, Cosmos3 Nano, MolmoAct2, VLA-JEPA, Evo-1, DM0.5, FastWAM, VLA-0, VLA-Adapter, FLOWER, WorldVLA (256 and 512). That is 20 or more model families.

The quality spread is the weak point. Almost all of these report 93% to 100% on LIBERO-Goal. Verified lower-quality points are few: OpenVLA at 79.2, WorldVLA at 82.6 and 83.4, one Diffusion Policy at 0%. To fill the middle of the range you would rely on the pmoller checkpoint series (no reported rates), the deprecated SmolVLA step checkpoints, or evaluating strong policies under LIBERO-plus perturbations, where the published totals drop to 15.6 to 69.6.

Input compatibility: OpenVLA uses the third-person camera only. Cosmos3 uses two cameras and no state. Most others need third-person + wrist + proprio (8-dim eef pos, axis-angle, gripper qpos in LeRobot; Cosmos Policy uses 9-dim with quaternion). All can be served from the same env observation dict.

---

## 3. SimplerEnv

| Fact | Value | URL |
|---|---|---|
| License | MIT, pushed 2026-09-30, branches `main` and `maniskill3` | https://github.com/simpler-env/SimplerEnv |
| Main branch stack | SAPIEN + CPU ManiSkill2 (`mani_skill2_real2sim`) | https://github.com/simpler-env/SimplerEnv/blob/main/README.md |
| Control frequency | Google Robot 3 Hz, Bridge 5 Hz, sim about 500 Hz | same |

Exact task lists from `ENVIRONMENTS` in https://github.com/simpler-env/SimplerEnv/blob/main/simpler_env/__init__.py :

WidowX (Bridge), 4 tasks:

| Task name | Env id |
|---|---|
| widowx_spoon_on_towel | PutSpoonOnTableClothInScene-v0 |
| widowx_carrot_on_plate | PutCarrotOnPlateInScene-v0 |
| widowx_stack_cube | StackGreenCubeOnYellowCubeBakedTexInScene-v0 |
| widowx_put_eggplant_in_basket | PutEggplantInBasketScene-v0 |

Google Robot, 21 entries: google_robot_pick_coke_can, google_robot_pick_horizontal_coke_can, google_robot_pick_vertical_coke_can, google_robot_pick_standing_coke_can, google_robot_pick_object, google_robot_move_near_v0, google_robot_move_near_v1, google_robot_move_near, google_robot_open_drawer, google_robot_open_top_drawer, google_robot_open_middle_drawer, google_robot_open_bottom_drawer, google_robot_close_drawer, google_robot_close_top_drawer, google_robot_close_middle_drawer, google_robot_close_bottom_drawer, google_robot_place_in_closed_drawer, google_robot_place_in_closed_top_drawer, google_robot_place_in_closed_middle_drawer, google_robot_place_in_closed_bottom_drawer, google_robot_place_apple_in_closed_top_drawer.

Answer to the direct question: true. The Bridge set has exactly four tasks and all four are pick and place (one is stacking). Drawer open, close, and place-in-closed-drawer tasks exist only for the Google Robot. There is no push task in either set.

ManiSkill3 branch: only the four WidowX tasks are ported, as `...-v1` env ids with GPU parallel sim, and the envs live in the ManiSkill repo under `mani_skill/envs/tasks/digital_twins/bridge_dataset_eval`. Needs an NVIDIA GPU, RTX preferred. https://github.com/simpler-env/SimplerEnv/tree/maniskill3 and https://github.com/haosulab/ManiSkill/tree/main/mani_skill/envs/tasks/digital_twins . Action format there: `action[:3]` delta xyz, `action[3:6]` delta rotation in axis-angle, `action[6:7]` gripper.

Policies with released checkpoints usable in SimplerEnv:

| Policy | Evidence | URL |
|---|---|---|
| RT-1 (RT-1-X, RT-1-Converged at step 400120, RT-1-15% at step 58240, RT-1-Begin at step 1120) | README download section. This is a ready-made early, mid, late series | https://github.com/simpler-env/SimplerEnv/blob/main/README.md |
| Octo (octo-1.0 commit pinned, checkpoints from Hugging Face) | same | same |
| OpenVLA, CogACT, SpatialVLA, pi0 and pi0-FAST (openpi and LeRobot versions) | Support table in the SimplerEnv-OpenVLA fork (MIT) | https://github.com/DelinQu/SimplerEnv-OpenVLA |
| open-pi-zero | Four checkpoints: Bridge-Uniform, Bridge-Beta, Fractal-Uniform, Fractal-Beta (MIT repo) | https://github.com/allenzren/open-pi-zero |
| GR00T N1.7 | Card lists "SimplerEnv Bridge" and "SimplerEnv Fractal" post-trained versions | https://huggingface.co/nvidia/GR00T-N1.7-LIBERO |
| MiniVLA | `minivla-vq-bridge-prismatic` on the Hub and a simpler eval script noted in the README | https://huggingface.co/Stanford-ILIAD/minivla-vq-bridge-prismatic , https://github.com/Stanford-ILIAD/openvla-mini |
| X-VLA | LeRobot doc mentions Simpler-WidowX results. Checkpoint location not read: UNVERIFIED | https://github.com/huggingface/lerobot/blob/main/docs/source/xvla.mdx |

Contact-force access and determinism in the ManiSkill2-based main branch were not checked: UNVERIFIED.

---

## 4. ManiSkill 3 (brief)

| Topic | Finding | URL |
|---|---|---|
| License | Code Apache-2.0. "All rigid body environments in ManiSkill are licensed under fully permissive licenses (e.g., Apache-2.0). The assets are licensed under CC BY-NC 4.0." | https://github.com/haosulab/ManiSkill/blob/main/README.md |
| Contact forces | `ManiSkillScene.get_pairwise_contact_forces(obj1, obj2)` and `get_pairwise_contact_impulses(obj1, obj2)` return per-env 3-vectors between two actors or links, on CPU and GPU sim. Also `get_contacts()` | https://github.com/haosulab/ManiSkill/blob/main/mani_skill/envs/scene.py |
| Determinism, RNG | Batched per-env seeded RNG. `env.reset(seed=[...])` gives per-env determinism of randomization. Env state (poses, velocities, joint states) can be saved and set | https://github.com/haosulab/ManiSkill/blob/main/docs/source/user_guide/concepts/rng.md |
| Determinism, replay | "replaying actions/converting actions can fail due to non-determinism in simulation. Thus, replaying trajectories by environment states is required by passing --use-env-states" | https://github.com/haosulab/ManiSkill/blob/main/docs/source/user_guide/datasets/replay.md |
| VLAs tested | Octo, RDT-1B, RT-x. Octo and RT via the SIMPLER real2sim envs | https://github.com/haosulab/ManiSkill/blob/main/docs/source/user_guide/vision_language_action_models/index.md |
| Fit for this project | Good ground truth, but the released-policy ecosystem on ManiSkill tasks is small compared to LIBERO, and the real2sim tasks are the four Bridge pick and place tasks only | see section 3 |

---

## 5. World models already fine-tuned on LIBERO with public weights

| Model | Weights | License | Conditioning and action format | Resolution, views | Notes |
|---|---|---|---|---|---|
| RynnVLA-002 world model (successor of WorldVLA, same GitHub repo) | https://huggingface.co/Alibaba-DAMO-Academy/RynnVLA-002 , folders `World_model_512/{libero_goal, libero_object, libero_spatial, libero_10}` and `Action_World_model_512/{...}` | HF card metadata has no license field. GitHub API shows no license for https://github.com/alibaba-damo-academy/WorldVLA . UNVERIFIED | "World Model (Action + Image -> Image)": prompt is "Generate the next image based on the provided sequence of historical images and corresponding actions" with images of both views at step t, one `action_k.npy`, and both views at step t+1 as output. Actions come from the LIBERO dataset (7-dim), tokenized by the model. Per-step action, not a chunk, in the example | 512x512 for world model training, third view + wrist | Best match to the request. Per-suite checkpoints. README reports world model metrics per suite. File sizes not checked. Chameleon / Lumina-mGPT-7B base |
| WorldVLA | https://huggingface.co/Alibaba-DAMO-Academy/WorldVLA (`model_256`, `model_512`, per suite) | apache-2.0 (card) | Card describes a unified model with a world model mode "generates the next frame given the current frame and action control" | 256 and 512, third view | Whether the listed per-suite checkpoints are the ones to use in world model mode was not confirmed: partly UNVERIFIED |
| VLA-RFT world model | https://huggingface.co/VLA-RFT/WorldModel-Libero-Goal (also -Spatial, -Object, -10) | MIT (card) | Paper abstract in README: simulator "predicts future visual observations conditioned on actions". Config: 12-layer Llama-style autoregressive model, hidden 768, vocab 9008 | Resolution, views, action format: UNVERIFIED (empty card) | 508 MB each. GitHub TODO still lists "Release pre-trained World Model weights" as unchecked: https://github.com/OpenHelix-Team/VLA-RFT |
| vla-ustc Emu3 world model | https://huggingface.co/vla-ustc/world_model_libero_action_4k_4frms_tune (ungated). Others in the org are gated: https://huggingface.co/vla-ustc/world_model_libero_action_8k_tune | none stated | Config: `Emu3MoE`, `action_dim: 7`, `image_area: 262144` | 512x512 equivalent area (DERIVED from image_area). Views UNVERIFIED | No card, about 17 GB, no usage code linked |
| DINO-WM safety filter | https://huggingface.co/abyssrz/dino-wm-libero | MIT | 7-DoF delta actions embedded to 10-dim, 8-dim proprio, context 3 frames, predicts 1 | 224x224 DINOv2 ViT-S/14 features for front and wrist cameras (latent space, with a separate VQVAE decoder) | Trained on LIBERO-Object only, built for backdoor and failure detection. Not LIBERO-Goal |
| Action-conditioned SVD | https://huggingface.co/MAMBA4L/Libero_action_conditioned_svd | none stated | UNVERIFIED | UNVERIFIED | Only a `checkpoint-152000` folder, no card |
| Cosmos Policy (joint policy, world model, value) | https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B | NSCLv1, noncommercial | Trained with 50/25/25 policy / world model / value batches. At inference it generates its own 16-step action chunk plus the future state at t+16 | 224x224, third-person + wrist future images, plus 9-dim future proprio | The card lists a separate action-conditioned "Planning Model" only for ALOHA. Feeding arbitrary external raw actions on LIBERO is not documented in what I opened: UNVERIFIED. Predicts one future frame 16 steps ahead, not a dense rollout |
| Cosmos3 Edge and Nano policies | https://huggingface.co/lerobot/Cosmos3-Edge-Policy-LIBERO | openmdw1.1 | "predicts a chunk of 16 actions together with the future video of the scene" | 256x256, third person + wrist | Joint prediction, not conditioned on external actions per the card |

Searched and not found as LIBERO fine-tunes:

- Ctrl-World: the official checkpoint is DROID-trained (https://huggingface.co/yjguo/Ctrl-World, MIT, 9.3 GB, SVD-based). No LIBERO Ctrl-World checkpoint appeared in Hub search. The GitHub README at Robert-gyj/Ctrl-World returned 404 through the API: UNVERIFIED.
- Cosmos-Predict2.5 LIBERO: Hub search returned no results.
- UniVLA: only a policy checkpoint was listed (https://huggingface.co/qwbu/univla-7b-224-sft-libero). No LIBERO world model checkpoint found.
- StarVLA "WM4A" repos (for example https://huggingface.co/StarVLA/WM4A-CosmoPredict-GR00T-LIBERO-4in1) are policies that use a world model backbone for features, not action-conditioned simulators.
- `MangoGoes/libero4in1_wan2.2vae_latent_cosmos_style` is a latent cache dataset, not a model. https://huggingface.co/MangoGoes/libero4in1_wan2.2vae_latent_cosmos_style

---

## 6. Recommendation and blockers

Recommended primary setup: LIBERO, suite LIBERO-Goal, 10 tasks, 50 fixed init states per task, 256x256 agentview + wrist, 20 Hz OSC_POSE delta control. Log ground truth from `env.sim` each step (body poses, `sim.data.contact[:ncon]`, contact forces through `mj_contactForce`, wrist force/torque).

Blockers and risks, in order of likely impact:

1. MuJoCo version. Init states settle differently from MuJoCo 3.4.0 onward (issue #141), and published numbers were measured on older versions (2.3.7 for the Cosmos3 card, 3.2.3 in the openpi lock). Pin one version below 3.4 for every policy and record it. LeRobot's default lock installs 3.8.1 per the Cosmos3 card.
2. Replay. Open-loop replay of demo actions is not reproducible across machines (issue #16). Any analysis that needs ground truth for demonstrations should restore saved `states` instead of replaying actions. Same-machine determinism of closed-loop rollouts is untested here.
3. Success labels. The stock predicates ignore contact, orientation, and dwell (issue #157). A contact-focused study should compute its own success and contact labels from sim state.
4. Environment split. Original LIBERO, OpenVLA, and openpi's LIBERO client target Python 3.8. LeRobot requires Python 3.12 and uses the `hf-libero` package. Expect at least two environments, or a policy-server design (openpi and LeRobot both support serving the policy separately from the sim).
5. Quality spread. Released policies cluster at 93% to 100% on LIBERO-Goal. The documented weak or mid points are few (section 2.4). Intermediate checkpoints exist but are undocumented or deprecated.
6. Licenses. Cosmos Policy is noncommercial (NSCLv1). VLA-0 is CC BY-NC 4.0. pi0 family LeRobot ports are under the Gemma license. GR00T N1.7 LIBERO is under the NVIDIA Open Model License. LIBERO-plus, LIBERO-Pro2.0, RynnVLA-002, and the pmoller checkpoints show no license.
7. Storage. 7B-class checkpoints are 15 to 17 GB each. Twenty policies plus the pmoller series would be several hundred GB, which belongs on scratch.
8. Headless EGL on the cluster is untested, and open EGL issues exist upstream.
9. No "close" task in LIBERO-Goal. Closing a drawer or microwave needs LIBERO-10 or LIBERO-90, which fewer policies cover.
