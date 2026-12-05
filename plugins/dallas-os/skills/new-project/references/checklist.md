# New project checklist: what Dallas's repos have in common

Seen in addison-photos, justice-website, austin-leads-platform, framer-components (Dec 2026).

## Stack by kind of project

| Kind | Stack | Seen in |
|---|---|---|
| Public site with content | Next.js + Sanity + PostHog, Playwright e2e | justice-website, austin-leads-platform |
| App with data | Vite + React + Neon (`@neondatabase/serverless`) + Drizzle, Vercel functions in `api/` | addison-photos |
| Site with data | Next.js + Drizzle + Tailwind + Vitest + Playwright | austin-leads-platform |
| Framer components | React + Vite + Cosmos, oxlint/oxfmt | framer-components (see the `framer-components-workflow` skill) |
| RoleModel partner app | Rails + Webpack (follow the repo) | a RoleModel partner repo |

## Every repo has

- `AGENTS.md` with the real rules; `CLAUDE.md` is `@AGENTS.md` (justice-website) or holds project facts (austin-leads-platform: product facts, brand colors, fonts, voice).
- Ultracite: `"lint": "ultracite check"`, `pnpm dlx ultracite fix`. Newer repos use the oxlint + oxfmt engine (`oxlint.config.ts`, `oxfmt.config.ts`); addison-photos still uses Biome (`biome.jsonc`).
- `.env.example`, `.vercel/` (linked project), `.github/workflows/ci.yml`.
- pnpm, Node 22 in CI, `pnpm install --frozen-lockfile`.
- PostHog (`posthog-js`, `instrumentation-client.ts` in Next).

## Gates (run all before saying done)

- `pnpm lint` (Ultracite; addison-photos also runs tsc in lint)
- `pnpm typecheck` (`tsc --noEmit`; Next: `next typegen && tsc --noEmit`)
- `pnpm build`
- `pnpm test` (Vitest) and `pnpm test:e2e` (Playwright) where they exist

## Things that broke before (write the matching rule into AGENTS.md)

- **Tests in one place.** addison-photos keeps every test in `_tests/`, mirroring the source tree; `vitest.config.ts` only looks there, so a test anywhere else silently never runs.
- **Shared dev and prod database.** On Neon, Development and Production can be the same instance. Add a `db:info` script and say it in AGENTS.md before anyone runs a destructive query.
- **Migrate before deploy** when code reads a new column.
- **Exact site keys.** A typo in an env key can fall through to defaults and look like a styling bug.
- **Next.js version notes.** `next dev` writes a Next.js agent-rules block into AGENTS.md. Commit it with your work.

## Optional, ask first

- `codegraph init`: adds `.codegraph/` (addison-photos, austin-leads-platform have it).
- `/vault-setup`: adds `.rm-vault/` with board, instructions, sessions, skills (addison-photos, justice-website, austin-leads-platform, framer-components, almanac-widget).
