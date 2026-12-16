# Failure-label rules (Section 5.7)

Written on 2026-12-16, before any episode was labeled. Code: `src/envs/failure_labels.py`.
Unit tests on hand-built state sequences: `tests/test_failure_labels.py`.

Status: **draft thresholds.** The numbers are starting values chosen from the controller
scale (one action unit is 5 cm per step) and object sizes. They are reviewed against
simulator traces in Phase 1 and frozen in prereg_v0. Articulated tasks (drawer) and the
knob task need their own "object" definition (the handle body) and are not covered until
the oracles exist.

## Inputs (per step, from simulator state)

End-effector position, target object position and orientation, gripper command, whether any
gripper finger geom is in contact with the target object, whether any robot geom is in
contact with it, the task's goal position if it has one, and at the end of the episode this
project's own success predicate and whether the object is inside the goal region.

## Derived quantities

| Quantity | Definition |
|---|---|
| min reach distance | minimum over time of the distance between end effector and object center |
| lifted | object height above its initial height exceeds 3 cm |
| close event | a step where the gripper command switches from open to close |
| closed on nothing | some close event with no finger contact in the following 15 steps (0.75 s) |
| lost while closed | after the first lifted step, finger contact ends at a step where the command is still close |
| released by command | after the first lifted step, finger contact ends at a step where the command is open |
| tilt | angle between the object's initial up axis and its current up axis |
| wrong-way displacement | largest planar displacement against the direction from start to goal |

## Rules, in order (first match wins)

| Order | Label | Predicate |
|---|---|---|
| 0 | success | own success predicate holds |
| 1 | arm failure | min reach distance above 5 cm and the robot never touches the object |
| 2 | slip | lifted, lost while closed, object not in goal at the end |
| 3 | misplace | lifted, released by command, object not in goal at the end |
| 4 | knock over or collision | tilt above 45 degrees, or wrong-way displacement above 3 cm |
| 5 | miss | closed on nothing, never lifted |
| 6 | weak push | robot touched the object, never lifted, final planar displacement at least 0.5 cm |
| 7 | other | none of the above |

Contact-type labels: miss, slip, weak push, knock over, misplace. Arm failure is the only arm-type label.

Notes on the order:
- Slip comes before misplace, so an object that slips and is later also released counts as a slip.
- Knock over comes before miss, so a missed grasp that topples the object counts as knock over.
- An episode where the arm reaches the object but the gripper never closes and nothing moves is "other". Its frequency is reported. If "other" exceeds 10%, the rules are revised before the pilot.
