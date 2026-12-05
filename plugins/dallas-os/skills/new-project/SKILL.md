---
name: new-project
description: Dallas's standard way to start a new code project, distilled from his own repos (addison-photos, justice-website, austin-leads-platform, framer-components). Use when Dallas says "new project", "start a repo", "scaffold", "set up a site/app", "spin up", or when a repo has no AGENTS.md, no lint/test gates, or no CI yet.
user-invocable: true
argument-hint: "[project name] [next|vite|rails]"
---

# Start a new project Dallas's way

Work through the checklist in order. Ask only where it says ask. Detail and the AGENTS.md template are in [references/checklist.md](references/checklist.md) and [references/agents-template.md](references/agents-template.md).

1. **Ask what it is.** A public site with content, an app with data, a Framer component library, or RoleModel work. That picks the stack (see the table in the checklist). RoleModel work follows the partner's or RoleModel's stack (often Rails), not this list.
2. **Repo.** `~/Development/<name>`, kebab-case. `git init`, branch `main`, push to GitHub. pnpm with Node 22.
3. **Stack.** TypeScript always. Next.js for sites, Vite + React for apps and tools. Add only what the project needs: Sanity (content), Neon + Drizzle (data), Tailwind, PostHog.
4. **Instructions.** Write `AGENTS.md` from the template, and a `CLAUDE.md` that holds only `@AGENTS.md`. Put real facts in it: commands, what has broken before, where tests live. Fill it in as the project learns.
5. **Gates.** Ultracite for lint and format (`pnpm dlx ultracite init`). Scripts: `lint`, `typecheck`, `build`, `test` (Vitest), `test:e2e` (Playwright) when there is UI to click through. Add `.env.example` with every key, never values.
6. **CI.** A GitHub Actions `ci.yml` that runs install (frozen lockfile), lint, typecheck, build, and e2e on push to `main` and on pull requests.
7. **Deploy.** Link to Vercel (`vercel link`). Add env vars for Production. If there is a database, note in AGENTS.md whether Development and Production share it.
8. **Design.** Load the `design` skill before the first screen. Use the project's design system (Optics for RoleModel) or set up tokens first.
9. **Ask first:** `codegraph init` (indexing is Dallas's call) and `/vault-setup` for a RoleModel Vault board (`.rm-vault/`).
10. **Done when** `pnpm lint && pnpm typecheck && pnpm build` pass locally and CI is green on the first push. Then tell Dallas the repo path, the Vercel URL, and what is still open.
