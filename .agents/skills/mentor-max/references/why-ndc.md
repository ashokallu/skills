# Why did IATA create NDC?

**Optional example.** This is one way to answer. Borrow whatever helps.
Feel free to take a different approach, use a different example or skip
the story entirely if that would teach this learner better.

## Learner

> why did the IATA had to create the NDC after all ?

## Mentor

### “I can book all three. I just can't get you that price.”

Imagine you call your travel agent about a Thursday flight from London
to New York.
“I see €300 on the airline's website, or €330 with a checked bag and
my choice of a standard seat. Can you book the €330 one?” Your agent
finds the same flight for €300. She can add the bag for €35 and seat
selection for €15. That comes to **€350**. She's found every part of
the deal. Where did the airline's €20 discount go?

### Who put the price together?

The airline priced the package on its website. Your agent searched
many airlines at once through a **global distribution system** (GDS).
In the [traditional setup][shopping], the GDS checked seat availability
and worked out a price using fares and rules the airline had published
in advance. In our example it knew the separate prices but lacked the
rule for combining them at €330. **The airline had supplied all the
ingredients, yet nobody had asked it to price your particular basket.**

### Why did that start to hurt?

If all you wanted was the flight, both screens gave you the same €300
answer. As airlines began [selling more services separately][market]
and putting them back together in different combinations, the cheapest
flight got harder to spot. Say another airline charges €340 including
the same extras. Which would you choose? On your agent's screen, €340
beats €350. Check the first airline's website and €330 beats €340.
Book from the agent's screen alone and **the airline with the better
deal loses the sale**. You can see
why it wants to put its own offer on your agent's screen. You can also
see why your agent wants every airline's offer on that same screen.

### Couldn't the booking systems just add the package?

Yes. For one stable deal, adding the rule might be the cheapest fix.
The International Air Transport Association (IATA), the airlines' trade
association, [acknowledged in 2013][patches] that major booking systems
had already made progress. But suppose the airline changes the deal.
Seat selection now costs extra on Friday flights. Every system that
recreates the package has to learn the new rule. Miss one update and
your agent could promise you a seat choice the airline expects you to
pay for. Why copy the pricing rule everywhere when the airline already
knows the answer?

### Why not just ask the airline directly?

You can. Now imagine ten airlines each inventing their own way to
answer. Your agency or its software supplier has to maintain ten ways
to interpret the replies, buy the tickets and handle changes. Even
agreeing to connect could be difficult. [Orbitz reported][orbitz] that
American Airlines pulled its flights from Orbitz in December 2010 after
negotiations failed. A direct connection was one of American's requests.
For a while, a traveller looking there could miss the entire flight,
never mind the discount.

### Why IATA, and why then?

IATA already [coordinated standards][standards] for exchanging booking
information. It could bring competing airlines together to solve the
part they had in common. In October 2012 its Passenger Services Conference
[adopted Resolution 787][resolution], laying the groundwork for **New
Distribution Capability** (NDC). The [NDC standard][ndc] gives sellers
and airlines a shared way to ask for, describe and book an offer. The
[US Department of Transportation's 2014 approval][approval] covered
development of that voluntary standard. It didn't prescribe how
airlines should sell.

### Try that €330 booking again

Suppose the airline makes the deal available to agents. This time your
agent's search reaches the airline. The [GDS can still carry the
request][sellers] and bring back several airlines' replies for comparison.
The first airline returns an **offer** for Thursday with the flight,
bag, seat choice and conditions together at €330. Your agent can see
that it beats €340 by €10. When you say “the €330 one”, her system can
[refer to that exact offer][identifier] in the booking request. Once
the airline confirms the purchase, its **order** records what you bought.

### Could the airline still lose the sale?

Yes, even with all the software working perfectly. In 2015 Lufthansa
Group [announced a €16 charge][charge] per ticket issued through a GDS,
with exemptions for its own booking channels. That was a commercial
decision. NDC sets no such fee. Apply a charge like that to just the
€330 ticket in our invented example. Your agent now sees €346 against
€340. **The winner flips again.** This time no amount of fixing the
messages will bring the price down.

### Now move the trip to Friday

Go back to the €330 booking you made for Thursday. Your agent can look
up what you bought. But Friday's package excludes seat selection.
Before you agree to move, she needs a fresh quote that includes your
seat choice. Can she get it on the same screen? That depends on which
changes the airline and her booking tool support.
The [Business Travel Association's five-year review][review] described
gaps in what agencies could do after the sale. A screen that sold you
the whole package might still leave your agent calling the airline to
change it.

### So did IATA have to invent NDC?

Take NDC away and the airline could still sell you the €330 deal on its
website. An agency with a custom connection could sell it too. The
pressure to agree on a common way to do that grows with every airline
your agent adds. Another standard could have done the job. **IATA's
bet was that airlines could compete on what goes into the €330 offer
and cooperate on how to get it onto your agent's screen.**

[shopping]: https://www.iata.org/contentassets/9d985263640d407fa1154f42d83b5d49/get-started-airline-retailing.pdf.pdf#page=6
[market]: https://www.iata.org/contentassets/b669f9f64e4e406fa2162c4c8ac9c42e/resolution-787-application.pdf#page=6
[patches]: https://www.iata.org/contentassets/b669f9f64e4e406fa2162c4c8ac9c42e/resolution-787-application.pdf#page=7
[orbitz]: https://www.sec.gov/Archives/edgar/data/1394159/000139415912000042/oww0630201210q.htm
[standards]: https://www.iata.org/contentassets/b669f9f64e4e406fa2162c4c8ac9c42e/resolution-787-application.pdf#page=8
[resolution]: https://www.iata.org/contentassets/b669f9f64e4e406fa2162c4c8ac9c42e/resolution-787-application.pdf#page=3
[approval]: https://www.transportation.gov/briefing-room/news-digest-dot-77-14
[sellers]: https://www.iata.org/contentassets/6de4dce5f38b45ce82b0db42acd23d1c/ndc-for-sellers.pdf#page=1
[ndc]: https://www.iata.org/en/programs/airline-distribution/retailing/ndc/
[identifier]: https://guides.developer.iata.org/docs/21-3_ImplementationGuide.pdf#page=249
[charge]: https://press.brusselsairlines.com/lufthansa-group-redirects-commercial-strategy
[review]: https://www.thebta.org.uk/mint-project/uploads/824283621.pdf#page=4
