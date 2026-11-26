import type { Register } from 'claude-code'

// A GitHub pull request link, with any trailing path (/files, /commits) or anchor.
const PR = /^https:\/\/github\.com\/([^/]+\/[^/]+)\/pull\/(\d+)(?:[/?#].*)?$/

// The bundled script puts the post on the clipboard as HTML, RTF and plain text, so
// Slack keeps the links. It needs gh and osascript.
const POST_SCRIPT = 'exec python3 "$CLAUDE_PLUGIN_ROOT/scripts/review_post.py" "$@"'

// The desktop app's PATH may not include Homebrew, where gh lives.
const PATH = '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin'

export const linearReviewUrl = (repo: string, number: string) =>
  `https://linear.review/${repo}/pull/${number}`

export const register: Register = on => {
  on('ui.render', { component: 'ContextMenu' }, ($, e, next) => {
    const [, repo, number] = PR.exec(e.props.link?.href ?? '') ?? []
    if (repo === undefined || number === undefined) {
      return next(e)
    }

    const { Box, Button, Link, Text } = $.ui.resolve(e)
    const linear = linearReviewUrl(repo, number)

    const copyLink = async () => {
      const copied = await $.ui.copy({ text: linear, surface: e.surface })
      $.ui.toast(copied.isCopied ? 'Copied the Linear review link' : `Couldn't copy: ${copied.reason}`)
    }

    const copyPost = async () => {
      try {
        const { exitCode, stderr } = await $.process.run(
          ['/bin/sh', '-c', POST_SCRIPT, 'sh', number, '--repo', repo],
          { env: { ...(await $.process.hookEnv()), PATH }, timeoutMs: 20_000 },
        )
        $.ui.toast(
          exitCode === 0
            ? `Copied the Slack post for ${repo}#${number}`
            : `Couldn't build the Slack post: ${stderr.trim().split('\n').pop() ?? 'unknown error'}`,
        )
      } catch (err) {
        $.ui.toast(`Couldn't build the Slack post: ${String(err)}`)
      }
    }

    return (
      <Box flexDirection="column">
        <Link href={linear}>Open in Linear review</Link>
        <Button key="copy-linear" onPress={copyLink}>
          Copy Linear review link
        </Button>
        <Button key="copy-slack" onPress={copyPost}>
          Copy Slack review post <Text dimColor>Title, PR link and [linear]</Text>
        </Button>
      </Box>
    )
  })
}
