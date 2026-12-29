# Examples of mistakes in worked explanations

- **Use when:** diagnosing a similar error that the ordinary check left unclear.
- **Owns:** examples from earlier teaching runs, simplified here.
- **Needs:** only the passage in doubt.
- **Gives:** a way to test it independently.
- **Not here:** running a review or grading an attempt.

Keep this page closed before and during blind work and for hints.
Use only the relevant example. No lesson needs a scan of this page.

## Reasons and outcomes

- **Incomplete correctness argument.** Show which earlier fact makes the
  step safe. "It's final because it can't improve" repeats the claim.
  For a best answer, show both that it works and why no better one was
  missed. On a fixed list of fares, the first available fare is bookable.
  Why cheapest? If you checked from lowest price up, you already ruled
  out every cheaper fare.
- **Mistaking one outcome for the rule.** "In a five-server Raft cluster,
  only the leader and one follower stored the new entry before the leader
  crashed, so it's lost." So far it's uncommitted. Suppose the logs
  otherwise match. The three without it can elect one of their own.
  That leader can send a conflicting entry that replaces the old one.
  Change just who wins. The follower with the newest log can win with
  its own vote and two others. If it commits a new entry in its own
  term, the earlier entry commits too.
- **Carrying a guarantee from one operation to another.** When actions
  overlap, can they happen in that order? Check what each can see and
  change. For each database engine and isolation level, check plain reads,
  locking reads and writes separately. When is the snapshot taken?
  At Repeatable Read, two transactions read the same price with a plain
  `SELECT`. Both try to replace it by primary key. While the first writer
  holds the row lock, the second waits. Try again with the second update
  arriving after commit. That lock is gone. Either way PostgreSQL rejects
  the stale update. MySQL/InnoDB can accept it. This same-row conflict
  can then cause a lost update. In write skew, each transaction relies on
  what the other changes. They can break a shared rule even though they
  write different rows.

## Code and cost

- **A failing example that passes.** Trace the exact code or steps shown
  with the given input, flags and guards. Stop where this version stops.
  Compare what it returns, prints or changes with what it should do. An
  internal update may never reach the output. Would the test still pass
  with the very mistake it claims to catch? If so, find a case that exposes
  it or drop the claim. Label and trace any other version separately.
  For "at least 10", `x > 10` accepts 11, just as it should. They see no bug.
  Try 10. The test rejects it when it should pass. For "too slow", count the
  steps. The answer can still be right.
- **Incomplete runnable example.** For a requested or promised runnable demo,
  check the setup, small input, call and expected result from a clean start.
  Include these too when a beginner would otherwise have to guess how to try
  the code. A Python script with only `def total(xs): return sum(xs)` prints
  nothing. Adding `print(total([2, 5]))` should print `7`. Respect requests
  for just the function or no code.
- **Broken optional change.** Apply the edit exactly as offered. Adding
  `if name == target: break` to a loop crashes if `target` is undefined.
  Set `target = "Jo"` and check before printing each name. For Ana, Jo, Li
  only Ana should print. Check what the changed version still guarantees.
- **Wrong complexity assumptions.** Count setup, operations and peak storage
  for this version. A lazy binary heap keeps old entries until popped.
  Budgeting one entry per job can leave them short of memory. Push three
  priorities for one job before removing any and it holds three entries.
  Count obsolete pops too. Use the heap size for the worst-case logarithmic
  cost of each push or pop. Check any assumption used to simplify the bound.

## Units

- **Name what each number measures:** its unit, what it counts and what you
  assumed. Three cooks side by side do 30 minutes of work in 10. A group's rate
  does not give the time for one item: a bakery that finishes 60 loaves an hour
  may need three hours for each loaf. Compare two rates only in one unit: 30
  pages in 10 minutes is faster than 60 an hour.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
