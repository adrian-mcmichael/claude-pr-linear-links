# pr-linear-links

A Claude Code mod for the Claude desktop app. Right-click any GitHub pull request link in a conversation and you get three extra menu rows:

- **Open in Linear review**: opens the PR's [Linear](https://linear.app) review page, `https://linear.review/<owner>/<repo>/pull/<number>`.
- **Copy Linear review link**: puts that link on your clipboard.
- **Copy Slack review post**: puts a one-line review request on your clipboard, like `:raccoon: [ABC-123] Title of the PR [linear]`, with the title linked to the GitHub PR and `linear` linked to the Linear review page. It goes on the clipboard as rich text, so the links survive pasting into Slack.

The ticket ID in the post comes from the PR title, then its description, then its branch name (`…/abc-123-…`). Each post gets a random animal emoji.

## Requirements

- macOS (the Slack post uses `osascript` to write rich text to the clipboard).
- The [GitHub CLI](https://cli.github.com), signed in (`gh auth login`), for the Slack post's PR title.
- Python 3.

Opening and copying the Linear link need neither.

## Install

At the prompt of a terminal Claude Code session:

```
/plugin install pr-linear-links --marketplace adrian-mcmichael/claude-pr-linear-links
```

Answer `y` to add the marketplace, then pick a scope.

From a shell:

```bash
claude plugin install pr-linear-links --marketplace adrian-mcmichael/claude-pr-linear-links
```

In the desktop app, where `/plugin` does not run: click + next to the prompt box, then Plugins, Add marketplace with `adrian-mcmichael/claude-pr-linear-links`, then Add plugin.

The right-click menu is a desktop app feature, so the rows only show there.

## The script on its own

`scripts/review_post.py` also works from a shell:

```bash
python3 scripts/review_post.py 123 124 --repo owner/name --print
python3 scripts/review_post.py https://github.com/owner/name/pull/123 --cc "Sam"
```
