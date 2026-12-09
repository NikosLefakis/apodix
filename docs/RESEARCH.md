# Research notes (2026-10-23)

Sources are READMEs and blog posts. Maintenance and quality of the repos were not checked.

## Ideas ruled out (already crowded)

| Idea | Existing tools |
|---|---|
| Code provenance / "why" memory | Git AI, gitwhy, commitlore, Mantra |
| Cost / runaway-loop guard | claude-cost-guard, LoopGuard, claude-budget-guard |
| Multi-agent dashboard | Agent Orchestrator, Claude Squad, Superset, Emdash |
| Skill / MCP security scanner | Snyk agent-scan, NVIDIA SkillSpector, SkillScan |
| Hallucinated package guard | pkgtruth, pkg-guard, pkgguard, ExactGround |

Hallucinated API calls (methods, kwargs, removed functions in the installed version)
are less covered, but TypeScript compilers and pyright already catch much of it.

## The gap Apodix targets

Acceptance-criteria verification for AI agents exists only as:

- protocols (proof-loop), proposals (agent-tack #56), spec tooling that checks specs not code (Spec Kit, OpenSpec),
- MCP linkers (mk-spec-master) and a commercial product (Levr),
- LLM reviewers that read the diff and rule Met / Not met per criterion.

None found that requires **executable evidence** per criterion: a passing test that
also fails when the matching code is mutated. That is Apodix's differentiator.

## Risks

- Mutation checks are hard to do reliably for non-unit-testable criteria (UI, async, external APIs).
- Scope creep: keep v0 to Python + pytest and say what is out of scope.
- Re-check the landscape before launch; this space moves fast.

## Next steps

Done (prototype): cart-discount demo where the agent claims 3/3 and Apodix reports 1/3, criteria from
markdown, mutation with a small operator set, CLI with text, Markdown and JSON output.

Next:
1. Infer links between tests and criteria instead of requiring the `covers` marker.
2. Read criteria from GitHub issues.
3. MCP tool `verify_done` so the agent runs it before saying it is finished.
4. GitHub Action that posts the Markdown report on a pull request.
5. Calibrate the 60% threshold on real projects, and skip mutants that cannot change behavior.
6. TypeScript support.

## Trials on real projects (2026-10-24)

I wrote the criteria and marked the tests myself in scratch copies, so these results show how the tool behaves,
not how good those projects' tests are.

| Project | Criteria | Result | Run time |
|---|---|---|---|
| humanize (744 tests) | ordinal, intcomma, naturalsize | 3 of 3 proven (caught 21/31, 27/41, 29/35) | 80 s |
| python-semver (511 tests) | bump major, compare order, ignore build metadata | 1 of 3 proven (caught 18/45, 48/79, 28/73) | 136 s |

What the trials found:

1. **A real bug.** Both projects are installed in editable mode, so the tests imported the original code and not the
   changed copy: every change "survived" and everything came out unproven. The demo hid this because its code sits
   next to its tests. Fixed: the changed copy goes first on the import path, and a change the tests never imported is
   reported as "could not be tested" instead of "survived" (`tests/test_installed_copy.py`).
2. **Strict pytest settings** (`filterwarnings = error`, `--strict-markers`) broke on the unknown `covers` marker.
   Fixed: Apodix registers the marker through a pytest plugin installed with the package.
3. **Noise from code that is not the point of the criterion.** Lines run at import time and shared helpers
   (translation helpers in humanize, argument checks in semver) are mutated too and mostly survive. The semver
   "unproven" verdicts are partly this, partly genuinely narrow tests (one example per criterion). The 60% threshold
   is therefore not calibrated. Next step: trace only while the tests run (not at import), and weigh changes by
   how close they are to the code the criterion is about.
4. **Cost.** 107 and 197 changes took 80 and 136 seconds on Windows with 8 workers. Fine for a release check,
   slow for every commit.
5. On Windows, `git clone` turns symlinks into text files, which broke semver's own suite until I copied the targets.
   This is an environment issue, not an Apodix one.

### Second round: relevance (2026-10-24)

The first trials showed that code the test merely passes through (import-time setup, deprecation wrappers, a parser used
to build the input) was dragging scores down. Changes since:

- only the test call is traced, and every line gets a call depth;
- the score is weighted: 1/depth, and three times more inside a function whose name shares a word with the criterion;
- a criterion can name its functions with `[in: ...]`, and an unproven criterion gets a hint when the tests cover a
  function it names well;
- `apodix suggest` proposes which tests cover which criterion.

| Project | Criterion | Before (count only) | Now (weighted) | With `[in: ...]` |
|---|---|---|---|---|
| humanize | ordinal | proven 21/31 | proven 89% | not needed |
| humanize | intcomma | proven 27/41 | proven 82% | not needed |
| humanize | naturalsize | proven 29/35 | proven 96% | not needed |
| semver | bump major | unproven 18/45 | unproven 41%, hint names `bump_major` | **proven 100%** (4 of 4 changes) |
| semver | compare order | proven 48/79 | proven 65% | |
| semver | ignore build metadata | unproven 28/73 | unproven 48%, hint names `compare` (12 of 15) | |

Reading it honestly:

- The weights helped (semver bump went from 33% to 41%, compare from 51% to 65%) but did not turn a wide test into a
  proven one on their own. What did is naming the function: the same test that looked weak (41%) catches every change
  inside `bump_major`. So the earlier "unproven" was noise, not a weak test.
- The hint finds the function by name overlap. When the criterion's words do not appear in the function's name,
  there is no hint and the user has to name it.
- `apodix suggest` on unmarked clones put the right test first for humanize (ordinal, naturalsize) and listed the
  right candidates for intcomma. On semver the right test was not always first (bump, build metadata). It is a starting
  point to review, not an authority.
- Two projects, criteria and marks chosen by me: this is evidence the approach behaves, not a calibration.

### First run inside Claude Code Desktop (2026-10-24)

Run by the author, not by me: a session in a copy of the cart demo with the MCP server declared in `.mcp.json`. I checked
the result afterwards by running `apodix verify` on the same folder.

- The agent called `verify_done`, wrote the missing tests (two for R2, two for R3, one more for R1), and reached
  **3 of 3 proven with 16 tests**. The flow works with a real agent.
- It stopped as soon as the bar was met: R2 passed at **6 of 10, exactly 60%**, with the 100-euro boundary
  (`100 became 101`, `>` became `>=`) still unnoticed by its tests. A score that becomes the goal gets met and no more.
  The agent said so itself afterwards and listed the gaps, which is the behavior we want, but it should not take
  a follow-up question. Change: `verify_done` now answers `DONE, WITH WEAK SPOTS` when a criterion is proven by under
  80% of the weight and lists what went unnoticed; its description says "proven is a floor, not a goal".
- Later runs of `verify_done` inside the Desktop session reported "Ran 0 tests", then, after a clearer message was added,
  "pytest did not finish within 300 seconds". **Cause found and reproduced:** the pytest child process inherited the
  server's open stdin pipe while the server was blocked reading it, and on Windows the child hangs at startup. It never
  showed in my own probes because they closed stdin right after sending the request; a real client keeps it open.
  Fixed by starting pytest with `stdin=DEVNULL`. `test_a_check_finishes_while_the_clients_stdin_stays_open` keeps stdin open
  and fails (after a 90 second wait) without the fix. The agent's own guess ("python is the Microsoft Store stub") was wrong:
  the output showed the right interpreter, `.venv\Scripts\python.exe`.
- Also reported once: the server was "removed from the session configuration". The cause is
  unknown. One possibility I fixed: the server answered one request at a time, so during a check of tens of seconds it
  could not answer a `ping`, and a client may treat that as a dead server. Tool calls now run on worker threads and
  pings are answered at once (`test_a_ping_is_answered_while_a_long_check_is_still_running`). Whether that was the
  cause is not confirmed.
- The agent's shell had no `python` on PATH, so it could not run `pytest` directly. That is an environment detail, but it
  shows why the MCP tool matters: it runs with the interpreter Apodix was installed in.

## Calibrating the 60% bar (2026-12-09)

Question: does 60% separate tests that check behavior from tests that only run the code? Method: score each criterion
twice with `tools/calibrate.py`: with the project's real tests, and with the same tests after every `assert` is
replaced by a bare expression (the code still runs, nothing is checked). The second score is what crash-only
detection earns. A good bar sits between the two. `--min-score 0` was used so every score is visible.

I wrote the criteria and linked whole test files (or classes) to them, so these numbers say how the scoring
behaves, not how good the projects' tests are. At most 150 changes per criterion were tried.

| Project | Criterion (my wording) | Real tests | Without asserts |
|---|---|---|---|
| demo/cart_fixed | R1 discount over 100 | 91% | 0% |
| | R2 excluded items | 82% | 0% |
| | R3 empty promo code | 75% | 50% |
| humanize | naturalsize | 97% | 14% |
| | intcomma | 79% | 25% |
| | ordinal | 88% | 13% |
| | natural_list | 95% | 25% |
| | apnumber | 93% | 36% |
| python-semver | bump resets lower parts | 74% | 40% |
| | compare by precedence | 69% | 32% |
| | format to string | 58% | 26% |
| | match expression | 68% | 42% |

What it shows:

- Across these 12 criteria, assertion-free tests scored 0 to 50% and real tests 58 to 97%. The gap is real but narrow
  at the edges (50% against 58%). 60% sits above every assertion-free score and above one real score
  (semver "format", 58%, four tests, 83 changes). A bar near 55% would have separated this sample perfectly. 12 criteria
  from 3 projects is too little to move the default, so it stays at 60%.
- Crash-only detection reaches 50% on its own (cart R3: dropping a `not` makes the code raise). Part of any score is
  "the code crashed", not "a test noticed a wrong value". Idea to test next: count a change as caught only when the
  test failed on an assertion, and report crashes separately.
- python-tabulate (4 criteria, real 45 to 84%) and python-slugify (3 criteria, real 64 to 69%) could not be used for
  this control: their tests assert through helper functions and `unittest` methods, not bare `assert`, so stripping
  changed nothing. Their real scores are only extra evidence that scores spread across 45 to 84%.
- A first run printed the real and assertion-free columns swapped for humanize. Cause: two copies of the harness
  were running in the same project folder, one rewriting the test files while the other ran. Rerun alone, the
  numbers above came out. The harness has to run one project at a time.
- Not measured: run time, and any project that is not pure Python.

### Assertion or crash (2026-12-09)

Each caught change is now labelled: a test failed on an assertion (`AssertionError`, `pytest.fail`, a missing
`pytest.raises`), or the changed code only raised something else. `CriterionResult.assertion_score` is the share of the
weight caught by an assertion. Same 12 criteria, same method as above:

| Project | Criterion | Real, all caught | Real, by assertion | No asserts, all | No asserts, by assertion |
|---|---|---|---|---|---|
| cart_fixed | R1 | 91% | 91% | 0% | 0% |
| | R2 | 82% | 82% | 0% | 0% |
| | R3 | 75% | **25%** | 50% | 0% |
| humanize | naturalsize | 97% | 90% | 14% | 0% |
| | intcomma | 79% | 64% | 25% | 0% |
| | ordinal | 88% | 87% | 13% | 0% |
| | natural_list | 95% | 75% | 25% | 0% |
| | apnumber | 93% | 78% | 36% | 0% |
| python-semver | bump | 74% | 55% | 40% | 7% |
| | compare | 69% | 44% | 32% | 6% |
| | format | 58% | 34% | 26% | 0% |
| | match | 68% | 30% | 42% | 4% |

- Tests with the assertions removed score 0 to 7% by assertion. Real tests score 25 to 91%. The gap (7 against 25) is
  wider than with the plain score (50 against 58), so this is the better signal for "the tests check something".
- It cannot replace the plain score. A real test can fail by a crash legitimately: in cart R3, dropping a `not` makes the
  code raise before the test's assertion is reached, and the test does notice. Judging by assertions alone would put R3
  at 25% and semver "match" at 30%, which are good tests. So a crash still counts as caught, and is reported
  ("N of the caught changes only made the code crash").
- Rule added: a criterion is not proven unless at least 15% of the weight was caught by an assertion
  (`ASSERTION_FLOOR`), on top of the 60% bar. The floor sits between 7% and 25%. It would only change a verdict for tests
  that reach the bar through crashes alone, which this sample never did (the highest crash-only score was 50%), so
  it is a guard for a case not yet seen in practice, not a measured improvement. Same limit as before: 12 criteria, 3
  projects, criteria written by me.
- Checked on the suites that assert through `unittest` methods and helper functions: python-slugify (3 criteria) scores
  34 to 44% by assertion and python-tabulate (4 criteria) 30 to 68%, so those failures are classified as assertions
  and the 15% floor does not touch them. (Their stripped control is meaningless, since there is no bare `assert` to
  strip, and gives the same numbers as the real run.)

### Whole flow over a real MCP session on python-semver (2026-12-09)

`apodix mcp` started as a child process with stdin kept open (as a client does), `initialize`, `tools/list`, then
`verify_done` on a scratch clone of python-semver (670 tests). Criteria written by me, as before.

- The protocol part worked: the server answered, listed both tools and returned a report. `isError` was false.
- **`apodix suggest`, first suggestion wrong for all 3 criteria.** "bumping the major version resets minor and patch" got
  a subclass test (67%); "compare by precedence" got an `is_compatible` test (65%); "formats back to its string" got a
  subclass test (85%) while the right test came second (75%). The right tests were in the top five each time. I marked
  the tests by hand. `suggest` is a starting point to review, as the README already says; do not run `--apply` unchecked.
- **Without `[in: ...]`: 0 of 3 proven** (55%, 31% and 42%). Survivors were dominated by `_deprecated.py` wrappers that
  the tests pass through, the same noise the first trials found.
- **The hint can point at the wrong function.** For R1 it named `bump_minor` (3 of 3 caught) because the criterion says
  "minor", not `bump_major`. Following it blindly would judge the wrong code. The report now says to check the named
  function is the right one, but the hint logic is unchanged.
- **With `[in: bump_major]`, `[in: compare]`, `[in: __str__]`: 3 of 3 proven, in 5 seconds** (R1 100%, R2 74% with a
  "weak spots" headline from `verify_done`). Naming the functions is what makes the result usable on a real project.
  An agent has to be told to do it, so a skill or the tool description should say so (the tool description does not yet).
- Not measured: a real agent doing this by itself in a Claude client.
