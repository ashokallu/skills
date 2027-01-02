# Why does LangGraph exist?

**Optional example.** This is one way to answer. Borrow whatever helps.
Feel free to take a different approach, use a different example or skip
the story entirely if that would teach this learner better.

## Learner

> what was the necessity for the Langgraph after all, what caused its
> birth and why and how are the AI applications using it after all and
> what would world look like if the Langgraph didn't have existed at all ?

## Mentor

### “Yes.” To what, exactly?

On Monday you ask a shop's AI assistant, “My parcel never arrived.
Can I get my €120 back?” It finds your order, checks the policy and
says, “I've asked my manager.”

On Tuesday the manager clicks **Yes**. The shop replaced the server
overnight. The new one can read your entire conversation.

What should it do with that click?

Imagine two versions of Monday. In one, the assistant sent a request
for €120 to the manager. In the other, it sent a request for €110
because it misread the amount. **You see exactly the same chat.**
Would you trust the program to send €120 in both cases?

The shop needs a record of the exact request the manager saw. It
needs to know where work stopped and which action that approval permits.
That's the difference between **conversation history**
(what we said) and **execution state** (what we've done and what's
pending).

**LangGraph lets developers decide which steps an AI application can
take, when it can go back and where it must wait.** With storage set
up, the application can pick up the same job later. To see why anyone
bothered to build a library for that, go back to Monday.

### The first thing that went wrong was the search

Our shop has a simple policy bot. Ask about a “missing delivery” and
it finds the right article. A language model reads it and explains the
policy. That works nicely until you type “lost parcel” and the search
turns up nothing useful.

A developer could give the bot two chances. This Python sketch assumes
the shop's search returns the right policy or `None`. The second search
uses different words.

```python
def answer(search, explain, ask_staff):
    for query in ("lost parcel", "missing delivery"):
        policy = search(query)
        if policy is not None:
            return explain(policy)
    return ask_staff()
```

There's a catch. A real search might return the policy for *damaged*
parcels. The search succeeded, but it answered the wrong question.
The shop needs to check that the policy applies before accepting it.

For a quick lookup, I'd happily keep the loop. Even a bot that takes
action can use one if it can finish the job in a single request.
In our fictional shop, an eligible refund up to €100 can go straight
through. Anything larger needs a manager. If neither search finds an
applicable policy, a staff member must investigate.

A model might be excellent at guessing that “lost parcel” means
“missing delivery”. Why give it the same discretion over whether
€120 needs approval? We want freedom in one part of the loop and
a firm rule in another.

### Why the LangChain team built it

By [early summer 2023][origins], the team was hearing two complaints.
Developers could get started quickly with LangChain's ready-made
building blocks, then struggle to adapt them or make them reliable.

A **chain** could split work into branches and bring the results
back together. What was awkward was drawing an arrow *back* to an
earlier step. LangChain also had an **agent** loop. A model could
choose a tool, inspect its result and decide what to do next.
That loop already existed. Developers wanted to change its rules.

In their [January 17, 2024 introduction][launch], the team used the
very problem we just hit. What if the first search finds poor evidence
and the application needs to try again? They made **cycles**, paths
back to an earlier step, easy to build into a custom loop. That helps
explain the “Graph” in the name.

Now stretch the loop across two working days. A running Python function
keeps its place in the server process's memory. When that process exits,
its place is gone. How will Tuesday's server know where to pick up?

We could save the refund request, the amount and `waiting_for_manager`
in the shop's database. That might be enough. But suppose you cancel
the request overnight. The manager still has Monday's email and clicks
**Yes**. Should the shop act on it?

That click can move a waiting request to “ready”. A cancelled request
stays cancelled. We've just designed a **state machine**. It spells out
what each event can change given the current state.

We can write those rules ourselves. LangGraph lets us put the paths
in one place and save progress between steps. In a [later design
account][design], engineer Nuno Campos explains why those stopping
points matter for long jobs.

### Put the shop's rules where you can see them

A **graph** connects steps called **nodes** by routes called **edges**.
Each node runs a function. Follow the arrows from Search for a request
that stays open. Only one route goes round again.

```text
              try different words
            +----------------------+
            v                      |
Start --> Search -- first miss ----+
            |
            +-- second miss ------------------> Staff investigation
            |
            +-- policy found, up to €100 ------> Ready to issue
            |
            +-- policy found, over €100 -------> Manager review
                                                    | yes --> Ready to issue
                                                    | no  --> Declined
```

The last label on each path is an outcome. Both routes to “Ready
to issue” stop before money moves. The drawing describes the program
around the model. You can change the model without changing the €100 rule.

