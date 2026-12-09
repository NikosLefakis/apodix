"""The files a release depends on agree with each other, so a version or name cannot drift unnoticed."""

import json
import re
from pathlib import Path

from apodix import __version__

ROOT = Path(__file__).resolve().parents[1]


def _server():
    return json.loads((ROOT / "server.json").read_text(encoding="utf-8"))


def test_server_json_matches_the_package_version():
    server = _server()
    assert server["version"] == __version__
    assert server["packages"][0]["version"] == __version__
    assert server["packages"][0]["identifier"] == "apodix"


def test_server_json_description_fits_the_registry_limit():
    assert len(_server()["description"]) <= 100


def test_server_json_starts_the_stdio_server_with_the_mcp_command():
    package = _server()["packages"][0]
    assert package["transport"]["type"] == "stdio"
    assert {"type": "positional", "value": "mcp"} in package["packageArguments"]


def test_readme_carries_the_registry_ownership_marker_for_the_same_name():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    match = re.search(r"mcp-name: (\S+?)\s*(?:-->|$)", readme, re.M)
    assert match and match.group(1) == _server()["name"]


def test_the_changelog_mentions_the_current_version():
    assert f"## {__version__}" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
