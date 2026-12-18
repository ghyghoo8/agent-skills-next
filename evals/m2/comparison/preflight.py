"""Paired Codex experiment. Use only disposable evaluation homes, never a user's home."""
import asyncio
import hashlib
import json
import os
import platform
import shutil
import runpy
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAME = "agent-skills-next"
EXPECTED = {
    "build-change",
    "diagnose",
    "review-change",
    "verify-behavior",
    "plan-work",
    "evaluate-options",
    "scope-and-complexity-review",
}
discover = runpy.run_path(str(ROOT / "evals/m1/discovery.py"))["discover"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(folder):
    return {
        str(p.relative_to(folder)): digest(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file() and not p.is_symlink()
    }


def env(base):
    return dict(
        HOME=str(base / "home"),
        CODEX_HOME=str(base / "codex"),
        PATH=os.environ["PATH"],
        TMPDIR=str(base / "tmp"),
        LANG="en_US.UTF-8",
    )


def cli(base, *args, timeout=45):
    return subprocess.run(
        ["codex", *args],
        cwd=base / "work",
        env=env(base),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def prepare(base, arm):
    for sub in ["home", "codex", "tmp", "work"]:
        (base / sub).mkdir(parents=True)
    if arm == "B":
        cli(
            base, "plugin", "marketplace", "add", str(ROOT), "--json"
        ).check_returncode()
        added = cli(base, "plugin", "add", NAME + "@" + NAME, "--json")
        added.check_returncode()
        info = json.loads(added.stdout)
        cache = Path(info["installedPath"]).resolve()
        if not cache.is_relative_to(base / "codex") or info["version"] != "0.2.0":
            raise RuntimeError("unexpected cache or version")
        if inventory(cache) != inventory(ROOT / "plugins" / NAME):
            raise RuntimeError("cache differs from local plugin")
    start = time.monotonic()
    listing = asyncio.run(asyncio.wait_for(discover(base / "work", env(base)), 30))
    elapsed = round(time.monotonic() - start, 3)
    enabled = [s for s in listing["skills"] if s["enabled"]]
    chosen = {
        s["name"].split(":")[1]: s for s in enabled if s["name"].startswith(NAME + ":")
    }
    if listing.get("errors") or set(chosen) != (EXPECTED if arm == "B" else set()):
        raise RuntimeError("unexpected discovery")
    for key, skill in chosen.items():
        if Path(skill["path"]).resolve() != cache / "skills" / key / "SKILL.md":
            raise RuntimeError("unexpected skill source")
    auth = cli(base, "login", "status")
    state = "available" if auth.returncode == 0 else "unavailable"
    return dict(
        arm=arm,
        version=cli(base, "--version").stdout.strip(),
        auth=state,
        discovery_seconds=elapsed,
        skills=sorted(chosen),
        other_enabled=sorted(s["name"] for s in enabled if s not in chosen.values()),
        name_description_chars=sum(
            len(k) + len(s["description"]) for k, s in chosen.items()
        ),
    )


def main():
    print(
        json.dumps(
            dict(
                host=platform.system(),
                machine=platform.machine(),
                python=platform.python_version(),
                inputs={n: digest(HERE / n) for n in ("cases.json", "protocol.md")},
                package=inventory(ROOT / "plugins" / NAME),
            )
        )
    )
    with TemporaryDirectory() as temp:
        base = Path(temp).resolve()
        for arm in "AB":
            print(json.dumps(prepare(base / arm, arm)))
        project = base / "A"
        shutil.copytree(
            ROOT / "plugins" / NAME / "skills", project / "work/.agents/skills"
        )
        listing = asyncio.run(
            asyncio.wait_for(discover(project / "work", env(project)), 30)
        )
        found = {s["name"] for s in listing["skills"] if s["enabled"]}
        if listing.get("errors") or not EXPECTED <= found:
            raise RuntimeError("project discovery failed")
        print("project copies", sorted(EXPECTED))


if __name__ == "__main__":
    main()
