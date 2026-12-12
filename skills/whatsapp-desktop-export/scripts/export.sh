#!/usr/bin/env bash
# Export WhatsApp Desktop chat data for a given date.
# Reads the macOS ChatStorage.sqlite database read-only and writes
# messages.txt plus media per chat per day.
# Prints counts only. Never prints names, numbers or message text.
# Usage: bash export.sh [--date YYYY-MM-DD] [--chat-regex PATTERN] [--out DIR]
set -euo pipefail

# Parse arguments
DATE=""
CHAT_REGEX=".*"
OUT_DIR="./whatsapp-export"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --date)
      DATE="${2:-$(date +%Y-%m-%d)}"
      shift 2
      ;;
    --chat-regex)
      CHAT_REGEX="${2}"
      shift 2
      ;;
    --out)
      OUT_DIR="${2}"
      shift 2
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

# Resolve WhatsApp group container path
GC="${WHATSAPP_GROUP_CONTAINER:-$HOME/Library/Group Containers/group.net.whatsapp.WhatsApp.shared}"

# Validate database exists
if [ ! -f "$GC/ChatStorage.sqlite" ]; then
  echo "RESULT: no ChatStorage.sqlite under $GC"
  exit 3
fi

# Resolve output directory
OUT="$(cd "$OUT_DIR" && pwd || mkdir -p "$OUT_DIR" && cd "$OUT_DIR" && pwd)"
mkdir -p "$OUT"

# Apple epoch offset for WhatsApp timestamps
APPLE=978307200

# Parse the date
d0=$(python3 -c "import datetime; print(datetime.datetime.strptime('$DATE', '%Y-%m-%d').timestamp() - $APPLE)" 2>/dev/null) || {
  echo "RESULT: invalid date format: $DATE"
  exit 3
}
lo=$(python3 -c "print($d0)" 2>/dev/null)
hi=$(python3 -c "print($d0 + 86400)" 2>/dev/null)

# Regex to match JIDs and phone numbers (replace with [jid] and [phone])
JID_RE='\b[\\w.+-]+@[\\w.-]\\b'
PH_RE='(?<!\\d)(?:\\+|00|\\(\\+?\\d|\\d)[\\d\\s.\\-()]*)+\\d(?!)'

# Python script to do the actual export
python3 - "$GC" "$DATE" "$CHAT_REGEX" "$OUT" <<'PY'
import datetime, os, re, shutil, sqlite3, sys, urllib.parse

gc, day, pattern, out = sys.argv[1:5]
app = 978307200
d0 = datetime.datetime.strptime(day, "%Y-%m-%d")
lo = d0.timestamp() - app
hi = (d0 + datetime.timedelta(days=1)).timestamp() - app

db = os.path.join(gc, "ChatStorage.sqlite")
con = sqlite3.connect("file:" + urllib.parse.quote(db) + "?mode=ro", uri=True)
con.execute("PRAGMA query_only = ON")

jid_re = re.compile(pattern, re.I)

# Get chat sessions matching the chat regex
sess = [r for r in con.execute(
    "SELECT Z_PK, ZPARTNERNAME, ZSESSIONTYPE FROM ZWACHATSESSION"
) if r[1] and jid_re.search(r[1])]

n1 = 0  # one-to-one count
ng = 0  # group count
total_msgs = 0
total_media = 0
total_bytes = 0
missing = 0

for pk, _name, stype in sess:
    rows = con.execute(
        "SELECT m.Z_PK, m.ZMESSAGEDATE, m.ZISFROMME, m.ZTEXT, mi.ZMEDIALOCALPATH "
        "FROM ZWAMESSAGE m "
        "LEFT JOIN ZWAMEDIAITEM mi ON mi.ZMESSAGE = m.Z_PK "
        "WHERE m.ZCHATSESSION = ? AND m.ZMESSAGEDATE >= ? AND m.ZMESSAGEDATE < ? "
        "ORDER BY m.ZMESSAGEDATE, m.Z_PK",
        (pk, lo, hi)).fetchall()

    if not rows:
        continue

    if stype == 1:
        ng += 1
        label = f"group-{ng}"
    else:
        n1 += 1
        label = f"one-to-one-{n1}"

    cdir = os.path.join(out, label)
    mdir = os.path.join(cdir, "media")
    os.makedirs(mdir, exist_ok=True)
    os.chmod(cdir, 0o700)
    os.chmod(mdir, 0o700)

    lines = []
    media = 0

    for mpk, ts, mine, text, mpath in rows:
        stamp = datetime.datetime.fromtimestamp(ts + app).strftime("%Y-%m-%d %H:%M:%S")
        who = "me" if mine else "them"

        # Clean text: replace JIDs with [jid], phone-like strings with [phone]
        body = text if text else ""
        body = re.sub(jid_re, "[jid]", body)
        body = re.sub(PH_RE, "[phone]", body)

        if mpath:
            # Resolve path relative to the group container
            src = os.path.join(gc, "Message", mpath) if not os.path.isabs(mpath) else mpath
            if os.path.isfile(src):
                dst = os.path.join(mdir, f"{mpk}-{os.path.basename(src)}")
                shutil.copy2(src, dst)
                os.chmod(dst, 0o600)
                media += 1
                total_bytes += os.path.getsize(dst)
                body = (body + " " if body else "") + f"[attachment: media/{os.path.basename(dst)}]"
            else:
                missing += 1
                body = (body + " " if body else "") + "[attachment not on disk]"

        if body:
            lines.append(f"[{stamp}] {who}: {body}")

    with open(os.path.join(cdir, "messages.txt"), "a") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(os.path.join(cdir, "messages.txt"), 0o600)

    total_msgs += len(lines)
    total_media += media
    print(f"{label}: {len(lines)} lines, {media} media files")

print(f"Chats matched: {len(sess)}; with messages on {day}: {n1 + ng}")
print(f"Total: {total_msgs} lines, {total_media} media files, {total_bytes} bytes, {missing} attachments not on disk")
PY

# Give read access to the output, similar to GRANT-HOLD.sh
add_acl() {
  ls -led "$1" | grep -q "user:$2 " || chmod +a "$3" "$1";
}

find "$OUT" -type d -user "$(id -un)" -exec chmod +a "$(id -un) allow read,list,search,execute,readattr,readextattr,file_inherit,directory_inherit" {} + 2>/dev/null || true
find "$OUT" -type f -user "$(id -un)" -exec chmod +a "$(id -un) allow read,readattr,readextattr" {} + 2>/dev/null || true

echo "Destination: $OUT (readable by current user only). Originals untouched."
echo "RESULT: export done for $DATE"