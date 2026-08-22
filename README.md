# Claude Everyday Skills

A small, curated marketplace of general-purpose [Claude Code](https://claude.com/claude-code) skills that are useful in everyday life — no coding background required. Install once and Claude picks the right one automatically when you ask.

## What's inside

| Skill | What it does | Try saying |
|-------|--------------|------------|
| **humanizer** | Rewrites text so it sounds like a person wrote it, not AI. Strips the tells (em dashes, "delve", rule-of-three, etc.). | "humanize this email" |
| **grill-me** | Interviews you about a plan or decision until it's airtight, a full round of questions at a time. | "grill me on this idea" |
| **learn** | Your personal tutor. Builds a structured course on any topic, with quizzes that make it stick. Has a fast "cram" mode for exams. | "teach me how to use Excel pivot tables" |
| **spec-developer-v2** | Turns a vague idea into a clear, written plan by asking sharp questions. | "help me spec out this idea" |
| **caveman** | A brief, compressed reply mode that saves time and tokens. | "use caveman mode" |
| **recipe-goat** | Finds the best version of any recipe across trusted cooking sites. | "find me a good lasagna recipe" |
| **espn** | Live sports scores, schedules, and standings across the major leagues. | "what's the score of the Lakers game" |

## How to install

In Claude Code, run these two commands:

```
/plugin marketplace add RyanCollinsAI/claude-everyday-skills
/plugin install everyday-skills@claude-everyday-skills
```

Then restart Claude Code (or start a new chat) and the skills are live. You don't run them by name — just talk normally and Claude will use the right skill.

## Notes

- **recipe-goat** and **espn** install a small helper program the first time you use them. Claude will do this for you automatically — just say yes if it asks. (Claude Code already includes the tools it needs.)
- Everything else works instantly with nothing to install.

## Credits

- `humanizer` is based on Wikipedia's "Signs of AI writing" guide.
- `recipe-goat` (Recipe Goat) and `espn` are [Printing Press](https://github.com/mvanhorn/printing-press-library) CLIs by Matt Van Horn and Trevin Chow, redistributed here under their original Apache-2.0 license. A full copy of that license sits in each of those two skill folders, and the `author` and `license` fields stay in each `SKILL.md`.
- `grill-me`, `spec-developer-v2`, `caveman`, and `learn` are bundled under the MIT license (see `LICENSE`).
