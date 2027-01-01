"""Verify a clean distribution checkout before installing or tagging it."""

import hashlib
import json
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml


def require(ok, message):
    if not ok:
        raise SystemExit(message)


root = Path(__file__).resolve().parents[1]
os.chdir(root)
version = Path("VERSION").read_text().strip()
require(re.fullmatch(r"\d+\.\d+\.\d+", version), "Invalid VERSION")
if os.getenv("GITHUB_REF_TYPE") == "tag":
    require(os.environ["GITHUB_REF_NAME"] == "v" + version, "Tag differs from VERSION")

receipt = json.loads(Path("PROVENANCE.json").read_text())
require(set(receipt) == {"version", "artifact_digest", "skills"}, "Unexpected receipt fields")
require(receipt["version"] == version, "Wrong receipt version")
plugin = json.loads(Path(".claude-plugin/plugin.json").read_text())
market = json.loads(Path(".claude-plugin/marketplace.json").read_text())
require(plugin["version"] == version and plugin["name"] == "mingstack", "Wrong plugin")
require(
    [(p["name"], p["source"]) for p in market["plugins"]] == [("mingstack", "./")],
    "Expected only the root plugin",
)

allowed = {
    "skills",
    "VERSION",
    "LICENSE",
    "README.md",
    ".claude-plugin",
    ".github",
    "PROVENANCE.json",
}
digest = hashlib.sha256()
for path in sorted(Path(".").rglob("*"), key=str):
    if path.parts[0] == ".git":
        continue
    require(not path.is_symlink(), f"Unexpected link: {path}")
    require(path.parts[0] in allowed and "evals" not in path.parts, f"Unexpected path: {path}")
    if path.is_dir() or path == Path("PROVENANCE.json"):
        continue
    data = path.read_bytes()
    mode = "100755" if path.stat().st_mode & 0o100 else "100644"
    digest.update(f"{mode} {hashlib.sha256(data).hexdigest()}  {path}\n".encode())
    text = data.decode()
    if path.suffix == ".md":
        for link in re.findall(r"\[[^\]\n]*\]\(([^\s)]+)\)", text):
            url = urlsplit(link)
            if not url.scheme and not url.netloc and url.path:
                target = (path.parent / unquote(url.path)).resolve()
                require(target.is_relative_to(root) and target.exists(), f"Broken link in {path}")
    if path.suffix == ".py" or path.name == "decision-api":
        compile(text, str(path), "exec")

require(digest.hexdigest() == receipt["artifact_digest"], "Files differ from the release receipt")
names = sorted(p.name for p in Path("skills").iterdir())
require(names and names == receipt["skills"], "Unexpected skill inventory")
for name in names:
    manifest = Path("skills", name, "SKILL.md")
    header, metadata, body = manifest.read_text().split("---", 2)
    fields = yaml.safe_load(metadata)
    require(
        not header and body.strip() and fields["name"] == name and fields["description"].strip(),
        f"Invalid skill: {name}",
    )
    require(isinstance(fields.get("disable-model-invocation", False), bool), f"Bad policy: {name}")
for notice in (
    "LICENSE",
    "skills/frontend-design/LICENSE.txt",
    "skills/empirical-research/LICENSE",
    "skills/design-doc/LICENSE",
    "skills/harness-audit/scripts/skill-cleaner.LICENSE",
):
    require(Path(notice).read_text().strip(), f"Missing notice: {notice}")
print(f"Verified Mingstack {version} ({len(names)} skills)")
