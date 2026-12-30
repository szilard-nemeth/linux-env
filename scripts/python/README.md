# post_review_comments.py

Interactively posts the sections of a review file to a GitHub PR. The file is split into sections by lines made only of dashes, and only sections starting with one of these headers are posted:

| Header | Posted with |
| --- | --- |
| `## Review: request changes` | `gh pr review --request-changes` |
| `## Review: approve` | `gh pr review --approve` |
| `## Review: comment` | `gh pr review --comment` |
| `## Comment: <any title>` | `gh pr comment` |

For each section it prints the body and asks `Post this to PR #<n>? [y/N]`. Only `y` posts; anything else, including a bare Enter, skips the section.

Shell wrapper (in `scripts/git.sh`), with `--repo github.infra.cloudera.com/CDH/CDE` baked in: `gh-pr-post-review-comments`.

## Post a review file

```
gh-pr-post-review-comments ~/development/my-repos/knowledge-base-private/cloudera/tasks/cde/DEX-25463-dec2026/DEX-22541/pr-685.md 685
```

## Post to a different repo

A later `--repo` overrides the baked-in one:

```
gh-pr-post-review-comments review-50.md 50 --repo github.infra.cloudera.com/CDE/spark-runtime-extensions
```

## Test without posting

Answer `n` to every prompt: every section is printed, nothing is posted.

```
yes n | gh-pr-post-review-comments ~/development/my-repos/knowledge-base-private/cloudera/tasks/cde/DEX-25463-dec2026/DEX-22541/pr-685.md 685
```

If the function isn't found, the shell predates it; open a new shell or run:

```
source ~/development/my-repos/linux-env/scripts/git.sh
```
