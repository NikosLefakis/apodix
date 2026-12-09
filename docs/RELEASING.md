# Releasing

Nothing here is automatic past the PyPI upload, and a PyPI version cannot be reused once uploaded. Check each step.

## Before the first release (once)

1. **License: decided, MIT** (open-core: the core stays MIT, paid parts would be separate). The repository is MIT. Anything released under MIT stays MIT for everyone who got it, even if
   later versions change. If you want a different license (or open-core with paid parts), change it before the first
   upload.
2. On PyPI, add a *pending publisher* (Account → Publishing): project `apodix`, owner `NikosLefakis`, repository
   `apodix`, workflow `release.yml`, environment `pypi`. In GitHub, create the environment `pypi`
   (Settings → Environments), ideally with yourself as a required reviewer.
3. Protect `main` (force-push and deletion blocked, optionally require the CI check).

## Each release

1. Update `__version__` in `src/apodix/__init__.py`, `version` in `server.json` (twice), and `CHANGELOG.md`.
2. `python -m pytest -q`, then `python -m build` and `python -m twine check dist/*`.
3. Merge to `main`, then tag it: `git tag v0.1.0 && git push origin v0.1.0`. The `Release` workflow checks the tag
   against the version, builds, and uploads to PyPI after the `pypi` environment is approved.
4. When the version is on PyPI, publish to the MCP Registry (the README must contain the `mcp-name:` line, which it does):

   ```bash
   mcp-publisher validate
   mcp-publisher login github
   mcp-publisher publish
   ```

   Install `mcp-publisher` as described in the [registry quickstart](https://modelcontextprotocol.io/registry/quickstart).
   The registry is in preview, so re-read its docs first. The server name `io.github.NikosLefakis/apodix` must match
   what `server.json` and the README say; whether the registry is case-sensitive about the GitHub name is not
   confirmed here, so check what `validate` and `login` report.
5. Create a GitHub release from the tag, and (optionally) move the `v1`-style tag the Action users pin.
