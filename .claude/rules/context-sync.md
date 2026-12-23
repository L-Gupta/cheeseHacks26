# Nested CLAUDE.md files

Every folder we write files in has a `CLAUDE.md`. They are built bottom up: the deepest folders
describe their files, each parent summarizes its children's `CLAUDE.md` files plus its own files,
and the root file sits on top.

Skip generated, vendored and asset-only folders, and `.claude/` and `.github/`.

```
# <path>/

## Purpose
One or two sentences: what this folder is responsible for.

## Contents
One line per file: what it does, key names, behaviour that isn't obvious.
In a parent, one line per subfolder.

## How it fits in
Who calls it, what it calls, what data flows through it.

## Gotchas
Only what a newcomer would get wrong. Leave out if there are none.
```

After changing files in a folder:

1. Update that folder's `CLAUDE.md` in the same commit. A new folder gets one straight away.
2. Go up one level at a time, and stop as soon as a parent's summary is still true.
3. Read the existing file first and edit only what is stale. Write a parent from its children's
   `CLAUDE.md` files, not by re-reading all their source.

Describe only what the code shows, and don't paste code. Keep each file to about a minute's read.
