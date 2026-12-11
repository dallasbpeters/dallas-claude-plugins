---
name: almanac-desk
description: Use the Almanac Desk connector for Dallas's tasks, Highlight, Inbox, Waiting On items, and notes (daily notes, meetings, people, projects). Use when he asks what's on his plate, to add or finish a task, to move a due date, or to look up or write down something in his notes.
---

# Almanac Desk

The `almanac-desk` connector is Dallas's Almanac Desk: **My Tasks** (his commitments) and his notes.

- Start with `today`: the Highlight, three things, what is due or overdue, and Inbox and Waiting On counts.
- `list_tasks` views: `open`, `today`, `inbox`, `waiting`, `done`, `all`. Add `query` to filter.
- Name tasks by title to Dallas. Ids (8 characters) are for tool calls.
- New asks with no clear date go to the Inbox (`add_task` with `inbox: true`). Something another
  person owes him is `waiting_on`, with `due` as the follow-up day.
- Notes: `search_notes`, then `read_note`. `append_to_note` with no path adds to today's daily note.
  Never rewrite a note; only add to it.
- Changes happen on his Mac through Almanac Desk, usually within 15 seconds. If a tool says the
  change is queued, tell him it will happen when Almanac Desk is next open. Do not retry it.
- Reads come from the Mac's last snapshot; each answer says how old it is.