How does Search know whether it just missed for the first or second
time? The steps share a working record called **state**. Each step
reads the values it needs and returns what changed. The program uses
the updated record to [choose the next step][graph].

| Point in case R42 | Amount | Searches made | Limit found | Next action |
| --- | ---: | ---: | ---: | --- |
| Order checked | €120 | 0 | Unknown | Search for “lost parcel” |
| First miss | €120 | 1 | Unknown | Search for “missing delivery” |
| Policy found | €120 | 2 | €100 | Ask the manager |
| Manager says yes | €120 | 2 | €100 | Stop at ready to issue |

Change just €120 to **€80**. Both searches still run. The second
finds the very same policy. This time the manager never hears about
it. If both searches miss, even €80 goes to staff. An unknown limit
gives the bot no authority to approve anything.

### What happens to Tuesday's “Yes”?

The shop assigns this request a stable identifier, **R42**. It keeps
your other refund, R43, separate even though you're the same person.
A **thread** groups saved progress across runs. Our shop uses the
request ID as its `thread_id`.

A [checkpointer][save] saves snapshots of the work. Here it writes
to SQLite, a database in a file. The shop keeps the file on storage
the replacement server can reach. Lose the only copy and Tuesday's
server loses R42.

At the approval step the program calls [`interrupt()`][pause] with the
question for the manager. The application gets the question back and can exit.
Here's what crosses the overnight gap.

```text
Monday    process 1 --> saves R42 in SQLite --> exits
                               |
                         €120, review pending
                               |
Tuesday   process 2 --> loads R42 from SQLite --> resumes with yes
```

Something outside the graph has to start that second process.
In the shop, a handler for the manager's click would check who clicked,
confirm R42 is still waiting and match the approval to the unchanged
request before resuming it. If the saved amount says €110 and the order
calls for €120, the approval doesn't cover the correction. Get fresh
approval.

What did LangGraph save? The limit it found and the pending review.
The exact spot inside Monday's running Python function is gone.
So **the review function starts again from its first line**. When
it reaches the same `interrupt()`, that call returns the manager's
answer. Put an email before the interrupt and you could send it twice.
The searches finished in a different node. The limit stays in place.

### Who actually uses this?

