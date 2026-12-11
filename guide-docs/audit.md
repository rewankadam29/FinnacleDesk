# Module 5: Audit Trail

## Start, 2026-12-11T05:12:48Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the G.U.I.D.E. workflow, examined the given files (`links.py`, `approvals.py`, `tests/test_module5.py`), and the module checklist. Created the guide-docs directory structure and started the audit trail.

**Decision:** Proceeding to Requirements stage to write verification questions.


## Requirements (Discover) - Questions answered, 2026-12-11T05:18:05Z
**Student said:** "i have answered all the questions, proceed"
**Done:** Read the student's answers to all five verification questions.
**Decision:** Proceeding to write the requirements document with the chosen design: check signature before structure (prioritize security), accept any non-empty claim ID (flexible validation), expire at exact timestamp (>= check), handle empty tokens immediately, and no transaction management in record_decision().


## Requirements (Discover) - Approved, 2026-12-11T05:30:43Z
**Student said:** "approved next"
**Done:** Requirements document written and checked against the module checklist. All three requirements items pass.
**Decision:** Requirements approved. Proceeding to execution plan.


## Execution plan (Discover) - Approved, 2026-12-11T05:39:43Z
**Student said:** "approved next"
**Done:** Execution plan written and checked against the module checklist. Both execution plan items pass.
**Decision:** Execution plan approved. Proceeding to code generation plan.


## Code generation plan (Build) - Approved, 2026-12-11T05:46:57Z
**Student said:** "approved next"
**Done:** Code generation plan written with 9 steps and checked against the module checklist. All three code generation plan items pass.
**Decision:** Code generation plan approved. Proceeding to implement the four functions in links.py.


## Code and test run (Build) - Complete, 2026-12-11T06:01:30Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."
**Done:** Implemented all four functions in links.py: sign() (1 line), make_token() (3 lines), check_token() (50 lines), and record_decision() (3 lines). All tests pass: Module 5 tests (9 passed), all tests (59 passed), check.py (9/9 checks passed). Integration test successful: filed claim EXP-0036, listed approval links, recorded decision "approved", second click showed "already recorded".
**Decision:** Code implementation complete and verified. Proceeding to Finish stage: updating audit and guide-state, then staging files and checking for keys.


## Finish (Deploy) - Complete, 2026-12-11T06:02:10Z
**Student said:** (commit request fulfilled)
**Done:** Updated guide-state.md and audit.md. Staged all files with `git add -A`. Key check on staged files (`git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) found no keys (exit code 1, no matches). Staged files: links.py and 6 guide-docs files. Committed with message "Module 5: the manager decides" (commit e530de6, 7 files changed, 485 insertions). Working tree clean.
**Decision:** Module 5 complete. The four functions in links.py are implemented and tested. Manager approval links are signed with HMAC-SHA256, preventing forgery. First-click-wins is enforced by a guarded UPDATE with no race conditions.
