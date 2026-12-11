# Apodix

[![CI](https://github.com/NikosLefakis/apodix/actions/workflows/ci.yml/badge.svg)](https://github.com/NikosLefakis/apodix/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/apodix.svg)](https://pypi.org/project/apodix/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2447F5.svg)](https://github.com/NikosLefakis/apodix/blob/main/LICENSE)
[![Landing page](https://img.shields.io/badge/site-nikoslefakis.github.io%2Fapodix-101A33.svg)](https://nikoslefakis.github.io/apodix/)

English · [Ελληνικά](https://github.com/NikosLefakis/apodix/blob/main/README.el.md)

> "Done" is not proof.

<!-- mcp-name: io.github.NikosLefakis/apodix -->

This is the official [Apodix GitHub repository](https://github.com/NikosLefakis/apodix), an open-source tool by Nikos Lefakis.
Apodix verifies AI-generated Python changes by checking whether pytest tests protect each
acceptance criterion. It returns one of three verdicts:

- **Proven**: the linked tests pass, and they fail when Apodix breaks the matching code on purpose.
- **Unproven**: tests exist, but they still pass when the code is broken.
- **Missing**: no test is linked to the requirement.

![Apodix checking the demo cart: 1 of 3 criteria proven, so the work is not done yet](https://raw.githubusercontent.com/NikosLefakis/apodix/main/docs/demo.svg)

**Version 0.1.1 is released** on [PyPI](https://pypi.org/project/apodix/) and the [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.NikosLefakis%2Fapodix). It is also listed on [mcprush](https://mcprush.com/nikoslefakis/apodix-mcp), a third-party MCP directory. Python + pytest only. Expect rough edges: see [Known limits](#known-limits).

## Try it

Install it into the environment of the Python project you want to check (Python 3.10 or newer):

```bash
python -m pip install apodix
apodix init            # creates a starter criteria.md and prints the next steps
apodix verify .        # exit code 0 when every criterion is proven, 1 otherwise
```

To see the verdicts first on the bundled demos, clone the repository:

```bash
git clone https://github.com/NikosLefakis/apodix && cd apodix
python3 -m venv .venv && .venv/bin/python -m pip install apodix    # Windows: py -3.12 -m venv .venv, then .venv\Scripts\python -m pip install apodix
.venv/bin/apodix verify demo/cart        # 1 of 3 proven. Not done yet.   (exit code 1)
.venv/bin/apodix verify demo/cart_fixed  # 3 of 3 proven. Done.           (exit code 0)
```

On Windows the commands are `.venv\Scripts\apodix verify demo\cart` and `demo\cart_fixed`.

The first demo is an agent that said "all 3 requirements done, 12 tests pass". The second is the same project after
the gaps were sent back and fixed. Other output formats: `--format md` (a pull request comment) and `--format json`.
Apodix's own tests run with `python -m pytest` (about a minute, they run the demos end to end).

## How it works

1. Reads criteria from `criteria.md` (`- R1: Orders over 100 get 10% off`).
2. Finds tests linked to each ID by a marker: `@pytest.mark.covers("R1")`.
3. Runs those tests once and records which lines of project code ran **while the tests executed** (not at import),
   and how many calls away from the test each line is.
4. Breaks those lines one small change at a time, in a scratch copy (`>` to `>=`, constants, conditions forced true or
   false, `and` swapped with `or`, a dropped `not`, return values replaced by 0) and reruns the linked tests on each
   variant. The copy goes first on the import path, so projects installed in editable mode are tested on the changed
   code too. A change the tests never imported, or whose run timed out or could not start, is reported as not tested,
   never as caught and never as a survivor.
5. Scores the criterion by weight. A change in code the test calls directly counts fully, one call deeper counts
   half, and so on. A change inside a function whose name shares a word with the criterion counts three times
   more. A criterion is **proven** when at least 60% of the weight is caught (`--min-score` changes this).
6. A criterion also needs at least 15% of the weight caught by a **failed assertion**. A change can be caught because
   a test noticed a wrong result, or only because the changed code crashed; tests that run the code and check
   nothing can still earn the second kind. The report says how many caught changes were crashes only.

The verdict comes from running code, never from a model's opinion.

`apodix init` never overwrites an existing `criteria.md`.

### Tell it which functions a criterion is about

By default Apodix guesses from the call depth and the function names. On a real project that guess is often noisy
(code the tests merely pass through also gets broken). To remove the guesswork, name the functions at the end of the
criterion and only those are changed. The report always shows that scope, so a reviewer can check it:

```
- R1: bumping the major version resets minor and patch [in: bump_major]
- R2: orders over 100 get 10% off [in: cart_total, Cart.total]
```

An unproven criterion may come with a *hint* naming a function that looks like the right one. It is found by word
overlap with the criterion, so check it before you use it.

### Link tests to criteria without marking them all by hand

```bash
.venv/bin/apodix suggest demo/cart                  # list likely tests per criterion (word matching, no model)
.venv/bin/apodix suggest . --apply --apply-min 0.5   # write the strongest markers into the test files, then review the diff
```

The first suggestion is not always the right one (on python-semver it was wrong for all three criteria tried, and the
right test was in the top five). Treat the output as a list to review.

### Lock the criteria

```bash
.venv/bin/apodix lock demo/cart     # writes criteria.lock, commit it
```

Once `criteria.lock` exists, `apodix verify` answers "Not done yet" when a criterion was reworded, added, dropped or
narrowed with `[in: ...]`, even if every test is green, and says which one. If you changed them on purpose, run
`apodix lock` again and the change shows in the diff. It makes a silent edit visible to a reviewer or CI. It does not
stop an agent with a shell from running `apodix lock` itself, which is why the MCP server has no lock tool.

### Check every pull request (GitHub Action)

```yaml
# .github/workflows/apodix.yml
on: pull_request
permissions:
  contents: read
  pull-requests: write      # lets the action post and update its comment
jobs:
  apodix:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: python -m pip install -r requirements.txt   # your project's own dependencies and pytest
      - uses: NikosLefakis/apodix@v0.1.0
        with:
          project: .
```

The action installs Apodix from this repository, runs `apodix verify` with the `python` your earlier steps use (it
does not switch Python unless you pass `python-version`), writes the report to the job summary, and keeps **one**
comment on the pull request up to date (it updates it instead of adding a new one each push). The job fails when the
work is not done; set `fail-on-unproven: "false"` to only report. Other inputs: `criteria`, `min-score`,
`max-mutants`, `python-version`, `comment`. Pull requests from forks get a read-only token, so there the report stays
in the job summary. Your project's dependencies must already be installed: the action only installs Apodix and
pytest. It is not published to the Marketplace. Use the released `@v0.1.0` tag, or pin a full commit SHA for repeatable builds. It has been tested with a stub of the GitHub CLI and on the cart demo
locally, not yet on a real runner.

### Let the agent check its own work (MCP)

```bash
claude mcp add apodix -- apodix mcp
```

This gives the agent two tools: `verify_done` (runs the check and answers `DONE`, `DONE, WITH WEAK SPOTS` or
`NOT DONE YET`, with the report) and `suggest_tests`. `DONE, WITH WEAK SPOTS` means every criterion cleared the bar
but one only just did (under 80% of the weight), and lists what the tests did not notice. `min_score` raises the
bar. The tool description tells the agent to check a hint before it adds `[in: ...]`, and never to reword, drop or
narrow a criterion to get a better verdict. The server speaks MCP over stdio with no extra package.

It has been run inside Claude Code Desktop once and through a scripted stdio session on a real project (see
`docs/RESEARCH.md`); it is not in daily use yet. A check can take from seconds to minutes; lower `max_mutants`
(default 60 for the agent) if your client times out. The repository contains the `server.json` used by the [published MCP Registry listing](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.NikosLefakis%2Fapodix).

### Teach the agent the workflow (skill)

`skills/apodix/SKILL.md` is an agent skill that explains the loop: when to call `verify_done`, how to fix each verdict, and the rules an agent must not bend (never reword, drop or narrow a criterion, never run `apodix lock`, never weaken a test). Copy the folder to `~/.claude/skills/apodix/` (or to `.claude/skills/apodix/` in a project).

## Known limits

- Linking needs a marker. `apodix suggest` helps, but it is word matching: review what it writes.
- Python and pytest only. Module-level functions and methods, no visual or async checks.
- A surviving variant is not always a bug. Some changes do not alter behavior, so "unproven" means
  "nothing would notice", not "wrong". The report lists what survived, nearest code first.
- The 60% bar and the weights are a starting point, not a calibration. On 12 criteria from 3 projects, tests with the
  assertions removed scored at most 50% and real tests at least 58%, so the bar is above the first group and below
  most of the second. Criteria and links were written by the author. See `docs/RESEARCH.md`.
- A test that exercises a lot of unrelated code (a wide setup, a deprecation wrapper) dilutes the score. On a real
  project this was the difference between 0 of 3 and 3 of 3 proven. Name the functions with `[in: ...]`.
- The verdict trusts files an agent can edit (criteria, markers, `[in: ...]`). Locking the criteria and reading the
  diff covers part of that, not all of it.
- Speed: every change runs the linked tests in a new process. `--max-mutants` (default 150) keeps the changes
  nearest to the tests first and spreads the rest. Runs measured so far took from 5 seconds to a few minutes.

## Security

- Apodix **runs the project's code**: pytest imports `conftest.py` and your modules, and it does so in the folder you
  point it at (also when an agent passes `project` to the MCP tool). Only run it on projects you trust.
- Checks run on temporary copies of the project (the whole folder, except `.git`, virtual environments and build
  folders), which are deleted afterwards. A `.env` file in the project is copied too.
- The verdict trusts files the agent can edit: `criteria.md`, the `covers` markers and `[in: ...]`. Lock the criteria
  (see above) so edits to them are flagged. The markers are not locked, so review them in the diff.
- A change whose tests time out or cannot start is never counted as caught.
- To report a vulnerability, see [SECURITY.md](https://github.com/NikosLefakis/apodix/blob/main/SECURITY.md).

## Layout

- `src/apodix/` the tool: `criteria`, `lock`, `link`, `suggest`, `words`, `mutate`, `linecov`, `plugin`, `runner`, `verify`, `report`, `mcp`, `cli`
- `demo/cart/` a cart discount where the agent's "done" claim does not hold up
- `demo/cart_fixed/` the same project after the gaps were fixed
- `tests/` tests for Apodix itself
- `action.yml` and `action_scripts/` the GitHub Action, `skills/apodix/` the agent skill
- `server.json` the MCP Registry description, `.github/workflows/release.yml` the PyPI release workflow
- `.github/` CI (Linux and Windows on Python 3.10 and 3.12, macOS on 3.12 as a non-blocking check), issue and PR templates, landing page deploy
- `docs/demo.svg` the animated demo above, rebuilt from the real output with `python tools/make_demo_svg.py`
- `tools/calibrate.py` the harness behind the calibration notes (run it on one project at a time)
- `site/index.html` landing page, `brand/` logo and brand guidelines, `docs/RESEARCH.md` market and calibration notes
- `CHANGELOG.md`, `SECURITY.md`, `CONTRIBUTING.md` in the root, `docs/RELEASING.md` the release checklist

## Contributing

See [CONTRIBUTING.md](https://github.com/NikosLefakis/apodix/blob/main/CONTRIBUTING.md). The one rule: the verdict must come from running code, never from a model's opinion.

## License

[MIT](https://github.com/NikosLefakis/apodix/blob/main/LICENSE). The core stays MIT. Contributions are accepted under the same license, with a sign-off on each commit
(see CONTRIBUTING.md).

## Name

*ἀπόδειξις* (apódeixis) is Greek for "proof, demonstration". Checked 2026-12-09: `apodix` is free on PyPI.
Checked 2026-10-23: free on npm, `apodix.dev` showed no DNS record, `apodix.io` and `apodix.com` were taken. No
trademark search has been done.

## Brand and landing page

`brand/index.html` is the brand guidelines sheet. The mark is a Reuleaux triangle (Euclid I.1
built from circles) holding the end-of-proof square. `site/` is plain HTML, CSS and JS with no build step
(`site/index.html`, `css/style.css`, `js/main.js`, `assets/`). The page is in English and Greek: English lives in the
HTML, Greek in `js/i18n.js`, and the EN/ΕΛ toggle remembers the choice (`?lang=el` also works). Preview it with
`python3 -m http.server 5173 --directory site` and open http://localhost:5173. It has three scroll-driven moments
(pinned "How it works" terminal, a construction that draws itself, a closing square). The terminal on the page shows
the real output of `apodix verify demo/cart`.