[LinkedIn's engineers][linkedin] describe a bot that turns an employee's
question into SQL, the language used to query a database. The bot can
write a plausible query using a column that doesn't exist. A validator
checks the column names and asks the database to explain how it would
run the query. The errors go to a correction step that can fetch more
information and rewrite the query.

That's a good reason to go round a loop. **The second attempt has
evidence the first one lacked.** A valid query could still count the
wrong customers. Passing that check settles only part of the question.

[LangChain's account of Klarna's assistant][klarna] describes work
on payments, refunds and escalations. Our €100 rule is invented.
The transferable idea is that different requests can require different
people or tools before the assistant can finish the job.

You can even use LangGraph without writing a graph yourself.
[LangChain's agents][agents] run on it. If the standard loop already
fits your job, you can use that higher-level interface. Our shop has
a reason to take direct control. It wants to see that every route to
a €120 refund passes through the manager.

### One more failure, even with a perfect checkpoint

Suppose we connect “Ready to issue” to a payment service. The service
sends €120. Our server dies before it records the receipt. On recovery,
R42 still looks ready to issue.

The checkpoint is accurate about what the program saved. The payment
service knows something the checkpoint doesn't. Blindly repeating the
call could turn a €120 refund into €240.

One defence is an **idempotency key**, a stable identifier for one
intended operation. Suppose the service guarantees that repeating the
same request with the same key during its retention window returns
the first result without issuing another refund. Save a key such as
`R42-refund-1` before the first call and reuse it on retry. Generating
a fresh key on each attempt makes two calls look like two refunds.
If the service can't settle that uncertainty safely, check its records
before acting again.

### If LangGraph had never existed

You could still get your €120. What changes is who has to make
Tuesday's click work.

- **One shop with one approval rule.** Save the amount and a
  `waiting_for_manager` status in an orders database. The approval
  handler checks the request and updates the status only if it's
  still waiting. If that's the whole job, this might be the clearest
  design. No general graph required.
- **A team already using a workflow engine.** A system such as
  [Temporal][temporal] can wait for a [message][signal] carrying the
  manager's decision. The team can keep that infrastructure and write
  the search and approval rules around it.
- **A small team building many different assistants.** Imagine writing
  a new way to pause, inspect and resume work for refunds, replacements
  and disputed deliveries. I'd expect pressure to build or adopt a
  shared way to do that. It might look like ordinary functions with a
  saved history. Nobody would have to draw our arrows.

LangGraph offers that team a common way to run the steps. The price
includes maintaining the graph and its stored records. Change the
approval step on Tuesday and you still have to decide what to do
with every case left waiting on Monday.

My test for adopting it would be simple. **Which part keeps changing?**
If it's just €100 becoming €150, change the rule. If every new feature
changes where the application can loop, wait or resume, those paths
have become a substantial part of the product. That's where I'd want
a tool that lets me see and control them.

### Optional · Shut down Python while the manager thinks

This Python 3.12 demo resumes a planned pause. It doesn't test recovery
from an unexpected crash. The shop has checked the order and its
eligibility. Assume the request stays unchanged while it waits.
Use positive whole euros and one operator. Two fixed search phrases
stand in for a model suggesting new words. You play the manager.
The program saves cases in `cases.db` in the current folder. It calls
no model or payment service and does no authentication.

In a fresh folder with [uv][uv] available, create a virtual environment
and install the two packages. These commands use a Unix shell.

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install langgraph==1.3.6 langgraph-checkpoint-sqlite==3.2.0
```

Save this as `refund.py`. Look at `route` first. It decides which arrow
to take. The last block checks for a pending question before trying to
read one.

```python
import sys
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class Case(TypedDict):
    euros: int
    tries: int
    limit: int | None
    outcome: str


def search(case):
    terms = ("lost parcel", "missing delivery")
    query = terms[case["tries"]]
    print("search:", query)
    policies = {"missing delivery": 100}
    return {"tries": case["tries"] + 1, "limit": policies.get(query)}


def route(case):
    if case["limit"] is None:
        return "search" if case["tries"] < 2 else "manual"
    return "review" if case["euros"] > case["limit"] else "ready"


def review(case):
    print("entering review")
    yes = interrupt(f"Approve €{case['euros']}?")
    return {"outcome": "ready" if yes else "declined"}


flow = StateGraph(Case)
flow.add_node("search", search)
flow.add_node("review", review)
flow.add_node("ready", lambda case: {"outcome": "ready"})
flow.add_node("manual", lambda case: {"outcome": "manual review"})
flow.add_edge(START, "search")
flow.add_conditional_edges("search", route)
for step in ("ready", "manual", "review"):
    flow.add_edge(step, END)

case_id, action = sys.argv[1:]
config = {"configurable": {"thread_id": case_id}}
with SqliteSaver.from_conn_string("cases.db") as db:
    app = flow.compile(checkpointer=db)
    before = app.get_state(config)
    if action in ("yes", "no"):
        if not before.interrupts:
            sys.exit("No pending approval")
        request = Command(resume=action == "yes")
    else:
        if before.values:
            sys.exit("Use a fresh case ID")
        request = {"euros": int(action), "tries": 0,
                   "limit": None, "outcome": "searching"}

    app.invoke(request, config)
    after = app.get_state(config)
    if after.interrupts:
        print(after.interrupts[0].value)
    else:
        print(after.values["outcome"])
```

Each command starts a fresh Python process. Run them in order in
the same folder.

```bash
python refund.py R42 120
python refund.py R42 yes
python refund.py R43 80
```

```text
search: lost parcel
search: missing delivery
entering review
Approve €120?
entering review
ready
search: lost parcel
search: missing delivery
ready
```

Look at what repeats for R42. On Monday, Search ran twice because the
first miss sent it back with different words. On Tuesday, the first
line you see is `entering review` again. The interrupted function
restarted. Neither search ran again. Imagine sending an email in
place of that print statement.

R43 reaches `ready` without entering review. Try `python refund.py R43 yes`
and the program stops with `No pending approval`. It has nothing to resume.

For a failed search, replace the `policies` dictionary with `{}` and
run `python refund.py R44 80`. After two searches you'll see
`manual review`. The shop still needs a person to find the policy.
A manager's “Yes” would answer the wrong question here.

[origins]: https://www.langchain.com/blog/langchain-second-birthday
[launch]: https://www.langchain.com/blog/langgraph
[design]: https://www.langchain.com/blog/building-langgraph
[graph]: https://docs.langchain.com/oss/python/langgraph/graph-api
[save]: https://docs.langchain.com/oss/python/langgraph/checkpointers
[pause]: https://docs.langchain.com/oss/python/langgraph/interrupts
[linkedin]: https://www.linkedin.com/blog/engineering/ai/practical-text-to-sql-for-data-analytics
[klarna]: https://www.langchain.com/blog/customers-klarna
[temporal]: https://docs.temporal.io/workflows
[signal]: https://docs.temporal.io/develop/python/workflows/message-passing
[agents]: https://docs.langchain.com/oss/python/langchain/overview#built-on-top-of-langgraph
[uv]: https://docs.astral.sh/uv/pip/environments/
