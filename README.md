# ContactBlind

Contact-Blind Evaluation: when world models rank robot policies wrong.

Layout follows Spec v2, Section 13. Start with `notes/decisions.md` (rulings on open
points), `notes/novelty.md` and `notes/availability.md` (Phase 0), and `results/LOG.md`.

## Environments

Large artifacts live in a Unity scratch workspace, not in this repo:

    export CB_SCRATCH=/scratch4/workspace/knaskar_umass_edu-contactblind
    source $CB_SCRATCH/venvs/analysis/bin/activate   # built from envs/analysis/requirements.lock
    pytest -q

`results/rollouts` is a symlink into `$CB_SCRATCH`. Everything else under `results/` is on durable storage.
