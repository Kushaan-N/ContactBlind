"""Hand-built state sequences for each failure-label rule (spec Section 5.7)."""
import numpy as np

from src.envs import failure_labels as fl

T = 100
Q0 = np.tile([1.0, 0.0, 0.0, 0.0], (T, 1))


def base(**kw):
    d = dict(
        eef_pos=np.tile([0.0, 0.0, 0.30], (T, 1)),
        obj_pos=np.tile([0.0, 0.0, 0.02], (T, 1)),
        obj_quat=Q0.copy(),
        gripper_cmd=-np.ones(T),
        finger_contact=np.zeros(T, bool),
        any_robot_contact=np.zeros(T, bool),
        success=False,
        in_goal_final=False,
        goal_pos=np.array([0.3, 0.0, 0.02]),
    )
    d.update(kw)
    return fl.Trace(**d)


def reach(tr):
    tr.eef_pos[20:] = tr.obj_pos[20:] + [0, 0, 0.01]
    return tr


def test_success():
    assert fl.label(base(success=True, in_goal_final=True)) == fl.SUCCESS


def test_arm_failure_never_reaches():
    assert fl.label(base()) == fl.ARM_FAILURE


def test_miss_closes_on_nothing():
    tr = reach(base())
    tr.gripper_cmd[30:] = 1.0
    assert fl.label(tr) == fl.MISS


def test_slip_lifted_then_lost_while_closed():
    tr = reach(base())
    tr.gripper_cmd[30:] = 1.0
    tr.finger_contact[32:60] = True
    tr.obj_pos[40:60, 2] = 0.02 + np.linspace(0, 0.10, 20)
    tr.obj_pos[60:, 2] = 0.02  # dropped
    assert fl.label(tr) == fl.SLIP


def test_misplace_released_by_command_outside_goal():
    tr = reach(base())
    tr.gripper_cmd[30:70] = 1.0
    tr.finger_contact[32:70] = True
    tr.obj_pos[40:70, 2] = 0.12
    tr.obj_pos[70:, 2] = 0.02
    tr.obj_pos[40:, 0] = 0.15  # halfway to the goal
    assert fl.label(tr) == fl.MISPLACE
    tr.in_goal_final = True
    tr.success = True
    assert fl.label(tr) == fl.SUCCESS


def test_weak_push():
    tr = reach(base())
    tr.any_robot_contact[30:50] = True
    tr.obj_pos[30:, 0] = 0.05  # moved 5 cm toward a goal 30 cm away
    assert fl.label(tr) == fl.WEAK_PUSH


def test_knock_over_by_tilt_and_by_wrong_direction():
    tr = reach(base())
    tr.any_robot_contact[30:40] = True
    tr.obj_quat[40:] = [np.cos(np.pi / 4), np.sin(np.pi / 4), 0.0, 0.0]  # 90 degrees about x
    assert fl.label(tr) == fl.KNOCK_OVER
    tr = reach(base())
    tr.any_robot_contact[30:40] = True
    tr.obj_pos[40:, 0] = -0.06  # pushed away from the goal
    assert fl.label(tr) == fl.KNOCK_OVER


def test_other_reached_but_did_nothing():
    assert fl.label(reach(base())) == fl.OTHER


def test_tilt_identity_is_zero():
    assert np.allclose(fl.tilt_deg(Q0[0], Q0), 0.0)
