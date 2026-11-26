---
name: mentor-digest
description: Use daily (and once as a first, longer backfill) to write an abstract work digest for the person's mentor or chief-of-staff agent, into a shared folder. Never include client-proprietary, patient, or other confidential information.
---

# Mentor digest

**Why.** A work-profile agent writes an abstract daily digest so the person's mentor or chief-of-staff agent (running in another profile or tool) can help with priorities, load, learning and career story without seeing anything confidential.

**Where (configure locally).** Keep machine-specific paths and recipient names in a local copy or local config, not in this skill. If local config does not override them, use these defaults:

- Digest file: `/Users/Shared/<channel>/digest/YYYY-MM-DD.md` — one file per day; create the folder if it is missing. Replace `<channel>` with the shared-folder name you use (for example, `work`).
- Notification: append one note to the outbound coordination file in that same shared folder, naming the digest file.

**When.**
- The first run is a backfill of everything since you started working with the person. It can be long.
- After that, run daily at end of day, or when the person asks. Keep daily digests under about 300 words.

## What to include (abstract only)

1. **Themes.** What kinds of work happened, such as "evaluating local models for document summarisation", "designing an agent pipeline" or "client call prep".
2. **Progress.** What moved, what is blocked, and what's next, in generic terms.
3. **Time and load.** Rough hours or intensity, deadlines in the next 7 days given as date plus type of deliverable, and machine resources needed (for example, model runs).
4. **Skills and learning.** New techniques, tools or patterns the person used or learned. These count as proof of their AI and agent work for their career story.
5. **Asks for the mentor.** Anything where the mentor or chief-of-staff agent could help, such as machine time, research, a draft or a decision they are stuck on.
6. **Mood and friction** (optional). Signs of overload, or decisions they keep deferring.

## Never include

- Client or company names, contract terms, prices, people's names or contact details.
- Patient data, note text, datasets, prompts containing client data, code, credentials, keys, or URLs of internal systems.
- Anything the person marked confidential. When unsure, generalise one level up or leave it out.

## Format

```
# Digest YYYY-MM-DD (<profile or channel name>)
## Themes
## Progress
## Next 7 days
## Learned
## Asks for <mentor>
## Friction (optional)
```

Replace `<profile or channel name>` and `<mentor>` from local config (for example, the work-profile name and "mentor").
