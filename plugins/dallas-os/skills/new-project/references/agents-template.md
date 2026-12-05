# AGENTS.md template

Copy into the new repo as `AGENTS.md`, and make `CLAUDE.md` one line: `@AGENTS.md`. Delete any section that does not apply. Replace every `<…>`.

```markdown
# Working in <project>

<One line: what this is and who it is for.>

## Commands

pnpm dev          # <what it starts, which port>
pnpm lint         # Ultracite
pnpm typecheck
pnpm build
pnpm test         # Vitest
pnpm test:e2e     # Playwright

Gates, every time before saying done: lint, typecheck, build.

## Stack

- <Next.js | Vite + React>, TypeScript, pnpm, Node 22
- <Sanity | Neon + Drizzle | none>
- Deployed on Vercel: <project name>, <production URL>

## Where things live

- Tests: <`_tests/` mirroring the source tree | `tests/` for e2e>
- Env keys: `.env.example` (values in Vercel and `.env.local`, never in git)

## Things that have broken here

<Add one entry each time something breaks in a way the code does not make obvious.>

## Design

Load the `design` skill for any UI work. Design system: <Optics | project tokens in …>.
```
