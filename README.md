# ValMap lab sessions (MEG, MRI)

Private. Built by `make_lab_repo.py` in the main task project; do not edit here, rebuild there.
Content as of 2026-11-17: main task commit 9a54504. Runs with PsychoPy 2026.2.4 (since 2026-11-09; tested before with 2023.2.3).

## Before every session
    git pull

## PsychoPy's python (written PY below)
- macOS: `/Applications/PsychoPy.app/Contents/MacOS/python` (if it complains about its libraries,
  prefix `PYTHONHOME=/Applications/PsychoPy.app/Contents/Resources`)
- Windows: `"C:\Program Files\PsychoPy\python.exe"`

## Starting a part (the usual way)
    bash run_session.sh mri        (or: bash run_session.sh meg)
The dialog asks for the session, the part (localizer or main task), the participant code, the
subject number N, age, gender, handedness, the starting block and notes (MEG: only N, the starting
block and notes; no code, age, gender or handedness), then runs that part with
the command below. One part per start: run it again for the main task after the localizer. Every
start adds a row to `data/participant_details/n-NN_sub-CODE_details.tsv` (MEG: `n-NN_details.tsv` with N, block, notes and the command only). It uses the CBS wrapper
`PSYCHOPY --version 2026.2.4`; elsewhere set PY first (`PY=... bash run_session.sh mri`).
On a Linux PC where that wrapper is missing (or lacks pyserial and pyparallel for the MEG):
`bash setup_env_linux.sh` once builds an environment in `../valmap_env`, next to this repo folder
(outside git; no root needed) and checks the
MEG ports; run_session.sh then uses it by itself. `bash setup_env_linux.sh --check` repeats the checks.
With Anaconda or Miniconda on the PC: `bash setup_env_conda.sh` instead (environment `valmap`, same
checks; `conda activate valmap` to use it by hand). The packages are listed in `requirements.txt`
(`pip install -r requirements.txt` into any Python 3.10 to 3.12) and `environment.yml`.
A check without a participant: `bash run_session.sh --no-dialog --session MRI --part localizer
--code TEST --n 1 --age 30 --gender f --dry-run`.

## The bonus (printed at the end of every start)
When a part ends, run_session.sh prints the performance bonus of that session so far
(`bonus.py --last`, from this computer's data of that subject and day). Localizer: correct of 60
questions; main task: correct of 72; an unanswered question counts as wrong in both. The session
percent is the mean of the two, and the bonus is that percent x 10 EUR, rounded up to a full euro
(at most 10 EUR per session, so 20 EUR for MRI and MEG together). It appears once both parts are
done; after the localizer alone it shows the localizer score. Restarts are combined (the latest
file per block). Write the euro amount in the subject sheet. By hand:
`PY bonus.py --session mri --n 1 --code 27985.cb` (MEG: `--session meg --n 1`, no code; add
`--date 20261111` for another day).

The commands it runs, to type by hand if needed (each from inside the folder named before it):

## Numbers
Subject N uses schedule N in the main task (1 to 100; sub-N is the same person in the online, MEG
and MRI designs) and design N in the localizers (1 to 60). CODE is the participant database code,
e.g. 27985.cb (letters, digits, dots), the same code as in their online link, so the online, MEG
and MRI files match. N and the code are in the lab's subject sheet.

## Planned durations (upper bounds, from `--plan-only`)
MRI: localizer about 54 min, main task about 71 min (6 runs of about 9.5 to 13.5 min, 20 s rests, 7 s lead-out).
MEG: localizer about 43 min, main task about 44 min (6 blocks of about 6.5 to 8 min, 5 s rests; the MRI's intervals).
All fixations (ITIs) are precomputed in the designs; nothing is drawn during a session. In the MRI the
trial after a question opens on a fixation 7 s longer (a pause after each answer). Every block
ends on a 7 s fixation (lead-out) before the break screen.
Add instructions, breaks between blocks and set-up.

## MRI session (localizer first, then the main task)
1. `Localizer_MRI`: `PY run_localizer.py --design N --participant CODE`
   (after a crash: add `--start-block B`)
2. `main_task`: `PY src/psychopy/run_task.py --steps 3 --session mri --schedule N --participant CODE --modality fmri`
   Opens with a short refresher, the button check and the starting overview, then 6 blocks,
   each started by the scanner's trigger "t". Buttons as RepChanges' localizer (2026-11-05):
   left answer b (blue, right index), right answer z (yellow, right middle; y also accepted),
   middle answer r (left index); the localizer uses the same three for left picture, right
   picture, neither. The box must send letters and "t" (check before the session).
   (after a crash: add `--start-run R`; a check without a window: add `--plan-only`)

## MEG session (the lab hardware is set in `meg_lab/settings.py`; first `PY test_meg_io.py` in `Localizer_MEG`)
1. `Localizer_MEG`: `PY run_localizer.py --design N --marker-backend parallel --button-box` (the MEG keeps no participant code: files and names carry only `n-NN`)
2. `main_task`: `PY src/psychopy/run_task.py --steps 3 --session meg --schedule N --no-dialog --modality meg --marker-backend parallel --button-box`
Trigger codes of both MEG tasks: `meg_lab/MEG_TRIGGER_CODES.txt`.

## Data
Written to `main_task/src/psychopy/data/`, `Localizer_MRI/data/`, `Localizer_MEG/data/`, and the
participant details (age, gender, handedness, notes) to `data/participant_details/`. These
folders are ignored by git: copy them off the computer after every session.

## Quick check after cloning (fast-forward, no participant, a few minutes)
- `main_task`: `PY src/psychopy/run_task.py --steps 3 --session mri --schedule 1 --participant TEST --modality fmri --dry-run --keyboard-backend event`
- `Localizer_MRI`: `PY run_localizer.py --design 1 --participant TEST --dry-run --keyboard-backend event`
