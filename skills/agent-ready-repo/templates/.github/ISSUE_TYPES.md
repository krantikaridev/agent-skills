# Issue types

Enable these issue types on the organization that owns the repository. A user-owned repository has no issue-type API; use the labels until the repository moves to an organization. `scripts/bootstrap-tracker.sh` creates the types when the API allows, and warns and continues when it does not.

| Issue type | Label | Use |
|---|---|---|
| Epic | `type:epic` | One per milestone. Also `status:proposed` until the maintainer says yes. |
| Story | `type:story` | A sub-issue: one unit of work under an epic. File it from the sub-issue template and link it with the sub-issues API. `type:story` is the alias. |
| Question | `type:question` | A decision that blocks a milestone. Add one `needs:*` label and assign the maintainer. |
| Research | `type:research` | A written investigation. Not implementation. |
| Task | no `type:*` label in this catalog | Small tracked work that is not a sub-issue. Add a project label if you need one. |
| Bug | no `type:*` label in this catalog | A defect. Add a project label if you need one. |

`type:retro` is a label for a retrospective note. It is not one of these issue types.

The portable `needs:*` labels are `needs:maintainer`, `needs:product`, `needs:client` and `needs:domain`. Projects add their own `needs:*` labels the same way.

`size:S`, `size:M`, `size:L` and `size:XL` are agent-hour buckets. See `.github/labels.yml`. Fresh input, output and cached-read tokens are in the estimation skill: https://github.com/krantikaridev/agent-skills/blob/main/skills/estimation/SKILL.md

`decision:provisional` marks a question that was decided in the open while its owner is away. Leave that issue open.
