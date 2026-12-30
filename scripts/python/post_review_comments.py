#!/usr/bin/env python3
"""Interactively post the sections of a review file to a GitHub PR.

The file is split into sections by lines made only of dashes. A section is posted
only if it starts with one of these headers (everything else is skipped):

    ## Review: request changes   -> gh pr review --request-changes
    ## Review: approve           -> gh pr review --approve
    ## Review: comment           -> gh pr review --comment
    ## Comment: <any title>      -> gh pr comment

Example:
    post_review_comments.py pr-685.md 685 --repo github.infra.cloudera.com/CDH/CDE
"""
import argparse
import os
import re
import subprocess
import sys

SEPARATOR = re.compile(r"^-{5,}\s*$", re.MULTILINE)
HEADER = re.compile(r"^## (Review|Comment):\s*(.*)$")
REVIEW_FLAGS = {"request changes": "--request-changes", "approve": "--approve", "comment": "--comment"}


def parse_sections(text):
    """Yield (gh_args, title, body) for each postable section."""
    for section in SEPARATOR.split(text):
        lines = section.strip().splitlines()
        match = HEADER.match(lines[0]) if lines else None
        if not match:
            continue
        kind, title = match.groups()
        body = "\n".join(lines[1:]).strip()
        if kind == "Comment":
            yield ["comment"], f"Comment: {title}", body
        elif title.lower() in REVIEW_FLAGS:
            yield ["review", REVIEW_FLAGS[title.lower()]], f"Review: {title}", body
        else:
            print(f"SKIP: unknown review type '{title}', expected one of {list(REVIEW_FLAGS)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", help="review markdown file")
    parser.add_argument("pr", help="PR number")
    parser.add_argument("--repo", required=True, help="[HOST/]OWNER/REPO")
    args = parser.parse_args()

    env = os.environ.copy()
    if args.repo.count("/") == 2:  # HOST/OWNER/REPO: gh needs GH_HOST for enterprise hosts
        env["GH_HOST"] = args.repo.split("/")[0]

    with open(args.file) as f:
        sections = list(parse_sections(f.read()))
    if not sections:
        sys.exit(f"ERROR: no '## Review:' or '## Comment:' sections found in {args.file}")

    for i, (gh_args, title, body) in enumerate(sections, 1):
        print(f"\n===== [{i}/{len(sections)}] {title} =====\n\n{body}\n")
        if input(f"Post this to PR #{args.pr}? [y/N] ").strip().lower() != "y":
            print("SKIP")
            continue
        cmd = ["gh", "pr", gh_args[0], args.pr, "--repo", args.repo, *gh_args[1:], "--body-file", "-"]
        result = subprocess.run(cmd, input=body, text=True, env=env)
        print("OK" if result.returncode == 0 else f"ERROR: gh exited with {result.returncode}")


if __name__ == "__main__":
    main()
