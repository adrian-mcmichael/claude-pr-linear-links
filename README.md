# pr-linear-links

A Claude Code mod for the Claude desktop app. Right-click any GitHub pull request link in a conversation and you get three extra menu rows:

- **Open in Linear review**: opens the PR's [Linear](https://linear.app) review page, `https://linear.review/<owner>/<repo>/pull/<number>`.
- **Copy Linear review link**: puts that link on your clipboard.
- **Copy Slack review post**: puts a one-line review request on your clipboard, like `:raccoon: [ABC-123] Title of the PR [linear]`, with the title linked to the GitHub PR and `linear` linked to the Linear review page. It goes on the clipboard as rich text, so the links survive pasting into Slack.

The ticket ID in the post comes from the PR title, then a Linear issue link or a `Linear: ABC-123` line in its description, then its branch name (`…/abc-123-…`). Other ID-shaped text in the description is ignored. The emoji shows the PR's size: the more lines it changes (additions plus deletions), the bigger the animal.

| Lines changed | Emoji |
| --- | --- |
| up to 20 | 🐜 `ant` |
| up to 80 | 🐭 `mouse`, `mouse2`, `rat`, `chipmunk` |
| up to 200 | 🐇 `rabbit2`, `duck`, `hedgehog` |
| up to 400 | 🐈 `cat`, `cat2`, `raccoon`, `monkey` |
| up to 800 | 🐶 `dog`, `dog2`, `pig`, `pig2` |
| up to 1,500 | 🐴 `horse`, `cow`, `llama` |
| up to 3,000 | 🐘 `elephant` |
| more | 🐋 `whale2` |

Where a size has several animals, one is picked at random. Pass `--emoji` to the script to choose one yourself.

## Requirements

- macOS (the Slack post uses `osascript` to write rich text to the clipboard).
- The [GitHub CLI](https://cli.github.com), signed in (`gh auth login`), for the Slack post's PR title.
- Python 3.

Opening and copying the Linear link need neither.

## Install

The right-click menu is a Claude desktop app feature, so the rows only show there. You can install from the app or from a terminal; either way the plugin is installed for your user.

### In the Claude desktop app

1. Open **Settings**, then **Customize**, then the **Plugins** tab. (Typing the `/plugin install` line below into the desktop app opens this page too.)
2. Click **+ Add** at the top right and choose **Add marketplace**.
3. Enter `adrian-mcmichael/claude-pr-linear-links` and add it.
4. Search for `pr-linear-links` and add the plugin.

Sessions you start after that get the menu rows. A session that was already open may need restarting.

### In a terminal

At the prompt of a Claude Code session:

```
/plugin install pr-linear-links --marketplace adrian-mcmichael/claude-pr-linear-links
```

Answer `y` to add the marketplace, then pick a scope.

Or from a shell:

```bash
claude plugin install pr-linear-links --marketplace adrian-mcmichael/claude-pr-linear-links
```

## The script on its own

`scripts/review_post.py` also works from a shell:

```bash
python3 scripts/review_post.py 123 124 --repo owner/name --print
python3 scripts/review_post.py https://github.com/owner/name/pull/123 --cc "Sam"
```
