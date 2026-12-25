#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish this folder to https://github.com/<user>/<user> (the profile repo).

Usage:
    python scripts/publish.py            # create the repo if missing, commit, push
    python scripts/publish.py --dry-run  # print every command, change nothing

Requires GitHub CLI (https://cli.github.com/) and `gh auth login` first.
After pushing, the script checks the external links used in README.md and
warns about any that would still 404 for visitors.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GH = "gh"

# External links embedded in README.md. A visitor clicking one of these must
# not hit a 404, so the script checks them after pushing.
LINKS = [
    ("Idea-Lens 仓库", "https://github.com/{user}/Idea-Lens"),
    ("个人站", "https://{user}.github.io/"),
]


def run(cmd: list, dry: bool = False, capture: bool = False) -> subprocess.CompletedProcess | None:
    if dry:
        print(f"  [dry] {' '.join(cmd)}")
        return None
    if not capture:
        print(f"  $ {' '.join(cmd)}")
    return subprocess.run(
        cmd,
        cwd=str(ROOT),
        capture_output=capture,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def probe(url: str, timeout: float = 10.0) -> int:
    """HTTP status of `url`; 0 means the request itself failed."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "profile-publisher"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Publish the profile README repo")
    ap.add_argument("--user", default="meditator1117-cloud")
    ap.add_argument("--dry-run", action="store_true", help="print commands without running them")
    ap.add_argument("--skip-link-check", action="store_true", help="do not probe README links afterwards")
    args = ap.parse_args()

    user = args.user
    profile_repo = f"{user}/{user}"

    print("[1/5] 检查 gh 登录状态")
    if not args.dry_run and shutil.which(GH) is None:
        print("  找不到 gh（GitHub CLI）。安装后运行 gh auth login： https://cli.github.com/")
        return 1
    if args.dry_run:
        print(f"  [dry] {GH} auth status")
    else:
        auth = run([GH, "auth", "status"], capture=True)
        if auth.returncode != 0:
            print("\n  gh 未登录。先运行： gh auth login")
            return 1
        who = run([GH, "api", "user", "--jq", ".login"], capture=True)
        login = (who.stdout or "").strip() if who and who.returncode == 0 else ""
        if login and login.lower() != user.lower():
            print(f"  当前登录账号是 {login}，与 --user {user} 不一致，改用 {login}")
            user = login
            profile_repo = f"{user}/{user}"
        print(f"  已登录：{login or user}")

    print(f"[2/5] 确保 {profile_repo} 仓库存在且公开")
    if args.dry_run:
        print(f"  [dry] {GH} repo view {profile_repo} --json nameWithOwner,visibility")
        print(f"  [dry] {GH} repo create {profile_repo} --public --description \"{user} — profile README\" --disable-wiki")
    else:
        view = run([GH, "repo", "view", profile_repo, "--json", "nameWithOwner,visibility"], capture=True)
        if view.returncode == 0:
            print(f"  {profile_repo} 已存在，跳过创建")
        else:
            print(f"  {profile_repo} 不存在，创建公开仓库")
            made = run([
                GH, "repo", "create", profile_repo, "--public",
                "--description", f"{user} — profile README",
                "--disable-wiki",
            ])
            if made.returncode != 0:
                print("  创建仓库失败，请检查上面的报错。")
                return 1

    print("[3/5] 配置 git 远端 origin")
    # Include the username in the HTTPS URL: it authenticates the same way and
    # avoids global `url.<mirror>.insteadOf` rewrites that break git push.
    url = f"https://{user}@github.com/{profile_repo}.git"
    if args.dry_run:
        print(f"  [dry] git remote ... -> {url}")
    else:
        inside = run(["git", "rev-parse", "--is-inside-work-tree"], capture=True)
        if inside.returncode != 0:
            run(["git", "init", "-b", "main"])
        branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture=True)
        if branch.returncode == 0 and branch.stdout.strip() not in ("main", "HEAD"):
            run(["git", "branch", "-M", "main"])
        current = run(["git", "remote", "get-url", "origin"], capture=True)
        if current.returncode == 0 and current.stdout.strip() == url:
            print(f"  origin 已指向 {url}")
        elif current.returncode == 0:
            run(["git", "remote", "set-url", "origin", url])
        else:
            run(["git", "remote", "add", "origin", url])

    print("[4/5] 提交改动")
    if args.dry_run:
        print("  [dry] git add -A && git commit -m \"feat: profile README with self-hosted SVG assets\"")
    else:
        run(["git", "add", "-A"])
        staged = run(["git", "diff", "--cached", "--quiet"], capture=True)
        if staged.returncode == 0:
            print("  没有需要提交的改动")
        else:
            committed = run(["git", "commit", "-m", "feat: profile README with self-hosted SVG assets"])
            if committed.returncode != 0:
                print("  提交失败，请检查上面的报错。")
                return 1

    print("[5/5] 推送到 GitHub")
    if args.dry_run:
        print("  [dry] git push -u origin main")
    else:
        pushed = run(["git", "push", "-u", "origin", "main"])
        if pushed.returncode != 0:
            print("  推送失败。如果这个仓库是在网页上带着 README 初始化的，先执行：")
            print("    git pull --rebase origin main")
            print("  再重新运行本脚本。")
            return 1

    print(f"\n完成！主页地址： https://github.com/{user}")
    print(f"主页仓库： https://github.com/{profile_repo}")

    if args.dry_run or args.skip_link_check:
        return 0

    print("\n[链接体检] 检查 README 里的外链是否真的能打开：")
    dead = []
    for label, target in LINKS:
        target = target.format(user=user)
        status = probe(target)
        ok = status == 200
        print(f"  {'OK ' if ok else '404'}  {label}  {target}  (HTTP {status or 'error'})")
        if not ok:
            dead.append(label)

    if dead:
        print("\n注意：上面的链接目前访客点开会是 404。上线前二选一：")
        print(f"  A. 把对应项目公开/部署（Idea-Lens 仓库设为 public；个人站推到 {user}/{user}.github.io 并开启 Pages）")
        print("  B. 或者先删掉 README.md 里对应的链接，等上线后再加回来")
    else:
        print("\n所有外链均可正常访问。")

    print("\n建议顺手完成：")
    print("  · GitHub 头像 → Settings → Bio / Location / Social links 填上个人站和社媒")
    print("  · 个人主页 → Customize your pins 置顶 Idea-Lens 等代表仓库")
    print("  · 公开仓库后，到 Actions 手动跑一次 refresh-assets 工作流刷新统计卡")
    return 0


if __name__ == "__main__":
    sys.exit(main())
