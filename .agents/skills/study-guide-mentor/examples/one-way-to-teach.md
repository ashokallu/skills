# One way to teach: a lesson by MiMo

This page keeps one real lesson, for people who are curious about how another
teacher worked. A learner asked an AI model called MiMo a question. MiMo wrote a
study kit, and later explained its choices.

**It is optional.** Mentors never need it for a lesson, and it stays closed
around blind practice, because it explains answers. Open it only when somebody
asks to see it.

**It is one of countless good ways to teach, not a pattern to copy.** That
includes its order, voice, length, humour, code and choices. Another teacher, or
the same one on another day, could do something quite different and be just as
clear.

- [Read this first: what is wrong in the
  originals](#read-this-first-what-is-wrong-in-the-originals)
- [Original: the question](#original-the-question)
- [Original: the study kit](#original-the-study-kit)
- [Original: what MiMo said about its
  choices](#original-what-mimo-said-about-its-choices)

## Read this first: what is wrong in the originals

The originals below are unchanged, mistakes included. These notes are ours. We
checked them by running the kit's code and following its examples.

- **Negative cycles do not make this search loop.** The kit says so three times:
  in the code's docstring, under "Negative cycles" and in the cheat sheet. But
  its `visited` set lets each place be expanded only once, so the search ends.
  The danger comes afterwards. Take `A → B = 1` and `B → A = -2`. The search
  ends with `prev[A] = B` and `prev[B] = A`, and `build_path` then goes round
  forever. The distances cannot be trusted either, because no cheapest route
  exists.
- **The stop count is wrong.** `A → B → C → D` has three roads, but only two
  stops in between, B and C. It fits a budget of two stops. The example works if
  the budget is **one** stop: then only `A → X → D` fits.
- **Two estimates improve in the practice graph, not one.** Answer 2 names D,
  which goes from 8 to 5. E also improves, from 10 to 7. Answers 3 and 4 do show
  that.
- **Negative edges can give a wrong answer. They do not always.** The kit's own
  example really is wrong: it reports 3 where the true cost is 2.
- **The practice drawing is hard to follow.** Use the list of seven roads below
  it.
- **MiMo's account does not match the kit everywhere.** It describes an origin
  story, a cheap navigator with a notepad and a stamp, a café and a pineapple
  pizza joke. None of them is in this kit. They may come from an earlier version
  that we do not have. We did not check the origin story, or the remark that the
  code "survived review".

## Original: the question

<!-- markdownlint-disable -->
<!-- original question: start -->
Can you explain me the Dijkstra’s Algorithm (DSA algorithm) so funny and humorously so I could understand it easily
<!-- original question: end -->
<!-- markdownlint-enable -->

## Original: the study kit

<!-- markdownlint-disable -->
<!-- original kit: start -->
# Dijkstra's Algorithm — Final Study Kit

## The one-liner

> **Always finalize the unsettled node whose total cost from home is smallest, then let it pitch better prices to its neighbors.**

Not "cheapest next step" — cheapest **total from the source**. That distinction is what makes the greedy choice provably safe.

---

## Why it works

Every road costs **≥ 0**. So once the smallest tentative distance pops out of the queue, no future path can beat it — anything discovered later has to *travel further first*, which only adds cost. That node is **final**. This is the entire proof obligation; everything else is bookkeeping.

The update step is called **relaxation**: it *relaxes* a loose upper bound into a tighter one.

---

## The Algorithm

```
1. dist[start] = 0, everything else = infinity.  prev[*] = None.
2. Push (0, start) into a min-heap.
3. While the heap is not empty:
     a. Pop the smallest (cost, u). Skip if already visited.
     b. Mark u visited.  ← final
     c. For each edge u→v with weight w:
          if cost + w < dist[v]:
                dist[v] = cost + w
                prev[v] = u
                push (dist[v], v)     ← lazy: old entry becomes stale
4. Reconstruct the route by backtracking prev[].
```

The stale-entry skip is doing real work. Decreasing a key *inside* a heap is annoying, so we push a duplicate and ignore the older one later. Called **lazy deletion**.

---

## The Code

```python
import heapq

def dijkstra(graph, start):
    """Single-source shortest path. Assumes non-negative weights.
    Breaks silently on negative edges, hangs on negative cycles."""
    dist = {node: float('inf') for node in graph}
    prev = {node: None for node in graph}
    dist[start] = 0

    pq = [(0, start)]
    visited = set()

    while pq:
        cost, u = heapq.heappop(pq)
        if u in visited:
            continue              # stale entry — ignore
        visited.add(u)            # u is now FINAL

        for v, weight in graph[u].items():
            new_cost = cost + weight
            if new_cost < dist[v]:
                dist[v] = new_cost
                prev[v] = u
                heapq.heappush(pq, (new_cost, v))

    return dist, prev


def build_path(prev, dist, target):
    if dist[target] == float('inf'):
        return None               # unreachable
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]
```

---

## Worked Example

```
        1
   A ------- B
   |         |
  4|         |1
   |         |
   C ------- D
        1
```

| Settled | A | B | C | D | Event |
|---------|---|---|---|---|-------|
| — | **0** | ∞ | ∞ | ∞ | Seed |
| A | 0 | **1** | **4** | ∞ | Relax A's neighbors |
| B | 0 | 1 | 4 | **2** | B is cheapest (1 < 4) → D = 1+1 = 2 |
| D | 0 | 1 | **3** | 2 | **Relaxation moment:** C drops 4 → 3 through D |
| C | 0 | 1 | 3 | 2 | Done |

That 4 → 3 is the star of the show: an already-priced node getting cheaper *before* it settles. Same mechanism as `prev` flipping.

Shortest A→D is **2** (`A→B→D`), not the visually obvious `A→C→D` at 5.

---

## Complexity

| Structure | Time | Space | Use when |
|-----------|------|-------|----------|
| Array | `O(V²)` | `O(V)` | Dense graphs |
| Binary heap | `O((V + E) log V)` | `O(V + E)` | Default choice |
| Fibonacci heap | `O(E + V log V)` | `O(V + E)` | Theorems, not production |

| Density | Array | Heap | Winner |
|---------|-------|------|--------|
| Sparse (`E ≈ V`) | `O(V²)` | `O(V log V)` | **Heap** |
| Dense (`E ≈ V²`) | `O(V²)` | `O(V² log V)` | **Array** |

The array's `O(V²)` ignores `E` entirely. The heap pays `log V` **per edge**, and dense graphs have the most edges there are.

---

## When It Breaks

### Negative edges — silent corruption

```
A → B = 2      B → D = 1
A → C = 4      C → B = -3
```

| Settled | A | B | C | D | Event |
|---------|---|---|---|---|-------|
| A | 0 | 2 | 4 | ∞ | |
| B | 0 | 2 | 4 | **3** | D = 3 |
| D | 0 | 2 | 4 | 3 | **D is settled. Never revisited.** |
| C | 0 | **1** | 4 | 3 | `4 + (−3) = 1 < 2` — B drops, but B is in `visited` |

True answer to D: `4 − 3 + 1 = **2**`. Algorithm returns **3**.

And it's genuinely nasty: `build_path` returns `[A, C, B, D]`, which costs 2, while `dist[D]` claims 3. **The route and its own price tag disagree.** No exception, no warning — just confident nonsense.

**Fix:** Bellman-Ford (`O(V·E)`) or Johnson's for all-pairs.

### Negative cycles — infinite loop

Every improvement triggers a push, so the heap never empties. The `visited` skip discards them but never stops new ones.

### Constrained by stops — plain Dijkstra is wrong

Greedy settling can lock in `A→B→C→D` at 4 (3 stops) and never discover `A→X→D` at 6 (1 stop), the only route that fits a 2-stop budget.

**Fix:** state = `(node, stops_used)`, or level-by-level Bellman-Ford for exactly `K + 1` rounds.

### Unweighted "fewest hops" — use BFS

Degrees of separation is an unweighted graph. BFS is `O(V + E)`, needs no heap, and is the right tool.

---

## Practice Graph — 5 nodes, 7 roads

```
   3        1 A ----> B ----> C
   ^      \     ^    |
   |8      \2   |1   |6
   |        \   |    v
   v         v  |   E
   D ----------> \-/
          2 --------> E
```

```
A→B = 3   A→D = 8
B→C = 1   B→D = 2
C→E = 6
D→C = 1   D→E = 2
```

1. What is `dist[E]`, and via what route?
2. Which node's price improves after first discovery, and by how much?
3. Which two entries come out of the heap stale?
4. Where does `prev[E]` point, and why is that interesting?

**Answers:**
1. **7**, via `A→B→D→E` — beats `A→D→E` (10) and `A→B→C→E` (10).
2. **D**, from 8 → 5 through B.
3. `(8, D)` and `(10, E)`.
4. `prev[E] = D`. E was first reached from C at 10, then **re-parented** when D settled and undercut it — the exact `prev` flip from the bug case, except here it happens *before* settling, which is why it works.

---

## Cheat Sheet

| Question | Answer |
|----------|--------|
| Type | Greedy |
| Solves | Single-source shortest path |
| Default structure | Min-heap |
| Time | `O((V + E) log V)` heap · `O(V²)` array |
| Array wins when | Dense, `E ≈ V²` |
| Space | `O(V + E)` |
| Key operation | Relaxation |
| Why it's safe | Non-negative weights ⇒ smallest tentative distance is always final |
| Negative weights | **No** — Bellman-Ford |
| Negative cycles | Infinite loop |
| Fewest hops | BFS |
| Constrained by stops | Modified state / Bellman-Ford rounds |
| Route reconstruction | Backtrack `prev[]` |
| Pronunciation | DIKE-struh |

---

## The Soundbite

> "It navigates by always committing to the route that is cheapest *from home*, not the cheapest next turn. It never looks back — which is a virtue, but only because nothing can ever get cheaper behind it."
<!-- original kit: end -->
<!-- markdownlint-enable -->

## Original: what MiMo said about its choices

<!-- markdownlint-disable -->
<!-- original account: start -->
Here's the methodology from the first keystroke.

## 1. Decode the real request before writing anything

The ask was "explain Dijkstra **so funny and humorously** so I could understand it easily." Two constraints, and they're in tension. But notice the grammar: *so that* I could understand it easily. Humor is the **delivery vehicle**. Comprehension is the actual goal.

So the design rule became: **never spend a joke on a step the reader has to remember.** Jokes go on asides, names, and personas. The mechanic gets stated plainly. If someone reads only the unfunny parts, they should still learn Dijkstra perfectly.

## 2. Find one metaphor that is *isomorphic* to the algorithm

Not a decorative analogy — one that encodes the correctness argument itself.

The "pathologically cheap navigator" wasn't chosen for laughs. It maps exactly onto the mechanism: *notepad* = `dist[]`, *permanent stamp* = `visited`, and the rule "never explore a new city until it's the cheapest remaining" **is** the greedy-choice invariant. Crucially, the metaphor carries the reason it works: all roads cost ≥ 0, so nothing can ever get cheaper behind you.

If the metaphor doesn't contain the proof intuition, it's a costume. You'll laugh and still not understand.

## 3. Pacing: one idea per band, escalating abstraction

```
Origin story   →  human hook, lowers resistance
Core idea      →  one sentence, memorizable
Analogy        →  the intuition, and the proof sketch in disguise
Step-by-step   →  procedure
Code           →  executable truth
Complexity     →  cost
Failure modes  →  boundaries
Cheat sheet    →  retrieval
Soundbite      →  teach-it-back test
```

Each band is readable in isolation. A reader can stop at any depth and still walk away whole. That's deliberate — nobody reads a reference doc linearly.

## 4. Spend the humor budget where it earns interest

Three safe zones: **personas** (the frugal navigator, the café in Amsterdam), **terminology** ("relaxation" being the least relaxing thing), and **self-aware asides** ("pineapple pizza"). And I front-loaded the origin story because it's *true and genuinely funny* — 20 minutes, no pencil, a Dutch name nobody pronounces right. Real absurdity beats invented absurdity.

## 5. Write real code, not pseudocode

Pseudocode hides the two things that actually break people in interviews: **stale heap entries** and **path reconstruction**. So the Python included `visited` lazy-deletion and `prev`. Cheap insurance, and it's why the code survived review when other parts didn't.

## 6. Pick a worked example where your eyes lose

`A→B→D` at 2 vs. the visually obvious `A→C→D` at 5. That contrast is load-bearing: it proves the algorithm is earning its keep. A symmetric, obvious example teaches nothing — it just confirms intuition you already had.

## 7. Teach the boundary, not just the happy path

Knowing when something *fails* is part of knowing it. The negative-weight section isn't an appendix — it's the other half of the concept. And it's the highest-yield section for exams and interviews.

## 8. Design for retrieval

Tables at the end, because comprehension decays and you need something to screenshot. Plus the **one-line retell** — if you can say it to a friend in one sentence, you own it. That's the real graduation test.

## 9. Answer the next three questions before they're asked

Anticipate: *what's the complexity?* *why not BFS?* *what if weights are negative?* *how do I rebuild the path?* Each one you pre-answer is a thread the reader doesn't have to pull.

\---

**The summary version:** solve the *teaching* problem, not just the *explaining* problem. Explaining is dumping what I know. Teaching is choosing what to say first, what to say next, what to leave out, and what to make stick — and then wrapping it in whatever register makes someone actually read to the end.
<!-- original account: end -->
<!-- markdownlint-enable -->
