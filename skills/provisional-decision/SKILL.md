---
name: provisional-decision
description: "When a question blocks work and the person who owns the decision is away, decide provisionally in the open, record the reasoning on the question, label it, keep it open, and continue. Use instead of either stopping all work or deciding silently."
---

# Provisional decision

Stopping until someone answers wastes days. Deciding silently hides a choice that belongs to someone else. A provisional decision does neither.

## Steps

1. **Check it is really blocking.** The answer changes what you build next, and the repository and earlier decisions do not settle it.
2. **Make sure the question exists** as an issue written for both readers (two-reader-writing skill), assigned to its owner.
3. **Decide.** Pick the option that is cheapest to reverse and safest for the people affected. When options are equal, pick the one that matches what is written down today.
4. **Comment on the question:** "Provisional decision: <option>. Why: <one or two lines>. What changes if you answer differently: <files, tests, cases>." Add the label `decision:provisional`. Leave the issue open and assigned.
5. **Build it so it can flip.** Keep the choice in one place (a rule table, a config value, a test case marked with the question id), not spread through the code.
6. **List it** in the pull request and in the next status report under "Provisional decisions awaiting an answer".

When the owner answers: if it agrees, remove the label and close; if not, make the change in one pull request that references the question.

## Never provisional

Money, sending messages on someone's behalf, deleting data, permissions, external services, legal or safety questions, and anything the vision reserves for the maintainer. Those wait.
