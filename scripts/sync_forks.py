#!/usr/bin/env python3
"""Sync default branches for recently updated owned forks."""

import datetime as dt
import json
import os
import subprocess


def gh_api(path, *extra):
    out = subprocess.check_output(["gh", "api", *extra, path], text=True)
    return json.loads(out)


def main():
    owner = os.environ["OWNER"]
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=730)

    pages = gh_api(
        f"/users/{owner}/repos?type=owner&per_page=100",
        "--paginate",
        "--slurp",
    )
    repos = [repo for page in pages for repo in page]

    for repo in repos:
        if repo["owner"]["login"] != owner:
            continue
        if not repo["fork"]:
            continue
        pushed_at = dt.datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
        if pushed_at < cutoff:
            continue

        full_name = repo["full_name"]
        repo_data = gh_api(f"/repos/{full_name}")
        if repo_data["owner"]["login"] != owner:
            print(f"Skipping {full_name}: not owned by {owner}")
            continue
        if not repo_data["fork"]:
            print(f"Skipping {full_name}: not a fork")
            continue

        parent = repo_data["parent"]
        fork_branch = repo_data["default_branch"]
        parent_owner = parent["owner"]["login"]
        parent_branch = parent["default_branch"]
        if fork_branch != repo["default_branch"]:
            print(f"Skipping {full_name}: default branch changed during run")
            continue

        compare = gh_api(
            f"/repos/{full_name}/compare/{fork_branch}...{parent_owner}:{parent_branch}"
        )
        parent_ahead = compare["ahead_by"]
        fork_unique = compare["behind_by"]

        if parent_ahead > 0 and fork_unique == 0:
            print(f"Syncing {full_name}:{fork_branch}")
            subprocess.run(
                ["gh", "repo", "sync", full_name, "-b", fork_branch],
                check=True,
            )
        else:
            print(
                f"Skipping {full_name}: parent_ahead={parent_ahead}, fork_unique={fork_unique}"
            )


if __name__ == "__main__":
    main()
