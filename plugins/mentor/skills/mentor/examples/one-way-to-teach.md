# The World's Most Paranoid Road Trip

**Optional sample.** Open this only on a request to see the sample. Keep it
closed for ordinary lessons, even on this topic, and for blind work and hints.

The learner's question is verbatim. The lesson is a **substantial adaptation**
of the supplied AI reply. The session record doesn't name the model.

The road trip, map, playful voice and Python functions come from that reply.
So does the trick of letting the bad route turn up again inside the solution.
Most of the prose is new. This version redraws the map, explains the apparent
jump between cities and shows every queue entry. It moves the proof after the
trip, expands the running time analysis and adds a runnable negative-fare
example.

This extended walkthrough illustrates a deep treatment. Choose your own
examples, voice, length and order for the learner's goal.

## The learner's question

<!-- markdownlint-disable-next-line MD013 -->
> Can you explain me the Dijkstra’s Algorithm (DSA algorithm) so funny and humorously so I could understand it easily

## Dijkstra's algorithm

You're in city **A**. You have a map and one burning question. *How long does
it take to get from A to every other city?* Every city. Because you're that
kind of person.

Dijkstra's algorithm is what happens when a very paranoid road-tripper
refuses to trust a travel time until it's the cheapest one still up for
debate. There's a catch right up front. Every road must have a fixed,
**non-negative** cost. Zero minutes is fine. Minus two minutes and we need to
have a little chat with your car.

Here's our map. It's made up, so nobody can be late because of it. Every road
takes the same time in both directions.

```text
A---1---C---2---D
|       |       |
2       5      100
|       |       |
B---2---E---3---F
```

All seven roads in minutes, in case you don't trust my drawing skills.
**A–B 2, A–C 1, B–E 2, C–D 2, C–E 5, D–F 100, E–F 3.**

This map is a **graph**. Each city is a **vertex** (also called a node).
Each road is an **edge**. Its travel time is its **weight**. A **path**
follows roads from one city to another. Its **length** here is the sum of
the minutes on those roads.

We want the smallest total from one starting city (the **source**) to each
city. That's the **single-source shortest path** problem (SSSP).

## First, watch the obvious idea crash

Let's try to reach F. "Always take the quickest road to a neighbour I haven't
visited yet." This **nearest-neighbour** rule is greedy. We take what looks
best right now.

1. From A, pick C. One minute beats two.
2. From C, pick D. Two more minutes beat five. Three minutes so far.
3. From D, the only unvisited neighbour is F. That'll be another **100**
   minutes. Thank you for travelling with us.

Total for A → C → D → F is 1 + 2 + 100 = **103 minutes**.

Meanwhile, A → B → E → F takes 2 + 2 + 3 = **7 minutes**.

We saved a minute on the first road and arrived 96 minutes late. Both routes
take three roads. Counting roads alone won't save us either. We could try
every path that never repeats a city, but the number of those paths can grow
exponentially. Imagine doing that with millions of intersections.

So the job is to **be greedy, but only when being greedy is provably safe.**
We'll compare whole trips from A.

## Three lines of stubbornness

Put the car keys down. Get a whiteboard.

- Write the best total you've found so far for each city, its **tentative
  distance** `dist[city]`. Every finite number on the board comes from a
  real route. It might still get beaten.
- Start with `dist[A] = 0`. Give everyone else `∞`, meaning "haven't found
  a route yet".
- When you find a better way into a city, remember where you came from in
  `prev[city]`. You'll want directions when you finally get in the car.

Here's the algorithm.

1. **Settle** the unfinished city with the smallest finite total. Settling
   a city means declaring its distance final.
2. **Relax** each road out of that city. Try adding the road's time to the
   total you just settled. If that beats the neighbour's number, lower it
   and change its `prev` to point back to this city.
3. Repeat until no unfinished city has a finite total. Any city still at
   `∞` is unreachable from A.

Why trust the smallest? Once A is settled, every rival trip to an unfinished
city has to enter unfinished territory somewhere. We've already tried every
road out of the finished cities. So the board offers a way to that first
unfinished city at least as cheap as the rival's trip so far. Our smallest
guess is at least as good as that offer. And the rival still has to finish
the trip, adding zero or more minutes.

## Watch it run on the map

Since you said DSA, here's where the data structure meets the algorithm.
A **priority queue** is a to-do list with a bouncer. Throw in slips marked
`(minutes from A, city)` in any order. The bouncer always hands you the
smallest number first. Taking a slip out is called a **pop**.

Start with `(0, A)`. Write a fresh slip for each improvement. The bouncer
refuses to rummage around for the old one. The board gets one number per
city. The queue can hold several slips for that city.

- If the number you pop matches the board, the slip is **current**. Settle
  the city and try its roads.
- If it's higher, the slip is **stale**. Bin it.

