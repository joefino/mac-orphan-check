# orphan_check: find the old Dropbox folder that's eating your Mac

When Dropbox, Google Drive and OneDrive moved their sync folders into `~/Library/CloudStorage`, a lot of Macs kept the old folder too. It sits in your home folder, takes up space and syncs to nothing. If anything kept saving into it, those files have no cloud backup.

Mine was 194 GB, and it had recent client proposals in it that existed nowhere else.

`orphan_check.py` finds those folders and tells you:

- how much space the old folder is using
- how many files in it aren't in your live cloud folder
- which of those changed recently (the ones that might not be backed up anywhere)

It's read-only. It never opens, moves or deletes a file, and it never downloads cloud-only files.

## Run it

```
curl -O https://raw.githubusercontent.com/joefino/mac-orphan-check/main/orphan_check.py
python3 orphan_check.py
```

macOS offers to install Python 3 the first time if you don't have it. If macOS asks for access to folders, say yes, or the check can't see them.

## Then what?

Don't just delete the old folder. Copy anything recent and unique into your live cloud folder first, archive the rest to an external drive, and check the copies before removing anything.

That's the whole job [Mac Storage Audit](https://joefino.net/mac-storage-audit/) does. It's a Claude skill that audits your entire Mac: orphaned folders, real byte-for-byte duplicates, Xcode leftovers, forgotten screen recordings. It hands you a plan, waits for your OK, and archives to an external drive with every file verified before anything's removed. It took my Mac from 44 GB free to 479 GB free. **[$14.99 on Gumroad](https://joefino.gumroad.com/l/mac-storage-audit)**

## License

MIT. Use it, share it, improve it.

Built by [Joe Fino](https://joefino.net). Not affiliated with Dropbox, Google, Microsoft or Apple.
