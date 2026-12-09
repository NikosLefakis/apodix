# Security

## What Apodix does that you should know

Apodix **runs the code of the project you point it at**: pytest imports its `conftest.py` and modules, in temporary
copies of the project folder. Run it, and let an agent run it through the MCP server, only on projects you trust.
The copies include a `.env` file if the project has one, and are deleted afterwards.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private reporting: on the repository, **Security → Report a
vulnerability**. If that button is missing, open an issue that says only that you have a security report and how to
reach you, without details. This is a one-person project, so expect a reply in days, not hours.

## Supported versions

Only the latest release.
