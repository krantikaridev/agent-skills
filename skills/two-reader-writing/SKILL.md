---
name: two-reader-writing
description: "Write issues, questions, pull-request descriptions and documents so two people can follow them: a domain expert who does not know the code, and an engineer who does not know the domain's rules. Use before creating or editing any issue, PR body, decision memo or report a person will read."
---

# Two-reader writing

Everything published is read by people. Assume two readers:
- **The domain reader** knows the field but not the repository, its names or software terms.
- **The technical reader** knows software but not the field's rules or abbreviations.

Both must be able to answer or act without asking what a word means. The rules follow the US federal plain-language guidelines (plainlanguage.gov): reader first, main point first, short sentences, common words, active voice.

## Rules

1. **Lead with what you need.** First line: the decision, answer or action wanted, and from whom.
2. **Context before the question.** A short background: what the system does at this point, what it does today, and why the question matters in the reader's terms (money, risk, time).
3. **Expand every abbreviation on first use.**
4. **Never use an internal name alone.** Say it in plain words and link the file with a full URL. Version labels go in a technical reference section at the end.
5. **Link sources to the exact place.** Section numbers and document links. Quote the key sentence when short. Never invent a URL; mark unverified links.
6. **One question per numbered item,** each with the options, what the system does today, and what changes with each answer.
7. **Say who answers.** Name the domain owner and the technical owner in `<owners>`.
8. **Write short.** Sentences under about 25 words, one idea per paragraph, tables only for real comparisons, no filler or hype.
9. **Use a made-up example.** A one-line invented excerpt makes a question concrete. Never real personal data.
10. **Reread as each reader** before posting. Fix every word either would stop at.

## Issue metadata

Set all of these on the create call, before any comment:

- Issue type, when the tracker has them: Epic, Story, Question, Research, Task or Bug
- Milestone: the one that cannot close while this issue is open
- Assignee
- Labels: the matching `type:*`, and a `needs:*` label when a person must decide
- Formal links: blocked-by, sub-issue and relates-to, through the tracker API

A `#n` mention in the body does not create a link. Every file path is a full URL.

## Templates

### Question
```
Title: Q<n>: <plain question, no internal names>

**Needs:** <who> to decide <what>. <Why it matters, one sentence.>

## Background
## Questions
1. <Question>
   - Options: <a> / <b>
   - Today the system does: <...>
## What happens with the answer
## References
<details><summary>Technical reference</summary></details>
```

### Sub-issue or epic
What the user gets (one sentence), acceptance criteria in plain words, out of scope, then a technical section. A sub-issue is one unit of work under an epic. Create it with the sub-issue link. The label `type:story` is the alias for that issue type.

### Long document
Open with "What we need from reviewers", then a "Terms used" table, then the body.

### Pull request
What changed and why (two sentences); how it was verified (exact commands and results); what a reviewer should look at; details.
