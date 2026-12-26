"""Tell whether a drill or its scoring changed, without showing any of it.

    python3 fingerprint.py COURSE_FOLDER PROMPT
    python3 fingerprint.py COURSE_FOLDER PROMPT --also FOLDER
    python3 fingerprint.py COURSE_FOLDER PROMPT --covers FILE

The first form prints one number for the prompt and the files it links to, up to
two links away, inside COURSE_FOLDER. If one that matters cannot be read or
checked, it prints "incomplete" and no number. It never prints a filename.

A link that leaves the folder matters when it is in the prompt or on a scoring
page, or when its own name says that it leads to scoring. A lesson's other links
outside the folder are only counted, like web links.

Use --also, once for each folder, when the course says that it also uses a
neighbour folder. Only files that are linked are read there too. Both folders
must sit inside one project folder.

Use --covers only after the attempt. It says whether FILE was part of the check.
It reads files and writes nothing.
"""

import argparse
import hashlib
import os
import re
import sys
from urllib.parse import unquote

STEPS = 2
MAX_FILES = 200
MAX_BYTES = 2_000_000
PAGES = (".md", ".markdown", ".txt", ".html")

FENCE = re.compile(r"^[ >]*(```|~~~).*?^[ >]*\1", re.M | re.S)
CODE = re.compile(r"`([^`\n]+)`")
LINK = re.compile(
    r"\]\(\s*(?:<([^>\n]+)>|([^)\s]+))"
    r"|^ {0,3}\[[^\]\n]+\]:\s*<?([^\s>]+)"
    r"|(?:href|src)\s*=\s*[\"']([^\"'\n]+)",
    re.M | re.I,
)
SCORING = re.compile(r"answer|solution|scor|rubric|criteri|grading", re.I)


def links(text):
    """Return (targets, paths named in code, uses links we cannot follow)."""
    text = FENCE.sub("", text)
    named = CODE.findall(text)
    text = CODE.sub("", text)
    targets = [next(g for g in m.groups() if g) for m in LINK.finditer(text)]
    return targets, named, "[[" in text


def too_wide(folder):
    """True for a top folder such as /etc, the home folder, or one above it."""
    home = os.path.realpath(os.path.expanduser("~"))
    top = os.path.dirname(folder) == os.path.dirname(os.path.dirname(folder))
    return top or (home + os.sep).startswith(folder + os.sep)


def collect(roots, prompt):
    """Return ({path: hash}, problems, counts of links that were not checked)."""
    files, problems, scoring = {}, set(), False
    skipped = {"web links": 0, "outside links": 0, "links to the whole folder": 0}
    root = roots[0]

    def inside(path):
        return any(path.startswith(folder + os.sep) for folder in roots)

    queue = [(prompt, 0)]
    queued = {prompt}
    while queue:
        path, step = queue.pop(0)
        if len(files) >= MAX_FILES:
            problems.add("too many files")
            break
        try:
            if os.path.getsize(path) > MAX_BYTES:
                problems.add("a file is too large")
                continue
            with open(path, "rb") as handle:
                data = handle.read()
        except OSError:
            problems.add("a file cannot be read")
            continue
        files[path] = hashlib.sha256(data).hexdigest()
        page = path.lower().endswith(PAGES)
        text = data.decode("utf-8", "replace") if page else ""
        headings = "\n".join(re.findall(r"^#+ .*", text, re.M))
        scores = bool(SCORING.search(headings) or SCORING.search(os.path.relpath(path, root)))
        scoring = scoring or scores
        if step == STEPS or not page:
            continue

        targets, named, unknown = links(text)
        if unknown:
            problems.add("a link style is not supported")
        found = []
        for target in targets:
            if re.match(r"(https?:)?//", target, re.I):
                skipped["web links"] += 1
                continue
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
                continue
            target = unquote(re.split(r"[?#]", target)[0])
            if target:
                found.append(os.path.join(os.path.dirname(path), target))
        for name in named:
            for base in (os.path.dirname(path), root):
                candidate = os.path.join(base, name)
                if name.lower().endswith(PAGES) and os.path.isfile(candidate):
                    found.append(candidate)

        for item in found:
            named_scoring = SCORING.search(os.path.basename(os.path.normpath(item)))
            item = os.path.realpath(item)
            if item in roots:
                # "Back to the course" does not make every file part of a drill.
                skipped["links to the whole folder"] += 1
                continue
            if not inside(item):
                if step == 0 or scores or named_scoring:
                    problems.add("a link leaves the folder")
                else:
                    skipped["outside links"] += 1
                continue
            members = [item]
            if os.path.isdir(item):
                try:
                    members = [os.path.join(item, n) for n in os.listdir(item)]
                except OSError:
                    problems.add("a folder cannot be read")
                    continue
                members = [os.path.realpath(m) for m in members if not os.path.isdir(m)]
            for member in sorted(members):
                if not inside(member):
                    problems.add("a link leaves the folder")
                elif not os.path.isfile(member):
                    problems.add("a linked file is missing")
                elif member not in queued:
                    queued.add(member)
                    queue.append((member, step + 1))
    if not scoring:
        problems.add("no scoring found")
    return files, problems, skipped


def main(args):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("folder")
    parser.add_argument("prompt")
    parser.add_argument("--also", action="append", default=[])
    parser.add_argument("--covers")
    if not args or "-h" in args or "--help" in args:
        print(__doc__)
        return 2
    args = parser.parse_args(args)
    roots = [os.path.realpath(folder) for folder in [args.folder, *args.also]]
    root, prompt = roots[0], os.path.realpath(args.prompt)
    if any(too_wide(folder) for folder in roots):
        print("incomplete: choose the course folder, not a home or system folder")
        return 1
    if too_wide(os.path.commonpath(roots)):
        print("incomplete: the folders do not belong to one project")
        return 1
    if not all(os.path.isdir(folder) for folder in roots):
        print("incomplete: a folder does not exist")
        return 1
    if not os.path.isfile(prompt) or not prompt.startswith(root + os.sep):
        print("incomplete: the prompt is not a file inside that folder")
        return 1
    files, problems, skipped = collect(roots, prompt)
    if args.covers:
        covered = os.path.realpath(args.covers) in files
        print("covered" if covered else "not covered")
        return 0 if covered else 1
    if problems:
        print("incomplete: " + "; ".join(sorted(problems)))
        return 1
    total = hashlib.sha256()
    for path in sorted(files):
        name = os.path.relpath(path, root)
        total.update(f"{name}\0{files[path]}\n".encode("utf-8", "surrogateescape"))
    left = ", ".join(f"{count} {name}" for name, count in skipped.items() if count or name == "web links")
    print(f"{total.hexdigest()[:16]} ({len(files)} files, {left} not checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
