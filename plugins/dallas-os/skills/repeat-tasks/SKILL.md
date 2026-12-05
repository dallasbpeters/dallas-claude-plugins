---
name: repeat-tasks
description: Dallas's list of tasks he does every week or more, with which ones are automated and what to automate next. Use when Dallas does one of those tasks by hand (Ramp receipts, PR review fixes, a LinkedIn post, a 1-on-1 agenda, meeting prep, a status update, inbox clean-up, Harvest time), when he asks "what should I automate", "what do I keep doing by hand", or when planning the Almanac task agents.
user-invocable: true
argument-hint: "[list · add <task> · offer]"
---

# Weekly repeat tasks

`~/.almanac-desk/assistant/system/weekly_repeats.md` (private: it names people and projects). It was built from My Tasks history (557 tasks, Sep to Dec 2026), the daily notes, and `~/.almanac-desk/schedules.json`.

## Commands

- **`list`** (or no argument): show the table as it is.
- **`add <task>`:** add a row. Ask how often, how it is done now, and what would automate it.
- **`offer`:** pick the top row that is still "no" and propose the smallest automation for it.

## While working

When Dallas does a task from the list by hand, finish the task first. Then offer the automation from its "Next step" column in one line. Offer once per session, never as a lecture. If he says no, write "declined <date>" in that row's Next step, so you do not offer it again.

Rows marked **agent** are candidates for the Almanac task agent runner (plan: `~/.almanac-desk/assistant/memory/notes/almanac-task-agents.md`). An agent drafts or prepares a branch. Dallas reviews. Nothing is sent, posted, merged, or paid by an agent.

Keep the list current: when a new task shows up three weeks in a row in My Tasks or the daily notes, add it. When an automation ships, change the row to its name.
