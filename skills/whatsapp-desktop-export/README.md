# WhatsApp Desktop -> Google Drive (Mac)

Keeps your WhatsApp chats and files in **your own** Google Drive, updated every 30 minutes, so your AI agent (for example Claude) can read them. It only **reads** WhatsApp: it never sends or replies.

## Privacy, in one line
It's your Mac and your Drive: the export is done by a script, and only you (and any agent **you** connect to that Drive folder) can read it. If you connect an agent, it reads every exported chat, so connect only an agent you trust with them. To export only some chats, see "Options" below.

## You need
- A Mac, with WhatsApp Desktop installed and signed in.
- Google Drive for desktop, installed and signed in (google.com/drive/download).
- About 5 minutes. No admin password.

## Set up (steps 1 to 5)
1. Download this repository as a ZIP (on its GitHub page: green **Code** button > **Download ZIP**), unzip it, and open `skills/whatsapp-desktop-export`.
2. Right-click `install.command`, choose **Open**, then **Open** again (macOS asks the first time). If it asks to install "Command Line Tools", accept, wait for it to finish, then repeat this step.
3. Press Return to accept the folder name "WhatsApp Export". All chats are exported.
4. System Settings opens at **Full Disk Access**. Click `+`, choose `wa-drive-sync` from the Finder window that opened, and switch it on. Go back to the installer and press Return.
5. It says **Working** and shows where your chats are. In claude.ai, connect Google Drive, then ask, for example: "Read my WhatsApp Export folder in Drive and summarise today's chat with X."

## Keep it running
Leave WhatsApp Desktop open and stay logged in on the Mac (it doesn't need to be on screen). `_status/last-run.txt` in the Drive folder shows the last run; if it's over an hour old, the Mac was asleep or WhatsApp was closed.

## Options (later, if you want)
To export only some chats, run the installer from Terminal with a list of chat names, for example `WA_ONLY="Family|Project X" bash install.command`, or skip some with `WA_SKIP="..."`.

## Remove
Double-click `uninstall.command`. Your Drive folder is kept; delete it yourself if you want.

More detail for agents is in SKILL.md.
