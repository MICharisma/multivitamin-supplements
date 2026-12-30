#!/usr/bin/env python3
"""Validate the guide index and example map against Git trees or a Pages build."""

import argparse
from functools import cache
from itertools import combinations
import json
import os
import re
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


def check(local, pages):
    index = json.loads((ROOT / "supplements.json").read_text())
    book = json.loads((ROOT / "combinations.json").read_text())
    if book["version"] != 1:
        raise ValueError("Unsupported version of combinations.json")
    recipes = book["combinations"]
    guides = {Path(guide["folder"]).name for guide in index["supplements"]}
    catalogs = {key: lib["repo"] for key, lib in index["libraries"].items()
                if (lib["repo"] or "").endswith("-multivitamin")}
    errors, sources, pairs, ids = [], set(), set(), set()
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

    @cache
    def catalog_paths(key):
        if pages:
            manifest = json.loads((pages / catalogs[key].split("/")[-1] / "manifest.json").read_text())
            return {(f["folder"], ex["folder"]): ex["title"]
                    for f in manifest["features"] for ex in f["examples"]}
        return {tuple(path.split("/")[1:3]): None for path in tree(catalogs[key], "main", local)
                if path.startswith("features/") and path.endswith("/lesson.json") and path.count("/") == 3}

    for item in recipes:
        name = item["id"]
        if name in ids or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            errors.append(f"{name}: invalid or duplicate ID")
        if not item["title"].strip() or not item["contract"].strip():
            errors.append(f"{name}: empty title or contract")
        ids.add(name)
        if "guide" in item and item["guide"] not in guides:
            errors.append(f"{name}: missing guide")
        group = {ex["catalog"] for ex in item["examples"]}
        if len(group) < 2:
            errors.append(f"{name}: needs at least two catalogs")
        pairs.update(combinations(sorted(group), 2))
        seen = set()
        for ex in item["examples"]:
            key = ex["catalog"]
            where = ex["feature"], ex["example"]
            target = key, *where
            if key not in catalogs or where not in catalog_paths(key) or target in seen:
                errors.append(f"{name}: missing or repeated example {'/'.join(target)}")
            elif not ex["task"].strip() or not ex["title"].strip():
                errors.append(f"{name}: empty title or task for {'/'.join(target)}")
            elif pages and ex["title"] != catalog_paths(key)[where]:
                errors.append(f"{name}: title differs from {'/'.join(target)}")
            seen.add(target)
    for pair in sorted(set(combinations(sorted(catalogs), 2)) - pairs):
        errors.append(f"No combination for {' and '.join(pair)}")
    print(f"{len(sources)} unique sources, {len(recipes)} combinations, {len(pairs)} pairs, {len(errors)} errors")
    for error in errors:
        print(error, file=sys.stderr)
    return bool(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="Folder of up-to-date main checkouts instead of GitHub")
    parser.add_argument("--pages", type=Path, help="Validate reader links using generated site directories")
    args = parser.parse_args()
    sys.exit(check(args.local, args.pages))
