#!/usr/bin/env python3
"""orphan_check.py: find old Dropbox, Google Drive and OneDrive folders that
stopped syncing when those apps moved to ~/Library/CloudStorage.

The old folder often stays behind, eating space and syncing to nothing.
If you kept saving files into it, those files have no cloud backup.

Read-only. Never opens a file, never deletes anything, never downloads
cloud-only files. Just looks at names, sizes and dates.

Usage:  python3 orphan_check.py            (checks your home folder)
        python3 orphan_check.py --days 365 (window for "recent" files)

Part of Mac Storage Audit, a Claude skill by Joe Fino:
https://joefino.net/mac-storage-audit/
"""
import argparse, glob, json, os, time
from collections import defaultdict

HOME = os.path.expanduser('~')
CS = os.path.join(HOME, 'Library', 'CloudStorage')


def walk(root):
    out = {}
    for d, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            out[os.path.relpath(p, root)] = (st.st_size, st.st_blocks * 512, st.st_mtime)
    return out


def live_dropbox():
    try:
        info = json.load(open(os.path.join(HOME, '.dropbox', 'info.json')))
        return [v['path'] for v in info.values() if isinstance(v, dict) and 'path' in v]
    except Exception:
        return glob.glob(os.path.join(CS, 'Dropbox*'))


def pairs():
    real = lambda p: os.path.isdir(p) and not os.path.islink(p)
    live = live_dropbox()
    for old in filter(real, glob.glob(os.path.join(HOME, 'Dropbox*'))):
        if old not in live:
            for l in live:
                yield 'Dropbox', old, l
    for old in filter(real, glob.glob(os.path.join(HOME, 'Google Drive*'))):
        for l in glob.glob(os.path.join(CS, 'GoogleDrive-*')):
            md = os.path.join(l, 'My Drive')
            yield 'Google Drive', old, md if os.path.isdir(md) else l
    for old in filter(real, glob.glob(os.path.join(HOME, 'OneDrive*'))):
        for l in glob.glob(os.path.join(CS, 'OneDrive-*')):
            yield 'OneDrive', old, l


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=180)
    a = ap.parse_args()
    found = False
    cutoff = time.time() - a.days * 86400
    for svc, old, live in pairs():
        found = True
        print(f"\n{svc}\n  old folder:  {old}\n  live folder: {live}\n  scanning...")
        o, l = walk(old), walk(live)
        names = defaultdict(int)
        for rel, (s, _, _) in l.items():
            names[(os.path.basename(rel), s)] += 1
        only = [k for k in o if k not in l and not (o[k][0] and names[(os.path.basename(k), o[k][0])])
                and not k.endswith('.DS_Store')]
        recent = sorted(((o[k][2], k) for k in only if o[k][2] >= cutoff), reverse=True)
        gb = lambda ks: sum(o[k][1] for k in ks) / 1e9
        print(f"  The old folder uses {gb(o):.1f} GB on this Mac ({len(o):,} files).")
        print(f"  {len(only):,} files ({gb(only):.1f} GB) aren't in the live folder under the same path or name.")
        if recent:
            print(f"  !! {len(recent)} of them changed in the last {a.days} days and may have no cloud backup:")
            for t, k in recent[:20]:
                print(f"     {time.strftime('%Y-%m-%d', time.localtime(t))}  {k}")
        print("  Check those against your cloud account before deleting anything. Online-only")
        print("  files in the live folder may not be listed locally.")
    if not found:
        print("No orphaned Dropbox, Google Drive or OneDrive folders found in your home folder. Nice.")


if __name__ == '__main__':
    main()
