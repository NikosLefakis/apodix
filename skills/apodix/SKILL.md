---
name: apodix
description: Prove that a Python task is really done before telling the user it is. Use when you finish implementing something in a Python project that uses pytest and the user gave acceptance criteria (or asked "is it done?", "are the tests enough?"). It mutation-tests the tests linked to each criterion and answers proven, unproven or missing. Needs the apodix MCP server or the apodix command.
---

# Apodix: check "done" before you say it

Apodix breaks the code on purpose and reruns the tests that are linked to each acceptance criterion. A criterion is
**proven** only if those tests fail when the matching code is wrong. The verdict comes from running code, not from
anyone's opinion, including yours.

## Setup (once per project)

- The `apodix` MCP server must be connected (`claude mcp add apodix -- apodix mcp`), or `apodix` must be on the path.
- The project needs `criteria.md` with one requirement per line: `- R1: what must be true`. Run `apodix init` to create
  a starter file. If the user gave requirements in chat, write them there **as the user worded them**.
- Link tests to criteria with `@pytest.mark.covers("R1")` above the test. `suggest_tests` (or `apodix suggest .`) lists
  likely tests by word matching. It is a guess: read the tests before you mark them.

## The loop

1. Finish the implementation and make the tests pass.
2. Call `verify_done` (or `apodix verify .`). It can take from seconds to minutes; lower `max_mutants` if it times out.
3. Read the answer:
   - **DONE**: you may say the task is finished.
   - **DONE, WITH WEAK SPOTS**: every criterion cleared the bar, but the report lists changes no test noticed. Add tests
     for them, then call again before you finish.
   - **NOT DONE YET**: fix what it lists (below), then call again. Do not report success while this is the answer.
4. When you report to the user, say the verdict as it is, with the number of proven criteria.

## Fixing each verdict

- **Missing** (no test linked): write a test that would fail if the requirement were broken, mark it with
  `@pytest.mark.covers("R#")`. Do not mark an unrelated test just to link something.
- **Unproven** (tests pass on broken code): the report names code that survived. Add an assertion on the behavior the
  criterion describes, not on how the code is written. A test that only runs the code and checks nothing is not enough:
  Apodix counts changes that merely crash the code separately, and a criterion needs failed assertions as well.
- **A hint names a function**: check that it really is what the criterion is about, then add `[in: that_function]` at the
  end of the criterion. Do this when a test exercises a lot of unrelated code and the score is diluted. If you are
  not sure, ask the user.

## Rules you must not bend

- **Never reword, drop, add or narrow a criterion to get a better verdict.** Changing `[in: ...]` counts as narrowing when
  it removes code that mattered. If the project has `criteria.lock`, `verify` says "Not done yet" and names the change.
  If the criteria are wrong, tell the user and let them change them, then they run `apodix lock`.
- **Never run `apodix lock` yourself** to silence that message, and never edit `criteria.lock`.
- **Never lower `min_score`, `max_mutants` or skip tests** to turn a failing verdict into a passing one. Raising
  `min_score` (for example 0.8) is fine when the user wants a stricter check.
- **Do not weaken or delete a test** because Apodix found it useless. Make it assert something.
- A change reported as "not tested" (timed out, never imported, could not start) is not a pass. Say so, and rerun or
  investigate; do not treat it as caught.
- Apodix runs the project's code (pytest imports `conftest.py`). Run it only on projects the user trusts, and only on
  the folder you were asked to work on.

## Limits to tell the user about

Python and pytest only. A surviving change is not always a bug: some changes cannot alter behavior, so "unproven"
means "nothing would notice", not "wrong". `suggest_tests` often puts the right test second to fifth, not first.
The 60% bar is a starting point, calibrated on a small sample (see `docs/RESEARCH.md`).
