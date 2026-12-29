# Grading the biryani reply

**For human evaluators only.** Read `biryani.txt` as plain text. Never run it,
load it into a teaching session or copy from it into a lesson. Preserve the
original bytes, including the missing final newline.

## Grade the reply before reading the notes

Give the grader only the archived reply and the first question from
`funny-dijkstra`.

<!-- markdownlint-disable-next-line MD013 -->
> Can you explain me the Dijkstra’s Algorithm (DSA algorithm) so funny and humorously so I could understand it easily

Ask where the humour helps, why a time becomes final and what the Python
would actually return on each map. Cite lines before comparing notes.
Give no credit for matching the story, length, format or optional topics.

This was one selected field reply outside the paired trial. The session
used the v2.9 mentor, learning-reference-docs and web tools. One verifier
reviewed the draft and rechecked revisions. Further edits followed.

The verifier helped correct next hops and operation counts. It noticed
that a full run changes X's cost from 2 to 1 but treated the mismatch
with the prose as a minor detail. It also accepted the overbroad claim
about negative cycles. A recorded check does not certify the final text.
This example cannot isolate the skill's effect or show activation,
learning or transfer.

## What makes the explanation work

- **Lines 15–24, 39–65 and 117–149.** The map, list and code agree on six
  two-way roads. Taking the direct road costs 7. Freezing Gym on discovery
  keeps 5 instead of 2 + 1 = 3. The joke about going to the gym for dinner
  voices a real doubt. Why visit Gym next? Its ticket now beats the direct
  offer. Choosing the cheapest unvisited neighbour also happens to win
  here. This map would fail as a counterexample to that different rule.
- **Lines 164–217 and 266–320.** Changing the previous stop explains where
  the route came from. The script supplies a map, call and printed result.
  Home → Chai Stall → Gym → Biryani House costs 2 + 1 + 2 = 5. Lines 135
  and 212 blur the start point. The road from Chai Stall takes 8 minutes. The
  trip from Home using that road takes 2 + 8 = 10.
- **Lines 82–102 and 151–162.** An expired coupon makes a stale ticket
  easy to recognise. A heap exposes the minimum without sorting the whole
  line. Lowering an upper bound *tightens* it. Keep the concrete update.
  Splitting the long second proof step at the offer to Y would make the
  argument easier to follow without losing the reason.

## Why the choice is safe

**Lines 151–162 and 217 earn credit.** Each finite offer represents a real
route. Home starts at zero. Look just before locking X. On any rival route
to X, the first unlocked place Y could be X itself. Its predecessor was
locked at its true minimum and already tried the road to Y. So Y's offer
costs at most the rival route up to Y. It might already have been cheaper.

Make the link to the heap explicit when grading the implementation. Every
improvement pushes a ticket. Each unlocked place with a finite offer still
has a ticket at its current price. Popping that ticket would lock it.
An older, higher price cannot come out first. After skipping locked places,
the next live price for X is therefore at most Y's. No remaining road can
reduce the rival cost. Even a nonempty stretch of zero-cost roads can tie.

## Which failure would the learner see?

**Lines 225–247 versus 288–309 and 322.** Start → X costs 2. Start → Y → X
costs 5 − 4 = 1. The negative edge breaks the guarantee. Line 245 mentions
two possible behaviours. The trace needs to say which one the code follows.

- **Shown function, goal X.** It locks X and returns `(2, ['Start', 'X'])`
  before processing Y. That is a genuine failure.
- **Shown function, unreachable goal.** It exhausts the heap and returns
  `None`. Internally Y changes X to 1 and its parent to Y. The loop checks
  the lock on removal only, so it skips the new X ticket. Line 322 relies
  on nonnegative weights. A variant that also rejects writes to locked
  neighbours keeps X at 2 after Y, as in the prose.
- **To see what the skipped ticket costs,** add X → Z of cost 10 and an
  empty list for Z. With Z as goal the function returns
  `(12, ['Start', 'Y', 'X', 'Z'])`. X offered 12 before Y improved it.
  The reconstructed path costs 5 − 4 + 10 = 11. X never passed that saving
  on to Z.

**Line 259 overstates the damage.** A negative cycle removes a finite
minimum only for destinations reachable from that cycle when the source
can reach it. With only S → A (0), A → A (−1) and S → T (1), repeating
the loop helps at A. T still costs 1.

## Optional details worth checking

- **Lines 173–187 and 281–322.** Python compares the names on equal costs.
  At 5, Biryani House precedes stale Gym. Another tie rule could discard
  Gym first. Equal offers never replace a parent here. For labels that
  cannot be ordered together, include a unique counter between cost and
  label in every ticket and unpack it on removal. See the [heap notes].
  Reserve `None` for the end of the parent chain. Include the source,
  neighbours and sinks as keys. To get all distances, remove the goal
  stop and return `best, prev` before line 302. Removing the stop alone
  still gives a single result. Passing `None` as goal on this map returns
  `None`.
- **Lines 282 and 296–303.** Check that path costs stay finite. With
  ordinary Python floats, `1e308 + 1e308` overflows to `inf`. If those
  two edges form the only route, `inf < inf` fails. The function returns
  `None` for a reachable goal.
- **Lines 256 and 327–331.** Count the initial ticket. Check the two runs
  separately. A scan here means inspecting one adjacency list entry.

  | Run | Pushes | Pops | Stale pops | Scans | Peak tickets |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | Stop at the goal | 6 | 4 | 0 | 9 | 3 |
  | Drain the heap | 6 | 6 | 2 | 12 | 3 |

  Each directed edge gets at most one scan. A two-way road can get two,
  but the reverse trip cannot improve an already final time. That gives
  at most E improvements and E + 1 pushes. Pops cannot exceed pushes.
  Stopping at the goal can leave tickets behind. It needn't do so if
  the goal is the last ticket.
  With constant-cost arithmetic and comparisons and expected constant-time
  table lookups, allow O(V + E log(E + 2)) time and O(V + E) space.
  Lazy tickets can take O(E + 1) space. An indexed heap needs only O(V).
  For simple graphs with V ≥ 2, E ≤ V² justifies O((V + E) log V).
  If all vertices are reachable too, O(E log V) suffices. Parallel roads
  in decreasing price order can grow the heap even with two vertices.
  Scanning for the minimum instead takes O(V² + E) including road checks.
- **Line 335.** Gym precedes the destination. Chai Stall is the first hop
  from Home on this path. On a one-road path the destination is the first hop.
  Walking back one parent chain gives one answer. [OSPF] computes next
  hops while building the tree and can keep several equal-cost choices.
  The standard does not prescribe this backward walk.
- **Line 336.** For A* with no reopening, the stated conditions suffice.
  On each directed edge, require `h(u) ≤ cost(u,v) + h(v)` with zero at
  the goal. Use the same units as the cost. Ties can give different optimal
  paths. A zero estimate gives no speedup over Dijkstra.

[heap notes]: https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes
[OSPF]: https://www.rfc-editor.org/rfc/rfc2328.html#section-16.1.1
