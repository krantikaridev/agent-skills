/* Tiny launcher that gets Full Disk Access (so it may read WhatsApp's local store).
   It only runs the run.sh next to it; RUN_SH is fixed at compile time by install.command. */
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#ifndef RUN_SH
#error "compile with -DRUN_SH=\"/path/to/run.sh\""
#endif
int main(void) {
    execl("/bin/bash", "bash", RUN_SH, (char *)NULL);
    fprintf(stderr, "wa-drive-sync: exec /bin/bash failed: %s\n", strerror(errno));
    return 1;
}