### Steps 1 and 2, in slow motion

We pop A at 0 and settle it. The two roads give us B at 2 and C at 1.
Out comes C at 1. We settle C and try all three roads.

- Back to A costs 1 + 1 = 2. Can we beat 0 with 2? A bold proposal. Rejected.
- Going on to D costs 1 + 2 = 3. That beats ∞. Write 3 and remember C.
- Going on to E costs 1 + 5 = 6. That beats ∞ too. Write 6 and remember C.

### Step 3, in which nobody teleports

The next city is **B at 2**. But there's no road from C to B!

Good thing we left the keys on the table. We haven't driven to C. We're
comparing A → B at 2 with A → C → D at 3 and A → C → E at 6. All three trips
start at A. The order we do the sums in is different from the route we drive.

We settle B. Back to A costs 2 + 2 = 4. We already have 0. The same total
gets us to E, where 4 beats 6. Cross out 6 and write 4. Change `prev[E]`
from C to B. The old slip for 6 is still in the queue.

### Steps 4 and 5, the trap

We settle D at 3, just ahead of E at 4. Try both roads.

- Back to C costs 3 + 2 = 5. We already have 1. Pass.
- On to F costs 3 + 100 = **103**. That beats ∞. Write 103 and remember D.

Oh dear. Dijkstra has found **exactly the same lousy trip** we took earlier.

Does it panic? No. Does it commit? **No.**

Settling D makes the time to **D** final. The 103 for F is still in pencil.
E at 4 is waiting right there. We settle E and try all three roads.

- Back to B costs 4 + 2 = 6. We already have 2.
- Back to C costs 4 + 5 = 9. We already have 1.
- On to F costs 4 + 3 = **7**. Goodbye, 103. Change `prev[F]` from D to E.

### Step 6, after a small administrative delay

Out comes `(6, E)`. The board says 4. Into the bin it goes.
Then we pop `(7, F)` and settle F. If F is all you care about, you can stop
on that first **current** pop of F. Stopping when you first *found* F would
have cost you 96 minutes. Everything still sitting in the queue becomes
somebody else's problem.

For the full run we try both roads out of F. Going back to D would cost
107 and going back to E would cost 10. Neither improves the board. We pop
and discard `(103, F)`.

Here's the whole paper trail. Each row shows the board and **all** the slips
left after that action, sorted here for reading. We number the settlements
from 1.

| Step | Action | Improvements | Queue left (minutes, city) | Minutes from A to A, B, C, D, E, F |
| --- | --- | --- | --- | --- |
| 0 | Start | — | (0, A) | 0, ∞, ∞, ∞, ∞, ∞ |
| 1 | Settle A (0) | B ∞→2, C ∞→1 | (1, C), (2, B) | 0, 2, 1, ∞, ∞, ∞ |
| 2 | Settle C (1) | D ∞→3, E ∞→6 | (2, B), (3, D), (6, E) | 0, 2, 1, 3, 6, ∞ |
| 3 | Settle B (2) | E 6→4 | (3, D), (4, E), (6, E) | 0, 2, 1, 3, 4, ∞ |
| 4 | Settle D (3) | F ∞→103 | (4, E), (6, E), (103, F) | 0, 2, 1, 3, 4, 103 |
| 5 | Settle E (4) | F 103→7 | (6, E), (7, F), (103, F) | 0, 2, 1, 3, 4, 7 |
| — | Skip E (6) | — | (7, F), (103, F) | 0, 2, 1, 3, 4, 7 |
| 6 | Settle F (7) | — | (103, F) | 0, 2, 1, 3, 4, 7 |
| — | Skip F (103) | — | empty | 0, 2, 1, 3, 4, 7 |

Read the settled times down the table. They never decrease. Each new offer
starts with the smallest current time and adds at least zero. Ties are fine.

To get our driving directions, follow `prev` backwards from F. We came from
E, which came from B, which came from A. Turn that around and you get
**A → B → E → F** in **7 minutes**. You may now pick up the keys.

## Why settling the smallest guess is safe

**Optional** for a first trip. Here's the proof you can give in an
interview. Assume all edge weights are non-negative. We claim that each time
we settle a city, its number is the true shortest distance from A.

First, a finite guess can never be **too small**. Zero at A comes from
staying put. Each update takes a real route and adds one real road. So every
finite guess is at least the true minimum.

We can prove the other half by **induction**. Show it for the first city.
Then show that if we're right so far, we're right about the next one too.

**Base case.** Only A has a finite number at the start. No trip costs less
than zero, so settling A at 0 is correct.

**Induction step.** Assume every city settled so far has its exact distance.
Let `u` be the unfinished city with the smallest finite guess. Suppose there's
a path `P` from A to `u` that costs *less* than `dist[u]`.

