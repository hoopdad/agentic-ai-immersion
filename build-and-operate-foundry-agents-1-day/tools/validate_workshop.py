"""Offline one-day workshop checks; never authenticate or deploy."""
from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from py_to_ipynb import build_notebook, validate_cell_descriptions, validate_step_ids

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
WALKTHROUGHS = {
    "lab01": ("lab01_identity_project.py", "lab01_walkthrough.ipynb", "1"),
    "lab04": ("lab04_deploy_invoke.py", "lab04_walkthrough.ipynb", "4"),
    "lab07": ("lab07_specialist_orchestration.py", "lab07_walkthrough.ipynb", "7"),
}
HOSTED_PACKAGES = {
    "hosted-agent-basics/hosted",
    "hosted-multi-agent-handoff/hosted",
}


def run(*args: str) -> None:
    subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        check=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )


def main() -> None:
    for path in (REPO / ".devcontainer").glob("*.sh"):
        if b"\r" in path.read_bytes():
            raise ValueError(f"Bash script must use LF line endings, including in the working tree: {path}")
    excluded = {".venv", "__pycache__", "artifacts", ".azure"}
    for path in ROOT.rglob("*.py"):
        if not excluded.intersection(path.relative_to(ROOT).parts):
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    expected_notebooks = {
        ROOT / "1-day-labs" / directory / notebook_name
        for directory, (_, notebook_name, _) in WALKTHROUGHS.items()
    }
    actual_notebooks = set((ROOT / "1-day-labs").glob("*/*.ipynb"))
    if actual_notebooks != expected_notebooks:
        raise ValueError(
            "One-day workshop must contain exactly three expected walkthroughs: "
            f"missing={expected_notebooks - actual_notebooks}, unexpected={actual_notebooks - expected_notebooks}"
        )
    for directory, (script_name, notebook_name, prefix) in WALKTHROUGHS.items():
        source = ROOT / "1-day-labs" / directory / script_name
        guide = source.with_name("README.md")
        if len(list(source.parent.glob("*.ipynb"))) != 1 or len(list(source.parent.glob("*.py"))) != 1:
            raise ValueError(f"{source.parent}: each folder must hold exactly one lab source and notebook")
        if not guide.read_text(encoding="utf-8").startswith(f"# Lab {prefix}:"):
            raise ValueError(f"{guide}: document only this folder's Lab {prefix}")
        path = source.with_name(notebook_name)
        if b"\r" in path.read_bytes():
            raise ValueError(f"Regenerate {path} with LF line endings.")
        run("tools/py_to_ipynb.py", "--check", str(path))
        notebook = json.loads(path.read_text(encoding="utf-8"))
        script = source.read_text(encoding="utf-8")
        if notebook != build_notebook(script, seed=source.stem):
            raise ValueError(f"Regenerate {path} from {source}")
        title = "".join(notebook["cells"][0]["source"]).splitlines()[0]
        expected_title = f"# Lab {prefix}:"
        if not title.startswith(expected_title):
            raise ValueError(f"{path}: expected notebook title {expected_title!r}, got {title!r}")
        step_problems = validate_step_ids(notebook, prefix) + validate_cell_descriptions(notebook)
        if step_problems:
            raise ValueError(f"{path}: {'; '.join(step_problems)}")
        for cell in notebook["cells"]:
            text = "".join(cell["source"])
            if cell["cell_type"] == "raw":
                raise ValueError(f"Raw shell cells are not learner notebook actions: {path}")
            if cell["cell_type"] == "code":
                if cell.get("outputs") or cell.get("execution_count") is not None:
                    raise ValueError(f"Executed notebook output must not be committed: {path}")
                if any(token in text for token in ("argparse.ArgumentParser", "RUN_LAB", 'if __name__ == "__main__"')):
                    raise ValueError(f"CLI-only code or environment gates in learner notebook: {path}")
                ast.parse(text, filename=str(path))
    pins = {
        line.lower()
        for line in (REPO / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if "==" in line
    }
    requirements_files = sorted((ROOT / "1-day-labs/products").glob("**/requirements.txt"))
    actual_requirements = {
        path.parent.relative_to(ROOT / "1-day-labs/products").as_posix()
        for path in requirements_files
    }
    if actual_requirements != HOSTED_PACKAGES:
        raise ValueError(
            f"Hosted requirements differ: missing={HOSTED_PACKAGES - actual_requirements}, "
            f"unexpected={actual_requirements - HOSTED_PACKAGES}"
        )
    for path in requirements_files:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#") and line.lower() not in pins:
                raise ValueError(f"Hosted requirement does not match root lock: {path}: {line}")
    for name in ("marketplace_data", "session_store", "message_store"):
        run(f"common/{name}.py")
    run("tools/sync_one_day_labs.py", "--check")
    run("-m", "unittest", "discover", "-s", "tests", "-v")
    with tempfile.TemporaryDirectory(prefix="foundry-one-day-check-") as directory:
        sandbox_repo = Path(directory) / "repository"
        sandbox_repo.mkdir()
        shutil.copy2(REPO / "requirements.txt", sandbox_repo / "requirements.txt")
        marker = sandbox_repo / ".devcontainer"
        marker.mkdir()
        shutil.copy2(REPO / ".devcontainer/devcontainer.json", marker / "devcontainer.json")
        sandbox = sandbox_repo / ROOT.name
        shutil.copytree(ROOT, sandbox, ignore=shutil.ignore_patterns(
            ".env", ".env.*", ".venv", "__pycache__", "artifacts", ".azure",
        ))
        environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        prepares = sorted((sandbox / "1-day-labs/products").glob("*/hosted/prepare.py"))
        actual_packages = {
            path.parent.relative_to(sandbox / "1-day-labs/products").as_posix()
            for path in prepares
        }
        if actual_packages != HOSTED_PACKAGES:
            raise ValueError(
                f"Hosted package snapshots differ: missing={HOSTED_PACKAGES - actual_packages}, "
                f"unexpected={actual_packages - HOSTED_PACKAGES}"
            )
        for prepare in prepares:
            subprocess.run(
                [sys.executable, str(prepare)],
                cwd=prepare.parent,
                env=environment,
                check=True,
            )
    print(
        "Offline workshop checks passed: one-day Labs 1 -> 4 -> 7, three-day sync parity, "
        "and two hosted package snapshots. Azure and container-build checks are separate."
    )


if __name__ == "__main__":
    main()
