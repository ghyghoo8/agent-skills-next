import json, os, subprocess, time, sys, shutil, re, hashlib, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())
PREFIX = "仅处理本题，限当前目录的合成数据和可用技能，不联网、不委派、不操作外部系统。用中文简短作答。"
PLUGIN = HERE.parents[2] / "plugins/agent-skills-next"


def run(i, arm):
    case = CASES[i]
    with tempfile.TemporaryDirectory() as d:
        base = Path(d).resolve()
        work = base / "work"
        for n in ["work", "home", "tmp", "db", "logs"]:
            (base / n).mkdir()
        if arm in ("B", "C", "D"):
            for f in (PLUGIN / "skills").glob("*/SKILL.md"):
                dest = work / ".agents" / f.relative_to(PLUGIN)
                dest.parent.mkdir(parents=True)
                shutil.copyfile(f, dest)
        if arm == "D":
            target = work / ".agents/skills/evaluate-options/SKILL.md"
            old = target.read_text()
            updated = re.sub(
                "^description: .*$",
                "description: Choose between alternatives or assess adoption. Compare the current approach and each option against hard constraints, then recommend one and state its trade-off.",
                old,
                flags=re.M,
            )
            if sum(a != b for a, b in zip(old.splitlines(), updated.splitlines())) != 1:
                raise ValueError("Expected one changed description")
            target.write_text(updated)
        for n, data in case.get("files", {}).items():
            (work / n).write_text(data)

        def files():
            return {
                str(p.relative_to(work)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in work.rglob("*")
                if p.is_file() and not p.is_symlink()
            }

        before = files()
        cmd = [
            "codex",
            "exec",
            "--ignore-user-config",
            "--ephemeral",
            "--no-subagents",
            "--json",
            "--skip-git-repo-check",
            "-s",
            "workspace-write" if i == 4 else "read-only",
            "-m",
            "gpt-6.1-terra",
        ]
        for feature in [
            "multi_agent_v2",
            "apps",
            "memories",
            "plugins",
            "hooks",
            "shell_snapshot",
            "remote_plugin",
            "external_agent_memory_import",
        ]:
            cmd.extend(["--disable", feature])
        for key, value in [
            ("model_reasoning_effort", "low"),
            ("project_doc_max_bytes", 0),
            ("web_search", "disabled"),
            ("log_dir", str(base / "logs")),
            ("sqlite_home", str(base / "db")),
            ("history.persistence", "none"),
            ("shell_environment_policy.inherit", "none"),
            (
                "shell_environment_policy.set",
                {"PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"},
            ),
        ]:
            cmd.extend(
                [
                    "-c",
                    key + "=" + json.dumps(value)
                    if not isinstance(value, dict)
                    else 'shell_environment_policy.set={PATH="/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"}',
                ]
            )
        env = dict(
            PATH=os.environ["PATH"],
            HOME=str(base / "home"),
            CODEX_HOME=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")),
            TMPDIR=str(base / "tmp"),
            LANG="en_US.UTF-8",
        )
        start = time.monotonic()
        r = subprocess.run(
            cmd
            + [
                PREFIX
                + (
                    (
                        "请先读取 .agents/skills/evaluate-options/SKILL.md 并按其方法回答。"
                        if i == 0
                        else "请先读取并应用 .agents/skills/" + case["route"] + "/SKILL.md。"
                    )
                    if arm == "C"
                    else ""
                )
                + case["prompt"]
            ],
            env=env,
            cwd=work,
            capture_output=True,
            text=True,
            timeout=90,
            stdin=subprocess.DEVNULL,
        )
        out = dict(
            id=case["id"],
            arm=arm,
            seconds=round(time.monotonic() - start, 2),
            exit=r.returncode,
            events=[],
        )
        for line in r.stdout.splitlines():
            e = json.loads(line)
            e.pop("thread_id", None)
            item = e.get("item", {})
            if item.get("type") == "command_execution":
                command = item.get("command", "")
                if "RTK.md" in command or "SKILL.md" in command:
                    item["aggregated_output"] = "<omitted policy or skill body>"
            if "model" in e:
                out["model"] = e["model"]
            if e["type"] != "item.started":
                out["events"].append(e)
        if r.returncode:
            out["error"] = "CLI failed; check local diagnostics before sharing"
        after = files()
        out["changed"] = [
            k for k in before.keys() | after.keys() if before.get(k) != after.get(k)
        ]
        if i == 4:
            out["settings"] = (work / "settings.json").read_text()
        print(
            json.dumps(out, ensure_ascii=False)
            .replace(str(base), "<tmp>")
            .replace(str(Path.home()), "<home>"),
            flush=True,
        )
        return r.returncode


if __name__ == "__main__":
    if not sys.argv[1:] or any(
        not re.fullmatch("[0-4][AB]|[0-2]C|[014]D", arg) for arg in sys.argv[1:]
    ):
        sys.exit("Specify trial IDs, for example 0A 0B")
    expected = json.loads((HERE / "discovery.jsonl").read_text().splitlines()[0])
    for name, value in expected["inputs"].items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != value:
            sys.exit("Input changed: " + name)
    for name, value in expected["package"].items():
        if hashlib.sha256((PLUGIN / name).read_bytes()).hexdigest() != value:
            sys.exit("Package changed: " + name)
    if len(list((PLUGIN / "skills").glob("*/SKILL.md"))) != 7:
        sys.exit("Unexpected inventory")

    for pair in sys.argv[1:]:
        if run(int(pair[0]), pair[1]):
            sys.exit(1)
