#!/bin/bash
# run_session.sh: start a ValMap lab session (2026-11-02, after the RepChanges run_EXP.sh).
# Usage, from anywhere:   bash run_session.sh mri     or     bash run_session.sh meg
# Opens the start dialog (start_session.py) through the CBS PsychoPy wrapper; one part per start.
# At the end it prints the performance bonus of that session so far (bonus.py --last).
# Outside the CBS (no PSYCHOPY command), set PY to PsychoPy's python, e.g.
#   PY=/Applications/PsychoPy.app/Contents/MacOS/python bash run_session.sh mri
# On a Linux PC without the wrapper: bash setup_env_linux.sh once, then this script uses it: the
# environment in ../valmap_env next to the repo (since 2026-11-11), else the one in .valmap_python.

PSYCHOPY_VERSION=2026.2.4   # since 2026-11-09 (2023.2.3 before)

echo '~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~'
echo '~~~~~~~~~~~~~~~~~~~~      ValMap      ~~~~~~~~~~~~~~~~~~~'
echo '~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~'

cd "$(dirname "$0")" || exit 1

# the environment made by setup_env_linux.sh, next to the repo (2026-11-11), if this PC has one
if [ -z "$PY" ] && [ -x ../valmap_env/env/bin/python ]; then
  PY="$(cd ../valmap_env/env/bin && pwd)/python"
fi
# else the one named in .valmap_python (setup_env_conda.sh, or an older setup_env_linux.sh)
if [ -z "$PY" ] && [ -f .valmap_python ]; then
  PY="$(cat .valmap_python)"
  [ -x "$PY" ] || { echo "The environment in .valmap_python is gone: rerun bash setup_env_linux.sh"; exit 1; }
fi

# run a Python script with the session's Python (PY, else the CBS wrapper)
run_py() {
  if [ -n "$PY" ]; then
    "$PY" "$@"
  else
    PSYCHOPY --version "$PSYCHOPY_VERSION" python3 "$@"
  fi
}
if [ -z "$PY" ] && ! command -v PSYCHOPY >/dev/null 2>&1; then
  echo "No PSYCHOPY command here: run bash setup_env_linux.sh once, or set PY (see the top)."
  exit 1
fi

started_at=$(date +%Y-%m-%dT%H:%M:%S)
run_py start_session.py "$@"
status=$?

# last step (2026-11-17): the bonus of the part just run, from this computer's data. Only reads
# files, after the part has ended; --since keeps it to the subject started by THIS run (nothing
# is shown when the dialog was cancelled). The session's exit status stays the part's own.
run_py bonus.py --last --since "$started_at" || true

echo ''
echo 'Thanks for running this session.'
echo 'Copy the data folders off this computer: data/, main_task/src/psychopy/data/,'
echo 'Localizer_MRI/data/, Localizer_MEG/data/.'
echo '~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~'
exit $status
