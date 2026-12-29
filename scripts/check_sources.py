#!/usr/bin/env python3
"""Validate the guide index against Git trees."""

import argparse
from functools import cache
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.parse
import urllib.request

from index_sources import ROOT, sources_for


@cache
def tree(repo, ref, local):
    if local:
        command = ["git", "-C", str(local / repo.split("/")[-1]), "ls-tree", "-r", "-t", "--name-only", ref]
        return set(subprocess.check_output(command, text=True).splitlines())
    rev = urllib.parse.quote(ref, safe="")
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/git/trees/{rev}?recursive=1")
    if os.getenv("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
    if result["truncated"]:
        raise ValueError(f"Incomplete Git tree for {repo}. Use --local instead.")
    return {entry["path"] for entry in result["tree"]}


def check(local):
    index = json.loads((ROOT / "supplements.json").read_text())
    errors, sources = [], set()
    for guide in index["supplements"]:
        doc = ROOT / guide["folder"] / "README.md"
        if sources_for(doc) != guide["sources"]:
            errors.append(f"{doc}: run scripts/index_sources.py to refresh the index")
        for key in guide["combines"]:
            if key not in index["libraries"]:
                errors.append(f"{doc}: unknown library {key}")
        for source in guide["sources"]:
            repo, ref, path = (source[key] for key in ("repo", "ref", "path"))
            if repo != index["libraries"][source["multivitamin"]]["repo"]:
                errors.append(f"{doc}: wrong repo {repo}")
            paths = tree(repo, ref, local)
            if path and path.rstrip("/") not in paths:
                errors.append(f"{doc}: missing {repo}@{ref}/{path}")
            sources.add((repo, ref, path))

    print(f"{len(sources)} unique sources, {len(errors)} errors")
    for error in errors:
        print(error, file=sys.stderr)
    return bool(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="Folder of up-to-date main checkouts instead of GitHub")
    args = parser.parse_args()
    sys.exit(check(args.local))
