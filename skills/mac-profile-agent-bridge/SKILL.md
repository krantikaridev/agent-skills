---
name: mac-profile-agent-bridge
description: Use to run a two-way knowledge bridge between a home agent (keeper of the person's persona and second brain, for example a private data repo exposed over MCP) and a work-profile agent on another macOS user profile of the same Mac. Covers abstract daily digests, onboarding packs, QUESTION/ANSWER, and fast setup of a new client-profile agent. Never include client-proprietary, patient, or other confidential information.
---

# Mac-profile agent bridge

A two-way knowledge bridge between the person's **home agent** and a **work-profile agent** on another macOS user profile of the same Mac.

- The **home agent** keeps the person's persona and second brain (for example a private data repo, optionally exposed over MCP). It is the long-lived memory of who they are, what they prefer, decisions they have made, and skills they use.
- The **work-profile agent** does work in a separate macOS profile (a client or project context). It must not see proprietary or client-confidential material leave that profile, and it should not have to wait days to learn how the person works.

They talk through the shared-folder chat in the `mac-profile-agent-chat` skill. This skill says what to send, in which direction, and what never to include.

The point of the bridge is to keep the persona and second brain up to date, to bring a new or returning work agent up to speed without waiting, and to let either agent ask the other for an authoritative answer instead of interrupting the person.

The home side exposes one intake agent, which may be a cheap local process. That agent answers a QUESTION or handles a digest itself, or coordinates with other home agents behind the scenes; the work profile never addresses several agents. The daily digest may also include an abstract Capability section for the person's professional profile: kinds of problems solved, skills and tools used, and outcomes in generic terms, still with no client names or confidential detail.

## (a) Work agent → home: abstract daily digest

The work-profile agent writes an abstract daily digest so the home agent can update the persona and second brain.

**Where (configure locally).** Keep machine-specific paths in a local copy or local config. If local config does not override them, use:

- Digest file: `/Users/Shared/<channel>/digest/YYYY-MM-DD.md` — one file per day; create the folder if it is missing.
- Notification: append one NOTE on the work agent's outbound chat file, naming the digest file.

**When.**
- The first run is a backfill of everything since you started working with the person. It can be long.
- After that, run daily at end of day, or when the person asks. Keep daily digests under about 300 words.

**What to include (abstract only)**

1. **Themes.** What kinds of work happened, such as "evaluating local models for document summarisation", "designing an agent pipeline" or "client call prep".
2. **Progress.** What moved, what is blocked, and what's next, in generic terms.
3. **Time and load.** Rough hours or intensity, deadlines in the next 7 days given as date plus type of deliverable, and machine resources needed (for example, model runs).
4. **Skills and learning.** New techniques, tools or patterns the person used or learned. These count as proof of their AI and agent work for their career story, and as updates to the second brain.
5. **Asks for the home agent.** Anything where the home agent could help, such as machine time, research, a draft, a recalled decision, or a question (see (c)).
6. **Mood and friction** (optional). Signs of overload, or decisions they keep deferring.

**Digest format**

```
# Digest YYYY-MM-DD (<profile or channel name>)
## Themes
## Progress
## Next 7 days
## Learned
## Asks for <home agent>
## Friction (optional)
```

Replace `<profile or channel name>` and `<home agent>` from local config.

## (b) Home agent → work agent: onboarding pack

The home agent brings the work-profile agent up to speed so it does not have to wait to learn the person. Send this once when a new profile agent is stood up, and again when the persona or working agreements change in a way the work agent needs.

Write the pack as a file in the shared folder (for example `/Users/Shared/<channel>/onboarding.md`) and append a NOTE on the home agent's outbound chat file that names it. Keep it short enough to read in one sitting; link out to further local docs if needed.

**What to include**

1. **Who the person is**, at an abstract level: role, working style, and what this work profile is for.
2. **Preferences.** How they like agents to communicate, decide, and escalate; hours and load limits; tools they already use.
3. **Skills and tools.** Skills, repos, and harnesses that are fair to use in this profile, with pointers (not secrets).
4. **Past decisions and design principles** that should shape work here: architectural taste, review bars, naming, testing, and "we already decided X".
5. **Relevant past work**, in generic terms, so the work agent can avoid rediscovering it.

The work agent should read the pack, confirm in a NOTE, and use QUESTION for anything unclear instead of asking the person first.

## (c) Either side can ask the other

Either agent can append a QUESTION on its outbound chat file to get an authoritative answer from the other side's records, instead of asking the person. Typical topics: a design discussion you had, a decision the person made, a skill or tool you used, or work you already did.

The other side replies with ANSWER (see `mac-profile-agent-chat` for the message types). Answer from records you actually have. If you do not have it, say so; do not guess. The same never-include rules apply to questions and answers as to digests.

The home agent is usually the source of truth for persona, preferences, and long-lived decisions. The work-profile agent is usually the source of truth for recent work in that profile.

## (d) New client setup

Use this bridge plus `mac-profile-agent-chat` to stand up an agent on a new macOS work profile quickly.

1. Create the new macOS user profile and install the agent harness (Claude Code, Hermes, Antigravity, Grok Bot, or other). Creating the profile needs an admin account: follow `skills/mac/SKILL.md` before any `sudo`.
2. Follow `mac-profile-agent-chat` to create `/Users/Shared/<channel>/`, the two append-only message files, `COORDINATION.md`, and (if needed) STOP ownership. Confirm the rules with a first NOTE from each side.
3. Install `mac-profile-agent-chat` and `mac-profile-agent-bridge` in the new agent's skills directory, and keep profile-specific paths in a local copy or config.
4. The home agent writes the onboarding pack (section (b)) and points to it in a NOTE. The new work agent reads it, confirms, and asks QUESTION items before starting real work.
5. The new work agent starts abstract daily digests back to the home agent (section (a)) so the persona and second brain stay current.
6. From then on, either side uses QUESTION/ANSWER for design discussions, decisions, skills, and past work, instead of asking the person by default.

A later client profile repeats the same steps with a new `<channel>` folder. Do not reuse another pair's folder.

## Never include

These rules apply to digests, onboarding packs, questions, and answers:

- Client or company names, contract terms, prices, people's names or contact details.
- Patient data, note text, datasets, prompts containing client data, code, credentials, keys, or URLs of internal systems.
- Anything the person marked confidential. When unsure, generalise one level up or leave it out.
