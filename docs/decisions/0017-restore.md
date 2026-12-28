# Restoring a backup

*28 December 2026.*

**Problem:** a backup only helps if it can be restored (REL-1). The server may add backups but not read them ([decision 0016](0016-backups.md)), and a restore is run rarely and often in a hurry.

**Getting the file to the server**
- **A presigned URL (chosen):** the owner makes a link to one file in the S3 console, which works for a few minutes, and pastes it into the script. The server's role stays as it is.
- **Read access for the role while restoring:** also lets a server that was broken into read every backup, and it is easy to forget to remove.
- **Download to the PC, then copy to the server:** puts everyone's expenses on one more computer.

**Making a restored backup live**
- **Restore beside it, then rename (chosen):** the backup is first restored into a second database. Only when that worked are the two renamed, in one transaction, and the old one is kept to go back to. The test of a backup uses the same first half.
- **Restore over the live database:** needs no extra space, but a failure or a wrong file leaves no way back.

**Comparing:** for each table, the number of rows and the sum of every exact decimal column, which is what money is stored as. The sums are not printed, because the output is copied into chats. It does not compare texts or dates.

**Testing the script:** unlike the other server scripts, a mistake here can cost the data, and it cannot be tried out on the day it is needed. CI therefore runs it against the real database image ([`test_restore.sh`](../../.github/scripts/test_restore.sh)), with only the download and the backend replaced.
