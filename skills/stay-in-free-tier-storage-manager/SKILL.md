---
name: stay-in-free-tier-storage-manager
description: "Free a full cloud free tier by copying the clutter to a drive you own, verifying every byte, and proposing deletions a human approves - never deleting the last copy. Use when a free storage quota is full."
---

# Stay in the free tier

A free cloud allowance fills with things nobody chose to keep: voice memos, chat backups, camera rolls, auto-uploads. Buying more storage is the lazy fix. This is the careful one: copy to a drive you own, prove the copy, then propose what to delete, with a human approving every deletion.

## The four rules

1. **The agent never deletes.** It writes a proposal; a person reads it and acts.
2. **Prove the destination is writable** before copying: write and read back a small test file. A read-only mount (a common case for some drive formats, or a sleeping card reader) stops the run with one sentence; no half-copied vault.
3. **Verify before proposing.** Hash every file at the source and at the destination. One mismatch or one missing file means no proposal.
4. **Never the last copy.** A file appears in the proposal only when a verified copy exists on the drive.

## Steps

1. **Probe:** `touch <dest>/.probe && rm <dest>/.probe` succeeds, and `df -h <dest>` shows room for the copy.
2. **Measure:** `du -sh <source>` for each candidate folder. Record sizes, not file names.
3. **Copy:** `rsync -a <source>/ <dest>/vault/<label>-<date>/`.
4. **Verify:** produce a hash list on each side (`find . -type f -exec shasum -a 256 {} +` in each root, sorted) and compare them. Any difference stops here.
5. **Propose:** write a short list: what can be removed from the cloud, how many bytes that frees against the quota, and where the verified copy is. Hand it to the person.

## What it does not do

- It cannot free space that lives only on another device (a phone that never downloads originals locally). That export happens on the device.
- It cannot read the cloud quota itself; that number is behind the account settings and needs a person.
- It never formats, repartitions or erases a drive. A drive that cannot be written is reported, not "fixed".

## Config

None. Every path is an argument you pass.
