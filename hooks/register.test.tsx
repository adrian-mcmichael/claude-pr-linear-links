import { expect, test } from 'claude-code/testing'

const MENU = {
  plugin: 'pr-linear-links',
  surface: 'desktop',
  component: 'ContextMenu',
} as const

test('a PR link gets the Linear review link and both copy rows', async $ => {
  const ui = await $.ui.mount({
    ...MENU,
    props: { link: { href: 'https://github.com/acme/app/pull/42' } },
  })

  const link = await ui.find({ type: 'Link' })
  expect(link?.props.href).toBe('https://linear.review/acme/app/pull/42')
  expect(await ui.find({ key: 'copy-linear' })).toBeDefined()
  expect(await ui.find({ key: 'copy-slack' })).toBeDefined()
  await ui.unmount()
})

test('a PR link with a trailing path still maps to the PR', async $ => {
  const ui = await $.ui.mount({
    ...MENU,
    props: { link: { href: 'https://github.com/acme/app/pull/43/files#diff-1' } },
  })

  const link = await ui.find({ type: 'Link' })
  expect(link?.props.href).toBe('https://linear.review/acme/app/pull/43')
  await ui.unmount()
})

test('other links get no rows', async $ => {
  const ui = await $.ui.mount({
    ...MENU,
    props: { link: { href: 'https://github.com/acme/app/issues/7' } },
  })

  expect(await ui.find({ type: 'Link' })).toBeUndefined()
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})
