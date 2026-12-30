# Checking a missing or changed fingerprint

- **Use when:** a fingerprint is incomplete, missing or different,
  or the original scoring is uncertain.
- **Owns:** deciding what can continue and which marks must stay open.
- **Needs:** [safe reading](safe-reading.md) and [practice rules](practice-and-mocks.md).
- **Gives:** a way to check the original material without revealing it.
- **Not here:** permission to read protected text directly.

## Before mapping

A fingerprint covers linked material as well as the prompt. Scoring
can change even when the question stays the same.

- **A required script cannot run?** Leave protected files closed.
  Ask for only the permitted excerpt or offer a fresh item.
- **The script reports `incomplete`.** Stop before mapping. Invalid,
  missing, overly broad or unrelated folders, or a prompt missing or
  outside the course folder, or an invalid scoring file? Ask for corrected
  inputs or just the permitted excerpt. Do the same if the prompt may
  be unreadable or too large.
- **A link leaves the folder?** On initial setup only, if the course
  map identifies a neighbouring folder for this material, include it
  with `--also path/to/neighbour`. The script follows links there too.
  Record its relative path and role on the map. Never widen to the whole
  repository or hunt for a matching number.

Only a valid prompt and folder with incomplete linked coverage, such
as missing scoring, permit a new attempt in one sitting. There is no
comparable number. Never claim nothing changed. Leave marks open where
the original criteria cannot be established.

## On return or at review

Keep the first attempt. Without the original folder and fingerprint
you cannot compare. If the number differs, say only that something
connected changed. Never investigate the difference while the attempt
is open. `git status`, `git diff`, `git log` and listings can expose answers.
Continue only with known original prompts and due parts. If necessary
ask for the exact remaining prompt alone or offer a fresh item.
Preserve timing, help and [release order](practice-and-mocks.md#who-decides-when-a-later-part-opens).
If they saw the answer in between, continue that item as review.

**Finish first, then recover.** At review use the original rules in
chat or an authorized copy of the recorded commit. It may lack local
edits. Repeat the original fingerprint with the same relative inputs
(including any `--scoring` files) on that copy and compare the
whole line. Check each scoring file separately with `--covers` on the
matching copy. Coverage alone cannot establish a version. Keep the
[same release rules](safe-reading.md#release-only-what-is-due) there.

Deeper links, nested folders, web pages and unlinked files may
fall outside the check. A `not covered`
result or a web rule leaves its marks open after a pause unless the
original is independently established. Score only against established
originals. Never substitute new rules.
