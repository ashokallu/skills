# Which wall can we give up?

**Learner:** *I can code the "container with most water" problem because I
memorised "move the shorter side". But when an interviewer asks why that's
safe, I just wave my hands. Aren't we skipping loads of pairs? Explain it
properly please, and give me something short I can remember. I'll be asked
variations. No quiz.*

You are skipping loads of pairs. It's safe because every pair you skip cannot
beat one you measured.

Take walls of height `[2, 7, 3, 8, 5]`, one step apart. Two walls hold water
up to the shorter one, so the amount is **shorter height × distance**.

Start at the two ends, 2 and 5. They are 4 apart, so they hold 2 × 4 = 8.

Now look at the wall of height 2. Could it do better with any other partner?
Every other partner is closer, so the distance shrinks. A taller partner
doesn't help either, because the water still spills over the 2. Its remaining
pairs hold 6, 4 and 2. They can't beat 8, so you can throw out the wall and
all its pairs without measuring them.

You can't say that about the 5. The 2 was holding it back, and it might do
better with someone else. It does:

| Left | Right | Distance | Water | Throw out |
| ---: | ---: | ---: | ---: | --- |
| 2 | 5 | 4 | 8 | the 2 |
| 7 | 5 | 3 | **15** | the 5 |
| 7 | 8 | 2 | 14 | the 7 |
| 3 | 8 | 1 | 3 | the 3, and we're done |

The answer is 15. Had you moved the taller side each time, you'd have measured
8, 6, 4 and 2, and answered 8. You'd have kept the wall that had nothing left
to offer and thrown away the ones that did.

The same argument works at every step. The shorter wall is currently paired
with the farthest wall still in play. Any other remaining partner is closer
and can't raise the water above that shorter wall. So **the shorter wall has
just had its best remaining chance**. Once every wall but one has been thrown
out, each pair was either measured or was no better than a measured one.
Nothing better slipped past.

If the two walls are equal, you can move either. Both are at their limit, so
the argument covers both.

Each measurement removes one wall. That makes n − 1 measurements for n walls,
so O(n) time and O(1) extra memory. Checking every pair would take O(n²).

For variations, don't carry "move the shorter side" with you. Carry the
reason, and see whether it survives.

**It survives in a different form** when you look for two numbers in a sorted
list that add up to a target. Take `[2, 5, 9, 14]` and 19. The ends give
2 + 14 = 16, which is too small. The 2 already had the largest partner available,
so it can't reach 19 with anyone. Throw it out. Next, 5 + 14 = 19. Here you
drop the smaller number because the *sum* is too small. If it were too big,
you'd drop the larger one.

**It breaks** if the score becomes *(sum of the heights) × distance*. Try
`[1, 1, 9, 2]`. The ends score (1 + 2) × 3 = 9. The old rule throws out the
first 1 and goes on to find 11 at best. But that first 1 with the 9 scores
10 × 2 = 20. The shorter side no longer limits the score, so a taller partner can
make up for the lost distance. The right to discard it is gone.

In the interview, you could say:

> "I move the shorter side because it has just had its best remaining chance.
> Every other partner still in play is closer, and the water still can't rise
> above that wall. So I can discard all its remaining pairs."

And the short version to remember:

> **Throw out an end only when it has had its best remaining chance.**

If you can't explain why an end has had its best remaining chance, two
pointers may be the wrong tool, or you may be moving the wrong side.