1. Follow `P` from A to the **first unfinished city** `x`. It might be `u`
   itself. Since A is settled, there's a city `y` just before `x` on `P`.
   That city is settled.
2. When we settled `y`, we tried the road to `x` with weight `w`. So
   `dist[x] ≤ dist[y] + w`. Our exact distance to `y` costs at most what
   `P` spends getting to `y`. Thus `dist[x]` costs at most what `P` spends
   reaching `x`.
3. **Extending this particular path can't reduce the cost so far.** Every
   remaining road adds at least zero. So `dist[x] ≤ length(P) < dist[u]`.
4. We chose `u` because `dist[u] ≤ dist[x]`. Those two inequalities can't
   both hold.

No cheaper path exists. That proves the claim for the next city, and hence
for every city we settle. And if a reachable city were left at `∞` when
we stopped, step 2 would give the first unfinished city on a path to it a
finite guess. We'd still have work to do.

Keep an eye on step 3. A *different* route can absolutely be cheaper.
We just saved 96 minutes that way.

## The whole thing in Python

**Optional.** Run this block as one Python 3 program. Give it a finite
**adjacency list**. Here it's a dictionary with a list of outgoing roads for
each city. Include the source and every destination as keys, even cities
with no way out. List a two-way road at both ends.

Use string names and **non-negative integer weights**. The code assumes
these conditions without checking them. Python uses the names to break ties
between equal times. The strict `<` keeps the first route we find at the
winning cost. We only need one.

Python's `heapq` maintains a **min-heap**. It's a way to keep the smallest
slip ready without sorting the whole pile. Leaving old slips in until they
come out is called **lazy deletion**.

```python
import heapq


def dijkstra(graph, source):
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    pq = [(0, source)]

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue  # stale slip
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def route(prev, dist, target):
    if dist[target] == float("inf"):
        return None
    out = []
    while target is not None:
        out.append(target)
        target = prev[target]
    return out[::-1]


graph = {
    "A": [("B", 2), ("C", 1)],
    "B": [("A", 2), ("E", 2)],
    "C": [("A", 1), ("D", 2), ("E", 5)],
    "D": [("C", 2), ("F", 100)],
    "E": [("B", 2), ("C", 5), ("F", 3)],
    "F": [("D", 100), ("E", 3)],
}

dist, prev = dijkstra(graph, "A")
print(dist)
print(route(prev, dist, "F"))
```

You get the board and your driving directions.

```text
{'A': 0, 'B': 2, 'C': 1, 'D': 3, 'E': 4, 'F': 7}
['A', 'B', 'E', 'F']
```

The `if nd < dist[v]` block is relaxation. The stale check explains the two
skips in the table. With non-negative weights the first current pop settles
the city. The proof tells us its number can never improve again, so we can
do without a separate set of settled cities.

The `route` function returns `None` for an unreachable city. For a reachable
one it reverses the chain of predecessors in `prev`. Using `float("inf")`
leaves room for any finite integer cost. A fixed marker like `10**18` must
exceed every shortest distance you need. An airport shuttle that actually
costs that much wouldn't even pass the `<` test.

## Where Dijkstra breaks

Let's break it on purpose. This time the roads are **one-way**. Think of the
costs as fares. The last road offers a refund of 2.

```text
S ----1----> A
|            ^
2            |
v            |
B ---(-2)----+
```

From S, the direct fare to A is 1. Going through B costs 2 + (−2) = **0**.
The true distances are S at 0, B at 2 and A at 0.

Run the version that **refuses changes to settled cities**.

1. Settle S at 0. Write 1 for A and 2 for B.
2. Settle A at 1. If we stop here for target A, we report **1**.
3. Even if we go on, settling B at 2 gives an offer of 0 for A that this
   version refuses. It still reports **1**. The right answer is **0**.

Step 3 of the proof just fell through the floor. On the cheaper path,
the first unfinished city when we pick A is B. Its 2 looks too expensive.
Then the rest of that very path *subtracts* 2. One negative edge is enough
to lose the guarantee. Zero is perfectly safe.

**Optional.** What does the Python above actually do? After the first block,
try the same three fares, deliberately breaking the non-negative weight rule.

```python
fares = {"S": [("A", 1), ("B", 2)], "A": [], "B": [("A", -2)]}
cost, before = dijkstra(fares, "S")
print(cost["A"], route(before, cost, "A"))
```

```text
0 ['S', 'B', 'A']
```

It pops A at 1, then B at 2. It accepts the improvement and pops A **again**
at 0. There's no early return and nothing forbids a second visit. This run
gets the right answer, but we've lost both finality and the usual time bound.

A **negative cycle** is a loop with a total cost below zero. If you can reach
one from the source, this Python loop with integer costs keeps finding cheaper
trips and never finishes. A destination has no finite cheapest fare if you
can go from the source around that loop as many times as you like and then
reach the destination. That loop can't lower the fare to a city you can't
reach from it.

