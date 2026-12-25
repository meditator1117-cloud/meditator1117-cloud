#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Push this profile to https://github.com/<user>/<user> (the profile README repo).

Usage:
    python scripts/publish.py            # create the repo if missing, then push
    python scripts/publish.py --dry-run  # only show what would happen
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GH = "gh"


def run(cmd: list, dry: bool = False) -> int:
    printable = " ".join(cmd)
    if dry:
        print(f"  [dry] {printable}")
        return 0
    print(f"  $ {printable}")
    return subprocess.call(cmd)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="Xanter169")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    profile_repo = f"{args.user}/{args.user}"

    print("[1/5] checking gh auth")
    if run([GH, "auth", "status"], args.dry_run) != 0:
        print("\n  gh 未登录。先运行： gh auth login")
        return 1

    print(f"[2/5] ensuring repo {profile_repo} exists")
    run([GH, "repo", "view", profile_repo], args.dry_run)
    if run([GH, "repo", "view", profile_repo], args.dry_run) != 0:
        run([GH, "repo", "create", profile_repo, "--public", "--description",
             f"{args.user} — profile README"], args.dry_run)
    else:
        print("  repo already exists, skipping create")

    print("[3/5] setting up git remote")
    run(["git", "init", "-b", "main"], args.dry_run)
    run(["git", "remote", "remove", "origin"], args.dry_run)
    run(["git", "remote", "add", "origin", f"https://github.com/{profile_repo}.git"], args.dry_run)

    print("[4/5] staging")
    run(["git", "add", "-A"], args.dry_run)
    run(["git", "commit", "-m", "feat: profile README with self-hosted SVG assets"], args.dry_run)

    print("[5/5] pushing")
    run(["git", "push", "-u", "origin", "main"], args.dry_run)

    print(f"\n完成。主页地址： https://github.com/{args.user}")
    print("提示：在 repo Settings 里把 About 填上 tagline，并确认主页已显示。")
    return 0


if __name__ == "__main__":
    sys.exit(main())