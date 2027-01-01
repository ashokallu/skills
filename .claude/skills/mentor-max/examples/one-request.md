# One random request from a log

## Learner

> I had a coding interview question that I couldn't solve. Imagine we receive
> requests one at a time from a huge log file. We need to pick one request
> randomly so every request has an equal chance. We don't know how many
> requests there are, we can read the file only once, and we can't store them
> all.
>
> I suggested keeping the first request and flipping a coin every time a new
> one arrives to decide whether to replace it. The interviewer said that was
> biased. I understand the programming part, but I'm weak at probability. Can
> you explain why my idea fails and how I could have figured out the right
> solution myself? No code yet, please.

## Mentor

Your coin flip works perfectly for the first two requests. The problem starts
when the third request arrives.

Let's call them A, B and C.

When A arrives, you keep it. There's nothing else to choose from.

When B arrives, you flip a fair coin. You either keep A or replace it with B.
Each now has a 50% chance of being selected.

So far, everything is fair.

Now C arrives. You flip another coin.

C immediately gets a 50% chance of being selected.

But what has to happen for A to survive?

- A had to survive the coin flip when B arrived. That had a probability of
  $1/2$.
- A must also survive the coin flip when C arrives. That has another
  probability of $1/2$.

Both things must happen. With independent coin flips, the probability is:

$$
\frac12\times\frac12=\frac14
$$

B has the same problem. It had a 50% chance of being selected before C
arrived, and it has a 50% chance of surviving C.

Here's where that leaves us.

| Request | Chance of being selected after C arrives |
| --- | ---: |
| A | 25% |
| B | 25% |
| C | 50% |

C is twice as likely to win as either of the others.

And if another request arrives, C will lose half its chance too. The newest
request always gets half the available probability, however many requests came
before it.

That's why your interviewer called it biased.

The useful part of your idea is that **you only need to keep one request**. We
can keep that part. We just need to change how often we replace it.

### Work backwards from what fair would mean

Imagine the file ends immediately after C.

There are three requests. Each should have a $1/3$ chance of being selected.

C has only one opportunity to enter your selection. That's the moment it
arrives.

So give C exactly a $1/3$ chance of replacing whatever you hold.

For the other $2/3$ of the time, keep your existing selection.

Let's check what happens to A.

Before C arrived, A had a $1/2$ chance of being selected. Now it has a $2/3$
chance of surviving the arrival of C.

$$
P(\text{A survives})=\frac12\times\frac23=\frac13
$$

B gets the same chance.

| Request | Chance of being selected after C arrives |
| --- | ---: |
| A | $1/2 \times 2/3 = 1/3$ |
| B | $1/2 \times 2/3 = 1/3$ |
| C | $1/3$ |

We've fixed it.

Now D arrives. There are four requests, so D deserves a $1/4$ chance.

The existing selection survives with probability $3/4$. Each earlier request
already had a $1/3$ chance of being selected.

$$
\frac13\times\frac34=\frac14
$$

All four requests now have exactly the same chance.

You can probably see the rule emerging.

**When the $n$th request arrives, replace your current selection with
probability $1/n$.**

You could implement that by drawing a random integer from 1 through $n$, with
each integer equally likely. Replace your selection only if you draw 1.

- First request — draw from 1 to 1. You always keep it.
- Second request — draw from 1 to 2. Replace with probability $1/2$.
- Third request — draw from 1 to 3. Replace with probability $1/3$.
- Hundredth request — draw from 1 to 100. Replace with probability $1/100$.

You never need to know how long the file will be. You only need to know how
many requests you've seen so far.

This algorithm is called **reservoir sampling**. We're using the version that
keeps a single item.

### Why you can trust it for a million requests

We've checked three and four requests. An interviewer might reasonably ask how
you know it works for every possible file length.

The property we want to preserve is that every request seen so far has the
same chance of being selected.

Assume we've already done that successfully for $n-1$ requests.

Each earlier request currently has probability:

$$
\frac{1}{n-1}
$$

The new request arrives. We select it with probability $1/n$.

That means we keep the existing selection with probability:

$$
1-\frac1n=\frac{n-1}{n}
$$

So the chance that any particular earlier request remains selected is:

$$
\underbrace{\frac{1}{n-1}}_{\text{it was selected}}
\times
\underbrace{\frac{n-1}{n}}_{\text{we keep it}}
= \frac1n
$$

The new request also has probability $1/n$.

Everyone has the same chance again.

We know the rule works for the very first request. We've just shown that
whenever it's fair before the next request, it stays fair afterwards. That
covers any positive number of requests.

This way of proving something is called **mathematical induction**. You
establish a starting case and show that the same property survives the next
step.

### How you could have discovered it in the interview

The detail I would pay attention to is that you don't know when the file ends.

Imagine someone can stop the stream after any request and immediately ask for
your answer.

After two requests, your choice must already be fair among two. After three,
it must already be fair among three.

That gives you a much smaller problem to solve.

You have a fair selection from everything you've already seen. One new item
arrives. How much of the probability belongs to that new item?

One share out of all the items now present.

The rest belongs to the previous selection, which already distributes its
share fairly among the earlier items.

That's where $1/n$ comes from. You can derive it even if you've forgotten the
name of the algorithm.

The solution reads each request once. For $n$ requests, it takes $O(n)$ time
under the usual assumption that each random draw and selection update takes
constant time. It keeps one selected request and a counter, so it uses $O(1)$
extra storage in the usual interview model, assuming a request and the counter
fit in a constant number of storage units.

Two details are worth settling with an interviewer.

- If the file is empty, there's no request to select.
- If the same user made ten requests, those are ten separate opportunities.
  Choosing a random **user** would be a different problem.

If I were explaining your solution aloud, I'd say:

> “I want my selection to be fair even if the stream stops right now. When the
> next request brings the count to $n$, I give it a $1/n$ chance of replacing
> my current selection. Each earlier request had a $1/(n-1)$ chance and
> survives with probability $(n-1)/n$, which leaves it with exactly $1/n$ as
> well. I only need the selected request and the running count.”

You were already holding the right amount of information. The step you needed
was to let the probability change as the number of requests grows.
