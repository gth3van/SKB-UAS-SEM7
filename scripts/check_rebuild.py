"""Repeat the audit without existing outputs and compare the bytes on this machine."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def artifacts(base):
    folders = ("data/digitized", "results/tables", "results/figures", "results/replication")
    return {path.relative_to(base) for folder in folders for path in (base/folder).glob("*")
            if path.suffix in (".csv", ".png", ".json")}


def main():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="skb_audit_") as temp:
        work = Path(temp)
        for name in ("scripts", "tests", "src", "configs"):
            shutil.copytree(root/name, work/name, ignore=shutil.ignore_patterns("__pycache__"))
        (work/"references").mkdir()
        shutil.copy2(root/"references/s41598-026-41657-2.pdf", work/"references")
        for args in (["unittest","discover","-s","tests","-v"],
                     ["scripts.verify"], ["scripts.audit_figures"], ["scripts.tune"],
                     ["scripts.experiments"], ["scripts.stability"], ["scripts.plots"]):
            subprocess.run([sys.executable, "-m", *args], cwd=work, check=True)
        expected, rebuilt = artifacts(root), artifacts(work)
        changed = {p for p in expected & rebuilt if (root/p).read_bytes() != (work/p).read_bytes()}
        problems = changed | (expected ^ rebuilt)
        if problems or not rebuilt:
            raise SystemExit(f"Different or missing outputs: {sorted(map(str,problems))}")
        print(f"VERIFIED: {len(rebuilt)} files identical in a clean working directory.")


if __name__ == "__main__":
    main()
