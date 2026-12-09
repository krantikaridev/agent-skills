---
name: mac
description: "On a multi-profile Mac, check whether the working profile is an admin before any privileged command, and switch with su before sudo. Use when a command needs admin rights, or when a lesson learned on one profile must reach every agent."
---

# Mac

A lesson learned on one profile reaches the other agents only when it is written into a shared repository. In the same session, add it to the shared skills repository. Do not leave it only in that profile's notes, memory or chat.

## Admin rights

On a multi-profile Mac, the working profile may not be an admin. Check before any command that needs admin rights.

1. Run `id -Gn`. If the groups include `admin`, this profile may use `sudo`.
2. Or run `dscl . -read /Groups/admin GroupMembership` and read which accounts are in the admin group.
3. If this profile is not an admin, switch with `su <admin-user>`, then run `sudo` as that account. Do not add the working profile to sudoers to get past a missing admin membership.
4. Never write a password into a skill, a command, a log, a chat or a repository. Do not echo it, and do not pass it on the command line.
5. When a command is covered by a sudoers rule, run it with `sudo -n`. If `sudo -n` fails, stop. The sudoers rule is not installed yet. Do not run that command without `-n`, and do not ask for a password.

Example: the working profile `<work-user>` is not an admin and is not in sudoers. The admin account is `<admin-user>`. Any instruction that needs admin rights starts with `su <admin-user>`, then `sudo`.

## Check

- A privileged command from a non-admin profile is refused until `id -Gn` or the admin-group listing has been read, and it runs only after `su <admin-user>`.
- The password is not in the transcript or the repository.
- The lesson is in the shared skills repository, not only on the profile where it was learned.
