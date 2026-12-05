---
name: learn-tool
description: Captures what stuck after Dallas tries a new tool, library, app, model, or service. Claude asks three short questions and saves a learning note in Almanac Desk. Use when Dallas says "I just tried…", "first time using…", "save what I learned", "learning note", or at the end of a session where he set up or tested something new for the first time.
user-invocable: true
argument-hint: "[tool name]"
---

# Write down what stuck

When Dallas has just tried something new, close the loop while it is fresh. Keep it under two minutes.

1. **Name the tool.** Use the argument, or the new tool from this session. If there were several, ask which one.
2. **Ask three questions,** one message, numbered. Offer a draft answer for each from what you saw in the session, so he can just say "yes":
   1. What is it for, in one line?
   2. What surprised you (good or bad)?
   3. Would you use it again? When, and instead of what?
3. **Save the note** to `~/.almanac-desk/assistant/memory/notes/learning/<tool-kebab-name>.md`. If it exists, add a new dated section at the top instead of overwriting.

   ```markdown
   # <Tool name>

   ## <YYYY-MM-DD>

   - **For:** <answer 1>
   - **Surprised me:** <answer 2>
   - **Use again:** <answer 3>
   - **Links:** <docs, repo, the project where it was tried>
   ```

   Run `date +%F` for the date. Link the project where it was tried as `[[projects/<Name>]]` if that note exists.
4. **Offer one more step,** one line, no pressure: add it to the Learning area of the Personal Skills canvas (`memory/canvases/Personal Skills.canvas`), or, if the answer to 3 was "yes", add a rule to the matching skill (for design tools, `/design add`).

Do not ask the questions again for a tool that already has a note from the last 7 days. Never record client-confidential details in a learning note.