## What does it cost?

**Optional.** For an interview, let V count vertices and E count edges.
Assume at least two vertices, non-negative weights and adjacency lists.
Count arithmetic, comparisons and dictionary access as constant-time
operations. Count each two-way road once. Looking at it from both ends
only doubles the work.

We can scan all V cities to find the minimum each time. Or we can pay a
little each time we change the queue to keep its minimum handy. An **indexed**
heap tracks each city's position so we can lower its number in place. That
operation is called **decrease-key**.

| How we pick the minimum | Time for one source | Why |
| --- | --- | --- |
| Scan the board | O(V² + E) | At most V scans of V cities, plus the roads |
| Indexed binary heap | O((V + E) log V) | At most V removals and E decreases, each costing O(log V) |
| Lazy binary heap (our code) | O(V + E log(E + 1)) | Initialise V entries, then one new slip per improvement |
| Fibonacci heap | O(E + V log V) amortized | Over the whole run, budget O(1) per decrease and O(log V) per removal |

For the Python bound, each reachable city has its roads scanned once.
Each strict improvement pushes a slip. Even counting discarded slips we
push and pop only O(E + 1) times. Each push or pop can move a slip through
the levels of this binary heap. The number of levels grows logarithmically
with the heap size.

On a **simple graph** (no loops or parallel edges), E is at most V². So we
can write the time bound for both binary heaps as **O((V + E) log V)**.
On a connected undirected simple graph, E ≥ V − 1, so **O(E log V)** works
too. With many parallel roads even two cities can fill a lazy heap. Offer
fares in decreasing order and every fare gets a slip.

The adjacency lists take O(V + E) space. The two dictionaries take O(V).
The indexed heap holds at most V entries and the lazy one takes O(E + 1)
space. Total space for the program is **O(V + E)**. Rebuilding one route
takes time and space proportional to the number of cities on it.

A **dense** graph has on the order of V² edges. Scanning in O(V²) can be
a good deal there. An **adjacency matrix** stores a cell for every pair of
cities. That costs O(V²) space even when most cities have no direct road.
The fancy Fibonacci heap has a lovely bound, but the bookkeeping is a
harder sell than a binary heap.

## Things people mix up

**Optional.** The right choice depends on what you want to minimise.

- **Fewest roads.** Breadth-first search (BFS) uses a first-in, first-out
  queue. It visits cities in layers of one more road each. When every road
  costs 1, those layers also give the cheapest totals. Our trips of 7 and
  103 minutes tie on road count. So does A → C → E → F at 9 minutes. BFS
  could hand you any of the three.
- **Cheapest network.** Prim's algorithm picks the cheapest edge joining
  the tree so far to a new city. On a connected undirected graph it builds
  a minimum spanning tree. That connects every city without cycles at the
  lowest total cost. Dijkstra picks the cheapest *whole trip from the source* to
  an unfinished city. Look at our map after A and C. Prim can take C–D at
  2 in a tie with A–B. Dijkstra picks B because 2 beats 1 + 2.
- **One target or all of them.** With non-negative costs you can stop at
  your target's first current pop. Run to completion for all distances from
  the source. One-way roads, two-way roads, loops back to the same city and
  multiple roads between a pair all work.
- **Negative edges.** For one source, Bellman–Ford tries all the roads
  repeatedly. It can detect negative cycles reachable from that source.
  Budget O(VE) time plus O(V) to set up.
- **Every pair of cities.** With non-negative weights you can run Dijkstra
  from each source. With negative edges but no negative cycles, Johnson's
  algorithm uses Bellman–Ford to adjust the weights so they're non-negative.
  It runs Dijkstra from each city and converts the totals back.
  Floyd–Warshall considers each city in turn as a possible intermediate
  stop for every pair. That takes O(V³) time.

Edsger Dijkstra published the algorithm in 1959. Routers using Open Shortest
Path First (OSPF) use it to compute shortest paths through a network. In
maps and games you may meet **A\***, which also uses an estimate of the
remaining cost to guide the search towards a goal. With a zero estimate it
chooses by distance so far, just like Dijkstra. Road planners can also
precompute shortcuts with **contraction hierarchies** to speed up later
queries.

## A short interview recap

With fixed non-negative weights, start the source at 0 and the rest at ∞.
Repeatedly settle the smallest finite unfinished distance and relax outgoing
edges. Keep predecessors for directions.

After the source, every rival path must enter unfinished territory. We've
tried that crossing. Getting there already costs at least our smallest
guess. Extending that path can't cut the cost.

On a simple graph with V vertices (at least two) and E edges, the binary
heap version takes O((V + E) log V) time. Negative edge? Try Bellman–Ford.

**TL;DR** — too long, didn't relax.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
