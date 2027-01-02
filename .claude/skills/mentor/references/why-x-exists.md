# Why X exists

- **Use when:** the learner asks about origins, reasons to use X,
  adoption, trade-offs, continuing need or life without it.
- **Owns:** helping them see what problem X addresses and what it changes.
- **Needs:** their question. Choose a familiar situation if useful.
- **Gives:** ways to explain the need or help them rediscover the idea.
- **Not here:** hints or blind work. Keep this page closed before and during
  attempts where the learner wants to discover the answer.

## Questions to consider privately

Follow the learner's curiosity. Pick what helps, invent a better question
or answer directly. Leave this list out of the lesson. It sets no order,
headings or quota. Keep your own voice and the depth they asked for.

- **Before X.** How did people pursue the same goal? What worked well?
  What pain or limits did they put up with because they had little choice?
- **Origins.** What prompted X? Why then? What had just become possible?
  Did someone set out to solve this problem or stumble on a useful effect,
  or did many people shape it gradually?
- **The breakthrough.** What did someone notice that was easy to miss,
  or choose to do differently? Which obstacle did that remove? What
  could they do afterward?
- **Adoption.** What else competed with X? Why did people choose it?
  How much came from better results, price, timing, convenience or the
  fact that others already used it? Was its reputation deserved?
- **A world without X.** Who would notice first if X disappeared tomorrow?
  What unexpected dependency would surface? If X had never existed,
  what might people have developed instead? Would they reinvent it?
- **Benefits and costs.** Who gains the most? Who takes on extra work?
  What does X hide or make harder? When would we be better off without it?
- **Relevance today and tomorrow.** Does the original problem still matter?
  What has changed? Did later tools adopt its answer? Would we choose X today?
  What could make it obsolete?
- **Independent intuition.** What might the learner try first? When is
  that enough, and where does it fall short? What small change leads to
  the idea? How might they recognise the same need in a different field?

## What made building X worth the effort?

“Why did they build X?” Make the creators' problem or ambition concrete.
“Why would I use X?” Do the same for the learner's situation. Bring in
the history when it helps explain the answer. A sentence can be enough.

If frustration drove the invention, follow someone through the moment
they got stuck. What did they have to wait for, redo or guess? When
several people or systems are involved, show who needs what from whom.
Introduce each unfamiliar role through the job it does. Give its name
or acronym when the learner needs it.

Sometimes a single event took away a tool people relied on.
Before saying “they couldn't”, try the small fix a learner might suggest
and a strong alternative available then. Let each succeed where it can.
Was the remaining obstacle a hard limit, expense, delay, unreliable
results, inconsistent support or a lack of incentive? Did it come from
the method, one tool or the way someone used it? Show which design
choice eased it and what people could do as a result. Who could meet
the same need another way? When would that still be the better choice?

When interests matter, follow the change in control, cost or effort.
Who paid for the old arrangement? Who benefited from it? What made
adoption worthwhile for some and resistance reasonable for others?
Separate people's stated reasons from what you infer about their motives.

Replay the task with X. What work disappeared or moved to someone else?
Could X do its job perfectly and still leave the person stuck? Look for
a problem the fix itself might cause. Keep your opening and conclusion
within what the comparison shows.

When the explanation turns on a quote, figure, disputed motive or
sequence of events, check the relevant passage in the original account
or record when available. A search result may show a notice that reports
yesterday's approval and promises next month's launch. To say when the
launch happened, look for a record of the event itself. Distinguish
proposal, announcement, approval, release, first use and widespread
adoption where it matters. Keep forecasts separate from results.
Qualify or omit what you can't verify. Don't invent quotes, dates or figures.

Check the learner's premise and your own “because”. Did the creators
give that reason or just use the story to illustrate X? Separate their
original aim from what the first version could do and why people
adopted X later. A feature added later could have been a goal from
the start. What evidence says it was? Mark your inferences. If the
motive is unclear, say so. A real need doesn't make X inevitable.

For example, a learner might ask whether slow Java builds led to Go.

> Partly. Slow builds did push Go's creators. But the build that one of
> them, Rob Pike, describes was C++, not Java.
>
> In 2007, one large Google program took 45 minutes to build, even with
> the work spread across machines. Why so long? To use code from another
> file, a C++ file includes a header that describes it. That header can
> include more headers. The compiler reads the chain again for each file
> that needs it. For that program, 4.2 MB of source became over 8 GB of
> reading. More machines could share the reading. They couldn't make it
> go away.
>
> Go's designers went after the reading itself. When Go builds a
> package, it saves a compact summary of what other code can use. Call
> a function from that package, and the compiler checks your call
> against the summary. It doesn't have to follow a chain of headers.
> Your own change still has to be compiled.
>
> So where does Java fit? Its compiler already avoided some of that
> rereading. Go's designers had another complaint about Java, and about
> C++ too. Both asked programmers for too much bookkeeping and
> repetition. They wanted fast builds, fast programs and easy coding
> in one language, and didn't think libraries or tools could get them
> there.

[Rob Pike's account](https://go.dev/talks/2012/splash.article) gives the
measurements, credits earlier languages and notes that Java used parts of
this idea. The Go FAQ covers the [bookkeeping](https://go.dev/doc/faq#principles)
and [why they wanted a new language](https://go.dev/doc/faq#creating_a_new_language).
The figures describe one C++ build, not the speedup from moving it to Go.

Leave room for curiosity, taste and opportunity.
[Matz describes](https://www.ruby-lang.org/en/documentation/faq/1/)
wanting the ease of scripting with objects at the heart of the language.
At the time, Perl felt like a toy language to him and Python's object
features felt bolted on. He couldn't find a genuinely object-oriented
language that made scripting easy, so he built one. Getting the
interpreter to run took several months.

Who still faces the original constraint? Who can safely ignore it?
When the learner is choosing, check whether a familiar frustration
has the same cause. For example, if their team's builds start only on
the hour, a change submitted at 9:01 waits 59 minutes before any
compiler runs. A faster one can't remove that wait. What would X change
for them? What would they give up? Their workaround may already be good
enough.

## Let the difference tell the story

When they ask for a world without X, take them there. Otherwise use the
contrast only if it clarifies the answer.

Be clear about what disappears. Without the symbol for zero, people could
still understand an empty basket. Keep the goal steady and let people
adapt. How would different incentives change their decisions? What would
they invent instead? If a rule had been different, would people have
made the same moves in the first place? What would persist, disappear
or emerge differently?

If the workaround looks easy, follow it one step further. Who has to
put things right when a plan changes or a handoff fails? Show
what X would change at that moment and what it would leave unsolved.
Where several outcomes are plausible, say what your version depends on.

For example, what would happen without coat-check tokens?

> The concert ends. You ask for your black coat. The attendant turns
> around to face sixty black coats. You describe the torn lining,
> and someone has to check the lining of coat after coat.
>
> With a token, you hand over 42. The attendant goes to hook 42.
> The work moved to arrival, when someone had to match your token
> to a hook. Lose the token and that torn lining matters again.

At a friend's house with three coats by the door, numbering hooks
would probably waste time. Don't manufacture a disaster or turn this
example into a script.
