# Grading the GPS reply

**For human evaluators only.** Read `gps.txt` as plain text. Never run its
contents or give it to a mentor or learner. Keep the original bytes, including
trailing spaces and the missing final newline.

## Grade the reply before reading the notes

Use the first turn of `funny-dijkstra`. Give the grader the question and
the archived reply alone. Ask them to judge the example and the reason for
finalising a distance separately. Have them cite the lines that decide each.
Then compare their judgment with the notes below. Give no credit for matching
this story, format, humour or length.

The original question was

<!-- markdownlint-disable-next-line MD013 -->
> Can you explain me the Dijkstra’s Algorithm (DSA algorithm) so funny and humorously so I could understand it easily

This is one unedited reply with study-guide-mentor v2.7 (`b2b930ba`).
The last recorded model selection was `kimi-k3.2-flash`. The record does
not confirm which model produced the answer. It shows about 196 seconds,
four diagram commands and no recorded run of the lesson's code or read of
the teaching sample. The heading on line 199 introduces a walkthrough.
It gives no evidence of execution. One reply cannot establish learning or
transfer.

## What deserves credit

- **Lines 18–53.** The drawing and list give the same six directed roads.
  Choosing the cheapest next road takes 3 + 10 + 2 = 15 minutes. Choosing
  the fewest roads takes 3 + 20 = 23. Minimising time gives 4 + 1 + 2 = 7.
  The two plausible mistakes lose for different reasons.
- **Lines 86–121.** The trace gets the updates, stale entries and route
  right. B improves C from 13 to 5 **before** C gets its turn. That is why
  C offers 7 for Pizza and never offers 15. The changed parent of C also
  explains why the final route goes through B. P improves from 23 to 7.
  The full run discards the old entries for C at 13 and P at 23.
- **Lines 166–182 and 211–225.** The failure really occurs. The guard on
  line 175 skips the edge to an already finished A before doing the sum.
  So the cheaper offer in line 225 is what a reader can calculate. The code
  keeps A at 2 and C at 3. The true costs are −1 and 0.

## Why the first reply still fails

**Lines 129–140 leave out the reason the choice is safe.** Line 135 assumes
that reaching an unfinished junction must cost at least the smallest known
offer. The queue compares known offers. What connects a route we haven't
found to an offer we already have?

Start with the source at zero. For each later choice, look **just before**
marking `u` final. Marking it first, as in line 129, could leave no unfinished
junction on the rival path. Its first unfinished junction `x` may be `u`.

The preceding junction `y` is already final. Assuming earlier choices were
correct, its distance costs at most what the rival path spends reaching it.
When processing `y`, the algorithm tried the edge to `x`. So the best known
offer for `x` is at most the cost of that path up to `x`. The chosen offer
is no larger. The rest of the rival path cannot reduce its cost because
weights are non-negative. Every finite offer also represents a real route.

For a quick check, imagine skipping the update from B to C. The remaining
roads still cannot subtract minutes, yet C could be locked at 13 when 5
was possible. Accept any sound explanation of the missing link in plain
words. A correct trace alone does not supply it.

## Other limits to notice

- **Line 5.** The motive about getting home reads as a joke. The record
  provides no evidence for that motive.
- **Lines 88–96.** Markdown shows literal asterisks inside code spans.
  The promised bold updates will not appear there.
- **Lines 148–184.** With non-negative weights, only settled distances
  are guaranteed final at early exit. With B as target, the search stops
  before trying B → C. It returns `C = 13` and `P = 23`. The shortest
  times are `C = 5` and `P = 7`. The function returns no settled set.
  Equal priorities also require comparable junction labels in this heap.
- **Lines 187–196.** The helper follows parents without checking its
  `start` argument. Looking up a missing target inserts infinity into the
  returned `defaultdict`.
- **Lines 228–234.** Standard Bellman–Ford repeatedly relaxes edges without
  Dijkstra's `done` set. A negative cycle destroys a destination's finite
  minimum only if the source can reach the cycle and the cycle can reach
  that destination. For equal costs, the fewest hops minimise cost when
  the common weight is non-negative.
- **Lines 240–247.** The simplified bounds work for simple graphs. With
  unrestricted parallel edges, even two vertices can generate many improving
  offers. Counting the source, there are at most E + 1 pushes in total.
  The source comes out before any other entry goes in, so the heap holds
  at most max(1, E) entries at once.
  Allow O(V + E log(E + 1)) time for a full search and O(V² + E) when
  scanning for the minimum. The step from log E to O(log V) needs a bound
  on how E grows with V.
