#!/usr/bin/env python3
"""Put a review-request post for one or more PRs on the macOS clipboard.

Each PR becomes one line:

    :raccoon: [ABC-123] Title of the PR [linear]

with the title linked to the GitHub PR and "linear" linked to linear.review. The
clipboard gets HTML (what Slack's message box pastes), RTF and plain text, so the
links survive the paste.

Usage:
    review_post.py 123 [124 ...] --repo owner/name [--emoji raccoon]
                   [--cc "Rob"] [--print]

Needs `gh` (authenticated) and `osascript`, so run it outside the Claude Code sandbox.
"""

import argparse
import html
import json
import random
import re
import subprocess
import sys

# Bigger PR, bigger animal. Each rung is (most lines changed, emojis to pick from),
# where lines changed is additions plus deletions. The last rung has no limit.
SIZE_LADDER = [
    (20, ["ant"]),
    (80, ["mouse", "mouse2", "rat", "chipmunk"]),
    (200, ["rabbit2", "duck", "hedgehog"]),
    (400, ["cat", "cat2", "raccoon", "monkey"]),
    (800, ["dog", "dog2", "pig", "pig2"]),
    (1500, ["horse", "cow", "llama"]),
    (3000, ["elephant"]),
    (None, ["whale2"]),
]


def emoji_for(lines_changed):
    for limit, emojis in SIZE_LADDER:
        if limit is None or lines_changed <= limit:
            return random.choice(emojis)

TICKET = re.compile(r"\b([A-Z]{2,6}-\d+)\b")
BRANCH_TICKET = re.compile(r"(?:^|/)([a-z]{2,6})-(\d+)(?:-|$)")


def pr_info(repo, number):
    out = subprocess.run(
        ["gh", "pr", "view", str(number), "--repo", repo,
         "--json", "number,title,url,body,headRefName,additions,deletions"],
        check=True, capture_output=True, text=True,
    ).stdout
    return json.loads(out)


# A Linear issue link, or a "Linear: ABC-123" line, in the PR description.
LINEAR_ISSUE_URL = re.compile(r"linear\.app/[^/\s]+/issue/([A-Za-z]{2,6}-\d+)")
LINEAR_LINE = re.compile(r"^\s*(?:[-*]\s*)?\**Linear\**\s*:\s*\[?([A-Z]{2,6}-\d+)", re.MULTILINE)


def ticket_for(pr):
    """The ticket ID, from the strongest signal first.

    The title, then a Linear issue link or a "Linear: ABC-123" line in the
    description, then the branch name. Any other ID-shaped text in the description
    is ignored, because descriptions often quote example or related IDs.
    """
    m = TICKET.search(pr["title"])
    if m:
        return m.group(1)
    body = pr.get("body") or ""
    for pattern in (LINEAR_ISSUE_URL, LINEAR_LINE):
        m = pattern.search(body)
        if m:
            return m.group(1).upper()
    m = BRANCH_TICKET.search(pr.get("headRefName") or "")
    if m:
        return f"{m.group(1).upper()}-{m.group(2)}"
    return None


def label_for(pr):
    title = pr["title"]
    ticket = ticket_for(pr)
    if ticket and ticket not in title:
        return f"[{ticket}] {title}"
    return title


def rtf_escape(text):
    out = []
    for ch in text:
        if ch in "\\{}":
            out.append("\\" + ch)
        elif ord(ch) > 127:
            out.append("\\u%d?" % (ord(ch) if ord(ch) < 32768 else ord(ch) - 65536))
        else:
            out.append(ch)
    return "".join(out)


def build(repo, numbers, emoji, cc):
    owner_repo = repo
    html_lines, rtf_lines, plain_lines = [], [], []
    for number in numbers:
        pr = pr_info(repo, number)
        label = label_for(pr)
        gh_url = pr["url"]
        linear_url = f"https://linear.review/{owner_repo}/pull/{pr['number']}"
        e = emoji or emoji_for(pr.get("additions", 0) + pr.get("deletions", 0))
        cc_text = f" (cc: {cc})" if cc else ""

        html_lines.append(
            f':{e}: <a href="{html.escape(gh_url)}">{html.escape(label)}</a> '
            f'[<a href="{html.escape(linear_url)}">linear</a>]{html.escape(cc_text)}'
        )
        rtf_lines.append(
            f':{e}: {{\\field{{\\*\\fldinst{{HYPERLINK "{gh_url}"}}}}{{\\fldrslt {rtf_escape(label)}}}}} '
            f'[{{\\field{{\\*\\fldinst{{HYPERLINK "{linear_url}"}}}}{{\\fldrslt linear}}}}]{rtf_escape(cc_text)}'
        )
        plain_lines.append(f":{e}: {label} {gh_url} [linear {linear_url}]{cc_text}")

    page = '<meta charset="utf-8">' + "<br>".join(html_lines)
    rtf = "{\\rtf1\\ansi\\deff0{\\fonttbl{\\f0 Helvetica;}}\\f0 " + "\\line ".join(rtf_lines) + "}"
    plain = "\n".join(plain_lines)
    return page, rtf, plain


def set_clipboard(page, rtf, plain):
    hex_html = page.encode("utf-8").hex()
    hex_rtf = rtf.encode("utf-8").hex()
    plain_as = plain.replace("\\", "\\\\").replace('"', '\\"')
    script = (
        f'set the clipboard to {{«class HTML»:«data HTML{hex_html}», '
        f'«class RTF »:«data RTF {hex_rtf}», string:"{plain_as}"}}'
    )
    subprocess.run(["osascript", "-e", script], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prs", nargs="+", help="PR numbers or GitHub PR URLs")
    p.add_argument("--repo", help="owner/name; not needed when a PR URL is passed")
    p.add_argument("--emoji", help="emoji name without colons; picked from the PR's size if omitted")
    p.add_argument("--cc", help='names to add as "(cc: ...)" text')
    p.add_argument("--print", action="store_true", help="print the plain text too")
    args = p.parse_args()

    numbers, repo = [], args.repo
    for ref in args.prs:
        m = re.search(r"github\.com/([^/]+/[^/]+)/pull/(\d+)", ref)
        if m:
            repo, ref = m.group(1), m.group(2)
        numbers.append(int(ref.lstrip("#")))
    if not repo:
        p.error("--repo owner/name is required unless you pass PR URLs")

    page, rtf, plain = build(repo, numbers, args.emoji, args.cc)
    set_clipboard(page, rtf, plain)
    print(plain if args.print else f"Copied {len(numbers)} post line(s) to the clipboard.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as err:
        sys.exit(f"failed: {' '.join(err.cmd[:3])}…: {err.stderr or err}")
