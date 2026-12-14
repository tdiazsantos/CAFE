@~/.claude/CLAUDE.md
# CLAUDE.md — CAFE project rules

## 0. My personal rules come first
- My personal rules in `~/.claude/CLAUDE.md` apply here **in full**. Claude Code loads them automatically. At the start of every session, check that they are in your context. If they are not, stop and tell me.
- The rules below add project specifics. They may only make the personal rules stricter. If a project rule ever seems to relax a personal rule, the personal rule wins and you ask me.

## 1. Start of every session
- Read `PROJECT_BRIEF.md` (goal, milestones, current state, decisions & biases) and `DESIGN.md` (how the code works).
- Read `HISTORY.md` (milestones, bugs, test records) when needed, not at every session start.
- Work only on the current milestone, in order. M0 is the starting point and needs no approval. **Start every later milestone only after I explicitly approve it.** Finish and test each milestone, then stop and wait.

## 2. Git and GitHub
- Remotes: `origin` = my fork `tdiazsantos/CAFE`; `upstream` = `GOALS-survey/CAFE`.
- Ask before every `git push`, to any remote. Also ask before creating or pushing tags, deleting branches, `rebase`/`reset` of anything already pushed, any `--force`, and renaming, moving or deleting files or folders.
- **Review of every change** (decided 2026-11-14, 2026-12-04 and 2026-12-05). For every change, on any branch:
  - files in `CAFE/` and `CRETA/` (code, shipped inpars files, line and opacity tables, parameter files): show me the full diff, hunk by hunk, with a short reason for each change;
  - every other file (`PROJECT_BRIEF.md`, `HISTORY.md`, `DESIGN.md`, `CLAUDE.md` and the documentation): give one line per file saying what changed, and show the diff only when I ask.

  Show each hunk in a ```diff code block, so that removed and added lines are coloured. Nothing is pushed and no next group starts until I approve it. For anything going to GOALS, the stricter rule below also applies.
- **GOALS (`upstream`) is strictly protected.** I have push rights there, but:
  - Never push to `upstream`. Never merge, close or approve anything on GOALS (`gh pr merge` is forbidden).
  - Nothing you wrote, ported, edited or reformatted reaches GOALS until I have reviewed and approved it **line by line**. Before any PR to GOALS, show me the full diff against `upstream/master`, hunk by hunk, and wait for my approval of each hunk. If anything changes after my approval, show me the changed lines again.
  - Only after that, ask explicitly: "Open PR <branch> → GOALS-survey/CAFE?" and wait for a clear yes.
  - Branches meant for GOALS start from `upstream/master` and never contain the project files (`CLAUDE.md`, `PROJECT_BRIEF.md`, `DESIGN.md`, `HISTORY.md`, environment files).
- **No more pushes or PRs to GOALS** (decided 2026-11-14).
  - Fixes to GOALS bugs go only into `dev` on my fork.
  - My fork's `master` stays equal to GOALS `master`.
  - The protections above stay in force.
- **Authorship until M1 is complete.** Every commit, tag, branch and PR text, up to and including the M1 freeze, is mine alone. That means:
  - my git identity;
  - no `Co-Authored-By` trailer, no "Generated with Claude Code" line, no session links.

  `.claude/settings.local.json` (local, not tracked) sets the attribution for this folder. Since I approved M3 (2026-11-14), commit attribution is on and PR attribution is off: `{"attribution": {"pr": ""}}`. Never change my git config (`user.name`, `user.email`). Before every push, check that I am the author and committer of every commit in the range, and that only commits the next rule allows carry a Claude trailer.
- **Claude co-authorship after M1** (decided 2026-11-06):
  - Nothing that goes to GOALS ever shows Claude as co-author: no Claude trailer in commits, and no Claude attribution in PR titles or PR descriptions. This includes M2.
  - Co-authorship applies since M3, and only to commits that stay on my fork.
  - If a change made with co-authorship later goes to GOALS, make the commits for the GOALS PR fresh from `upstream/master`, without any Claude trailer, and check every commit for Claude trailers before pushing.
- Stage files by explicit path only. **Never** use `git add -A`, `git add .` or `git commit -a`. The pre-sync folder holds many untracked personal and data files.
- Commit in small steps, one logical change per commit, with plain messages that say what changed and why.
- `HISTORY.md` is a project file and never goes to GOALS. Update it in the same group of commits when a change fixes a bug (its entry in Bugs), completes a test (its test record) or closes a milestone (its summary). git's log is the per-commit change log.

## 3. Minimal changes in M1
- In M1 you may change code for exactly two reasons:
  (a) porting my own uncommitted local edits;
  (b) fixing a confirmed bug that breaks the normal workflow.
  Each change must be the smallest diff that does the job.
- Not allowed in M1: reformatting, refactoring, renaming, style or comment clean-up, removing old commented-out code, dependency changes, new features, or any "while I'm here" improvement. List these as findings for later milestones instead.
- Old commented-out or debug code in the existing files is not yours to clean in M1. Nothing you add may be commented-out or debug code, though (personal rule). When porting my local edits, leave out debugging leftovers (e.g. `import ipdb`) and point out every omission to me.
- Ported lines follow the style of the file they land in (GOALS reformatted several files). Touch no other lines.
- Every bug fix: first show the failing case, then the fix, then the test. Use synthetic data with known truth when the bug is in the physics or the numerics (personal rule).

## 4. Physics and numbers
- Personal rules: ask before any physics choice; physics decides, cost never does.
- In this project that means: never change fit settings (`FTOL`, `MAX_LOOPS`, `FIT_CHK`, `max_nfev`, fit method), parameter defaults, bounds or expressions, tables, wavelength or temperature grids, or model components to make something faster, simpler or more convenient. Report costs as information only.
- Comparison tolerances for regression tests are my decision. Propose them, with reasons, and wait for my OK.
- Respect the units and conventions in `DESIGN.md`. If you find the docs or the code inconsistent, flag it.
- **CAFE's units are fixed** (decided 2026-11-15): fluxes in Jy, wavelengths in µm. Never describe anything as depending on "flux units". When a result changes with the flux scale, describe it as depending on the source's flux level (brightness).
- Precision is set by what matters physically (decided 2026-11-26). Flux comparisons use 0.1% (a tenth of the spectral error floor, so several such errors together stay below it); positions use 0.01″. Tolerances, thresholds and convergence criteria are no finer than that; don't write code or tests that ensure more precision than that.
- Changes that can't alter results (the wording of messages and comments, names) need no test.

## 5. Folders
- **Project folder:** the repo. Until the end of M1 that is `/Users/tanio/Sync/pywork/CAFE` (my pre-sync folder). After the freeze it is the fresh clone at the same path. It holds code and project files only.
- **Work folder:** `/Users/tanio/pywork/cafe_work` holds comparison clones and worktrees, downloaded data, regression and profiling runs, and scratch scripts. Large generated data goes here, never into the repo. Its test log, `tests/TEST_LOG.md`, holds the steps taken only to make the tests possible: data downloads, test regions and their setup, extractions, checks of the data.
- **Conda envs:** `~/miniforge3/envs` (`cafe-dev`, `cafe-legacy`).
- **Data folders (read only):** `/Volumes/Gluon/lowz/goals/jwst/miri/mrs/data` and `/Volumes/Gluon/lowz/goals/jwst/nirspec/ifu/data`; for W2246, `/Volumes/Photon/highz/hotdogs/jwst/w2246/miri/mrs/stage3`, `/Volumes/Photon/highz/hotdogs/jwst/w2246/miri/mrs/mast/202611` and `/Volumes/Photon/highz/hotdogs/jwst/w2246/nirspec/ifu/processed`. Anything derived from them, such as CRETA extractions and fit outputs, goes to the work folder.
- **Pre-sync folder** (my old working copy; after the freeze: `/Users/tanio/Sync/pywork/CAFE_presync_2026-11`): read only.
- Never write into data folders inside the repo (`CAFE/input`, `CAFE/output`, `CRETA/data`, `CRETA/extractions`, notebooks folders) unless I name an output folder there. Run code with the work folder as the current directory, because some CAFE functions write files into the current directory (e.g. `read_spec` writes `./dummy.fits`).
- **Tool temp and caches:** pip, conda/mamba, git and Python may write to the system temp folder and to their own caches (e.g. `~/Library/Caches`, `~/miniforge3/pkgs`). That's allowed. Your own scratch files still go only to the work folder.
- Write nowhere else without asking.
- `/Users/tanio/Sync` is synced by Syncthing. Keep churn inside the repo low: no envs, no scratch files, no large outputs there.

## 6. Environments and running code
- `cafe-dev`: Python 3.12 with the current conda-forge stack (numpy, scipy, astropy, specutils, lmfit, photutils, matplotlib, pandas, asdf). This is for GOALS master and all new work.
- `cafe-legacy`: numpy<2 and scipy<1.14 with matching versions. It runs the fork and local versions unchanged, because they call `scipy.integrate.simps` and `np.trapz`.
- Environment files: `environment-dev.yml` and `environment-legacy.yml` in the project folder. They are project files and never go to GOALS.
- To run a specific version, use `PYTHONPATH=<checkout>` with the matching env, and pass `cafe_dir=<checkout>/CAFE/` to `specmod`/`cubemod`. Don't reinstall packages to switch versions.
- Record the exact commands you use (env creation, test runs, regression runs) in `PROJECT_BRIEF.md` → "Commands" once they work. Commands holds the commands in use; a finished test's commands move with its record to `HISTORY.md`.

## 7. Decisions and biases
- Biases, decisions and defaults awaiting my OK go into `PROJECT_BRIEF.md` → "Decisions & biases", dated (personal rule). Record a decision there only after I have approved it.
- The brief records decisions and findings about CAFE and CRETA. Particularities of the test data are not recorded: the tests evaluate the code, not the data.
- History, bugs and test records belong in `HISTORY.md`.
- DESIGN.md states the code's known limitations and open bugs; only its history goes to HISTORY.md.
- Records hold only what matters: decisions with their reason and what they apply to, open questions, planned work, bugs and test results. No entries for approvals, no notes on outdated entries (replace them instead), and no detail below what matters (§4).
- If something is unclear or ambiguous, ask before acting (personal rule).

## 8. Bringing in my local changes (decided 2026-11-14)
- Faithfulness to my old code is not a goal. Write each change in the simplest form that gives the same result (personal rule on simplicity).
- If my old code can be replaced by something shorter, or by an existing NumPy, astropy or lmfit function, do that, and say so in the change's reason (review rule, §2).

## 9. Naming (decided 2026-11-15)
- Variable names must identify what they hold. No generic names such as `r_in`, `width`, `s`, `dl`, `norm` or `factor`.
- This applies to all code written or changed from now on, and to the code added in M3.
- Generic names elsewhere in CAFE and CRETA go on the clean-up list. Don't change them in passing.
- The more fundamental a variable is, the less explicit its name needs to be (added 2026-11-15).
  - Core names such as `wave`, `flux`, `z` or `params` stay as they are. Natural derived names stay too, e.g. `par` for one item of `params`.
  - Explicit names are for secondary variables: helpers, indices and intermediate results.
  - The same quantity keeps the same name across functions.
  - Don't propose renaming core or natural names.

## 10. Test reports (decided 2026-11-15; dust order among the components with flux, 2026-12-14)
- Every test report starts with its setup: the spectrum file and z, the inpars and opt files, the photometry with its values and origin, and the number of free parameters.
- The fake-photometry setup is only for functional checks that compare code versions on identical input. Never use it to judge parameter values or fit stability.
- Each spectrum is fitted once. The repeated-fit stability check (flux × (1 + j × 10⁻⁷)) runs only when I ask for it.
- Every fit report names each fit whose final dust temperatures do not satisfy COO_TMP < WRM_TMP < HOT_TMP among the components with flux (`_FLX` > 0), as `check_dust_order` compares them, with its region, its fit and those temperatures.

## 11. Code comments (decided 2026-11-25)
- Code comments describe the code's intent, briefly.
- A comment on a variable's definition may say what it holds and its units.
- Comments never record a particular choice or decision made now (e.g. "for now", "only HST and ALMA", "as decided", "monochromatic only until…"), since those can be broadened later. Decisions and their reasons belong in `PROJECT_BRIEF.md`.
- Comments never refer to milestones or other stages of development; that history, like bugs and test records, belongs in `HISTORY.md`.
- Printed messages follow the same rule.
- The rule applies retroactively, to every comment added or changed on `dev` since `legacy-2026-11`.

## 12. starlight and quasar (starlight decided 2026-12-01; quasar for large grids, 2026-12-11; stopping processes, and every fit on starlight, 2026-12-14)
- **What runs where:**
  - Every CAFE fit runs on starlight, whatever the grid's size, including the short fits in synthetic tests.
  - A grid of more than 100 spaxels is extracted on quasar; every other CRETA extraction runs on the Mac (starburst).
  - The Mac also runs the tests that do not fit: unit tests on synthetic data, checks that files load, and plots of starting models.
  - Fits meant to be compared with each other run on the same machine: a reference fit is rerun on the machine of the fit it is compared with.
  - No code changes are made on starlight or quasar.
- **starlight:** `starlight.physics.uoc.gr`, reached from the Mac by ssh with a key. At most 8 fits run at a time on it. Its environment is `cafe-dev`, made from the repository's `environment-dev.yml` with starlight's conda (`~/miniconda3/envs/cafe-dev`).
- **quasar:** `quasar.physics.uoc.gr`, reached from the Mac by ssh with a key. It has 64 cores and 128 GB of RAM, and it is shared with my jobs from other projects: never touch those jobs or anything of theirs (their files, folders and conda environments).
  - Everything of ours that runs on quasar at the same time uses at most 32 cores in total. RAM is used as needed.
  - Its environment is `cafe-dev`, made from the repository's `environment-dev.yml` with quasar's conda (`/opt/anaconda3/bin/conda`; the environment is `~/.conda/envs/cafe-dev`).
  - Every run sets `PYTHONNOUSERSITE=1`, because the packages my other projects installed with pip in `~/.local` (e.g. lmfit 1.3.2) would otherwise be imported before cafe-dev's.
- **On both machines:**
  - **Repository copy:** `/home/tanio/Sync/pywork/CAFE`, a Syncthing copy of the Mac's repository (Receive Only on starlight).
    - Nothing is ever written into it from the remote machine: no code changes, no outputs, no Python cache files. Every run sets `PYTHONDONTWRITEBYTECODE=1` and uses the machine's work folder as its current directory.
    - No git command is run in it, not even a read-only one: git can write into `.git`, and the copy would then differ from the Mac's.
    - Before each run, the files in its `CAFE/` and `CRETA/` are checked against the Mac's by checksum, and the Mac's commit is recorded with the run.
  - **Work folder:** `/home/tanio/cafe_work` on starlight and `/data/tanio/cafe_work` on quasar, for runs, outputs and copied inputs. A run's inputs (cubes, spectra, inpars, opt and parameter files) are copied there from the Mac with rsync. When a run finishes, its outputs are copied with rsync to the Mac's work folder, `/Users/tanio/pywork/cafe_work`, under the same relative path. The copy on the remote machine is kept.
  - **Runs:** long runs are started so that they keep going if the ssh connection drops (`nohup` with `setsid`), with unbuffered output (`PYTHONUNBUFFERED=1`), so that their logs show their progress. Every run limits BLAS to one thread per process (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` set to 1), so that its cores are the processes it starts.
  - **Stopping processes:** our processes are stopped only by their process IDs, never by a name pattern (`pkill`, `killall`, `pgrep` with `kill`). On quasar a pattern could match my other projects' jobs.
  - Run code with `PYTHONPATH=/home/tanio/Sync/pywork/CAFE` and pass `cafe_dir=/home/tanio/Sync/pywork/CAFE/CAFE/`.
  - Each machine has only cafe-dev of our environments. If a fit needs cafe-legacy, that environment is first built on its machine from the repository's `environment-legacy.yml`.

## 13. Function arguments (decided 2026-12-08)
- Function arguments are the values the function uses, named for what they are. Never pass text composed to describe a value in place of the value; a function that needs such text composes it from the values it receives. When a value passed to a function is built from the result of another function computing something from variables, compute it in a named variable first; converting a variable to text does not count. Text that is only printed, raised or shown as a message may be composed freely.
