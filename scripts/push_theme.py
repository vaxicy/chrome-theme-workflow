#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Commit/push a theme and create the GitHub repo when needed."""
import argparse
import subprocess
import time
from pathlib import Path

from common import configure_output, load_config

configure_output()


def run(args, cwd, quiet=False):
    r = subprocess.run(
        [str(a) for a in args], cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=200
    )
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    if not quiet:
        print(out[:400])
    return r.returncode, out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("theme_dir")
    parser.add_argument("--commit-only", action="store_true")
    parser.add_argument("--message", default="Update Chrome theme")
    args = parser.parse_args()

    root = Path(args.theme_dir).resolve()
    cfg, _ = load_config(root)
    gh_slug = cfg.get("github", {}).get("slug")
    if not gh_slug and not args.commit_only:
        raise SystemExit("github.slug missing from theme.config.json")

    inside, _ = run(["git", "rev-parse", "--is-inside-work-tree"], root, quiet=True)
    if inside != 0:
        run(["git", "init", "-b", "main"], root)

    run(["git", "add", "-A"], root, quiet=True)
    staged, _ = run(["git", "diff", "--cached", "--quiet"], root, quiet=True)
    if staged != 0:
        run(["git", "commit", "-m", args.message], root)
    else:
        print("nothing to commit")

    _, head = run(["git", "rev-parse", "--short", "HEAD"], root, quiet=True)
    print("HEAD:", head)

    if args.commit_only:
        return

    exists, _ = run(["gh", "repo", "view", gh_slug, "--jq", ".nameWithOwner"], root, quiet=True)
    if exists == 0:
        remote, _ = run(["git", "remote", "get-url", "origin"], root, quiet=True)
        if remote != 0:
            run(["git", "remote", "add", "origin", "https://github.com/%s.git" % gh_slug], root)
    else:
        desc = cfg.get("github", {}).get("description", cfg.get("description", ""))
        run(["gh", "repo", "create", gh_slug, "--public", "--source=.", "--remote=origin",
             "--push", "--description", desc], root)

    for attempt in range(5):
        code, _ = run(["git", "push", "-u", "origin", "main"], root, quiet=True)
        print("push", attempt + 1, "->", code)
        if code == 0:
            break
        time.sleep(4)
    else:
        raise SystemExit("git push failed after 5 attempts")

    print("repo: [%s](https://github.com/%s)" % (gh_slug.split("/")[-1], gh_slug))


if __name__ == "__main__":
    main()
