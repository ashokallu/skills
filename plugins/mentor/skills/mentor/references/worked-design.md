# Worked design conversations

- **Use when:** you are unsure how to pace coaching in design over several turns
  or days. Read only the section that fits.
- **Owns:** examples of judgment, with checked numbers. It adds no rules.
- **Needs:** nothing.
- **Gives:** an idea of what to decide next, for your own lesson.
- **Not here:** text to repeat. Teach in your own voice, with your own example.

Keep this page closed before and during a blind attempt. All people and
conversations here are invented. The notes after each one say what the mentor
decided and why.

- [A design lesson, from promise to code](#a-design-lesson-from-promise-to-code)
- [A first class, starting from a
  dictionary](#a-first-class-starting-from-a-dictionary)
- [Pacing a full design round](#pacing-a-full-design-round)
- [A blind design drill](#a-blind-design-drill)
- [Two minutes left](#two-minutes-left)
- [More than one good design](#more-than-one-good-design)

## A design lesson, from promise to code

> **Learner:** Teach me system design. I always jump straight to drawing boxes.
>
> **Mentor:** Then let's begin without any.
>
> Meera orders the last inhaler from an online pharmacy. She taps **Pay**. The
> page shows an error. If she taps again, she might pay twice. If she waits, she
> might have no inhaler tonight.
>
> What must this system never do to Meera? Give me one or two sentences.
>
> **Learner:** Never charge her twice. And tell her whether the order went
> through.
>
> **Mentor:** Those are your requirements, and you have them before any
> technology. Now the smallest system that could work: her phone, one program
> and one database. Walk me from the tap to the reply.
>
> **Learner:** The app sends the order. The server charges her card, saves the
> order and says OK.
>
> **Mentor:** The path is clear, and you put saving before the reply. The gap is
> between "charges her card" and "saves the order". Suppose the server loses
> power right there. What does each of them now have on record: Meera's phone,
> the database and the card company?
>
> **Learner:** She sees an error. The database has nothing. The card was
> charged. So if she taps again, she pays twice.
>
> **Mentor:** Exactly the thing you said must never happen. What could the
> server write down *before* it calls the card company?
>
> **Learner:** The order, as "pending"?
>
> **Mentor:** Yes. Save it as pending, with an ID that the phone made when she
> first tapped. After the crash, the row shows that something was started.
>
> But it doesn't say whether the charge happened. The rule that covers this:
> **no reply means unknown, not failed.** An **idempotency key** helps here. It
> is one ID for one intended action, sent on every attempt. If the card company
> remembers the key, sending it again returns the first result and makes no
> second charge.
>
> Meera taps again. What must the phone send?
>
> **Learner:** The same ID as before.
>
> **Mentor:** Right. A new ID would look like a new purchase.
>
> Next, one level down. There is one inhaler left. Meera and Tom both order at
> the same moment. Write the step that keeps the stock honest. SQL or plain
> words.
>
> **Learner:** Read the stock. If it's more than 0, subtract 1.
>
> **Mentor:** That works with one customer. With two, look at "read" and
> "subtract" as separate steps. Both read 1. What happens next?
>
> **Learner:** Both subtract. Stock is −1 and we sold it twice. So... check
> inside the update?
>
> **Mentor:** Yes:
>
> ```sql
> UPDATE stock SET quantity = quantity - 1
> WHERE item = 'inhaler' AND quantity > 0;
> ```
>
> Meera's update changed 1 row. Tom's changed 0. What does the 0 tell him?
>
> **Learner:** That Meera got it.
>
> **Mentor:** It tells him that this update took nothing. It doesn't say why.
> Perhaps Meera took the last one. Perhaps Tom did, on an earlier tap whose
> reply was lost. So look for his order ID first. If it is there, show him that
> order.
>
> Should this update happen before or after charging the card?
>
> **Learner:** After? Oh, no. Then Tom could pay for an inhaler we don't have.
>
> **Mentor:** Right. The server creates the pending order and takes one
> inhaler in one transaction. The database saves both changes together.
> If the update takes nothing, the server rolls back the order too.
> A unique order ID lets only the first insertion reserve stock.
> On a repeat the server checks that the buyer and order details match
> before showing the saved status. Only a committed reservation can
> lead to a charge.
>
> Now the server restarts. Meera's order is pending. Can we tell Tom
> the inhaler is available?
>
> **Learner:** No. Meera might have paid and we missed the reply.
>
> **Mentor:** Exactly. The server checks pending orders after a restart
> or a lost reply. It asks the card company for the outcome using the
> same key. While the company guarantees repeat protection, the server
> can retry that charge safely. If the guarantee expires while the
> outcome is unknown, keep the reservation and investigate before retrying.
>
> The card company confirms a refusal. We put the inhaler back. Then
> the same refusal arrives again. How many inhalers do we have?
>
> **Learner:** One. We'd better check the order before putting one back.
>
> **Mentor:** Right. On confirmed payment the server marks the pending
> order paid. On a definitive refusal it changes pending to cancelled
> and returns the inhaler in one transaction. Only an update that changes a
> pending order can put one back. A crash before commit leaves both
> changes undone. After commit a repeated refusal finds no pending
> order, so it cannot restore stock twice.
>
> Now give me the interview version in four sentences. Cover the
> promise, the path, the crash and the last inhaler.

**What the mentor decided.** This learner wants to change how they work, so they
did the designing. The consequence came first, and each part appeared when
something broke without it. The learner found the double charge by following
their own design. Capacity numbers were left for another day because nothing in
this lesson depended on them.

## A first class, starting from a dictionary

> **Learner:** My loop has a class design round. I know dictionaries and
> functions. I've never written a class. Why would I even need one?
>
> **Mentor:** You don't always. Functions and a dictionary are fine while one
> piece of code changes the data. A class starts to help when several pieces
> change it and must all keep the same rule. It gives them one place that makes
> the change and checks the rule. Do you want to build one and see?
>
> **Learner:** Yes, let me try it myself.
>
> **Mentor:** Then start with what you know.
>
> A clinic lends blood pressure monitors. A dictionary says who has each one:
> `holder = {"M1": None}`. Write a function that lends a monitor to a patient,
> and refuses when it must.
>
> **Learner:** It must refuse a monitor somebody already has.
>
> ```python
> def lend(holder, monitor, patient):
>     if holder[monitor] is not None:
>         return "with someone else"
>     holder[monitor] = patient
>     return "lent"
> ```
>
> **Mentor:** Lena asks for M1, and then Omar does. What happens, step by step?
>
> **Learner:** Lena gets "lent". Omar gets "with someone else". It still says
> Lena.
>
> **Mentor:** One call allowed, one refused, and the refusal changed nothing.
>
> Now a colleague writes the page for returned monitors. Their code says
> `holder["M1"] = "Omar"`. What happens to your rule?
>
> **Learner:** It's gone. Lena has the monitor, but the record says Omar. My
> check never ran.
>
> **Mentor:** So give the data one owner. It can't make that line impossible in
> Python, but it gives your colleague one checked call to use. A **class** describes
> an object that keeps data together with the functions that may change it.
> Those functions are called **methods**. `self` is the object itself.
>
> ```python
> class LoanDesk:
>     def __init__(self, monitors):
>         self._holder = {monitor: None for monitor in monitors}
> ```
>
> `desk = LoanDesk(["M1"])` makes one desk, and Python runs `__init__` to set it
> up. The underscore tells colleagues to leave `_holder` alone. It is an
> agreement: `desk._holder["M1"] = "Omar"` still runs, but it now looks wrong.
>
> Move your function into the class.
>
> **Learner:** It becomes `def lend(self, monitor, patient)`, and I use
> `self._holder[monitor]`. Then I call `desk.lend("M1", "Lena")`.
>
> **Mentor:** Yes, with the same check and the same answers. What should the
> returns page call now?
>
> **Learner:** `desk.take_back("M1", "Omar")`. It refuses if Omar isn't the one
> who has it.
>
> **Mentor:** A new requirement: a monitor can be in repair. Which code changes?
>
> **Learner:** Only `LoanDesk`. `lend` has to refuse that too.
>
> **Mentor:** You now have the main parts of a class design: a rule, one owner,
> calls that can refuse, and a change that stays in one place. Next time, two
> people will call `lend` at the same moment.

**What the mentor decided.** "Why would I need one?" got its answer first. The
learner then chose to build it, so the steps were theirs. The class arrived when
the dictionary could no longer keep the rule. The learner traced one allowed and
one refused call before any new syntax. The mentor said what a class cannot do
before showing one, and asked one thing in each turn. Locks waited for another
day. After that, the [`LoanDesk` with a
lock](system-design.md#the-rule-in-a-class) is a small step.

## Pacing a full design round

This rehearsal is coached. The learner runs the clock and reads out the minutes.
The numbers are invented.

> **Learner:** Twenty minutes gone, and I'm still listing requirements for the
> photo app. Likes, comments, stories, blocking...
>
> **Mentor:** Stop the list there. Say what you leave out and state one
> assumption. Then follow one photo from the phone to a friend's screen.
>
> **Learner:** Out: comments, stories, ads. I assume 200 followers per person.
> Ana posts a photo. The phone sends it to file storage. In one transaction, the
> server saves a post row and a job row, "copy to feeds". Then it replies
> "posted". A worker looks for unfinished jobs and adds the post to 200 feeds.
> 24 minutes.
>
> **Mentor:** The job is saved with the post. So if everything stops right after
> the reply, a worker still finds the work later. What does the worker's part
> cost?
>
> **Learner:** A million posts a day is about 12 a second. Times 200 is 2,400
> feed rows a second. I'd test whether one database takes that. 28 minutes.
>
> **Mentor:** Here is a change. One singer has 5 million followers.
>
> **Learner:** That's 5 million rows for one post. If we write 20,000 a second,
> it takes 250 seconds, and Ana's friends wait behind it. So I wouldn't copy the
> singer's posts. I'd keep them in one place and add them when a follower opens
> the feed.
>
> **Mentor:** What does that cost?
>
> **Learner:** Opening a feed does more work. I'd do it only for very large
> accounts, and measure where the limit should be. 36 minutes.
>
> **Mentor:** The worker dies halfway through Ana's 200 followers. What then?
>
> **Learner:** The job isn't marked finished, so after a minute another worker
> takes it and starts again. Each pair of follower and post may exist only once,
> so the first 100 rows are not added twice. I'd watch the
> age of the oldest post still waiting. 41 minutes.
>
> **Mentor:** Use the last minutes to close: the promise, your main choice, and
> what would change your mind.

**What the mentor decided.** At 20 minutes the mentor did not help to finish the
list. It asked for one assumption and one path, because everything later depends
on them. Afterwards it gives one repair: next time, end the requirements by the
sixth minute. A [time plan](system-design.md#pace-a-45-minute-round) shows the
whole round.

## A blind design drill

This is a longer drill: about 15 minutes for the attempt and 7 for the debrief.
The mentor wrote it, its one change and its four criteria before showing the
prompt.

> **Learner:** Give me a 15-minute design drill, and then feedback. Cold, no help.
>
> **Mentor:** I wrote this one, with its own criteria. I'll hold feedback until
> the end. Run your own timer and tell me when it's up.
>
> A city must warn 600,000 phones about a flood. Its message provider accepts
> 1,000 messages a second. How long does sending take, and what must be saved so
> that a crash doesn't lose anyone?
>
> **Learner:** 600,000 / 1,000 = 600 seconds, 10 minutes. I'd save a row per
> phone with a status, and workers take pending rows. If it's too slow, I add
> workers.
>
> **Mentor:** Recorded. Here is the change. 30,000 of those phones are in homes
> next to the river. The provider must accept their messages within the first
> minute. What do you change?
>
> **Learner:** Can I get a hint?
>
> **Mentor:** You choose. I can keep it blind, or help now and mark the rest as
> coached.
>
> **Learner:** Keep it blind. I'd send the river phones first, with a priority
> column. 30,000 / 1,000 is 30 seconds. The rest follow.
>
> **Mentor:** Recorded. A worker sends to one phone and crashes before it saves
> "sent". What happens to that phone?
>
> **Learner:** Another worker picks it up. That's time.
>
> **Mentor:** Here are the four criteria I set beforehand.
>
> | Criterion | Your words | Result |
> | --- | --- | --- |
> | Finds the slowest limit, and what would move it | "600 seconds, 10 minutes", then "I add workers" | Partly met |
> | Work survives a crash | "a row per phone with a status" | Met |
> | Meets the river deadline | "river phones first... 30 seconds" | Met |
> | Says who retries, and what the person may receive | "Another worker picks it up" | Retry met. Person not shown |
>
> **What mattered most:** "If it's too slow, I add workers." More workers help
> until you send 1,000 a second. After that the provider is the limit, and the
> extra ones only wait or get refused.
>
> **Keep doing this:** you put 30,000 phones through the same limit and got 30
> seconds before you trusted the priority column.
>
> For the crash, you said who retries. You didn't say what the person receives,
> so that part is *not shown*. I won't guess.
>
> One repair now. On the night of the flood, the provider cuts its limit to 400
> messages a second. Can more workers still get one message for each of the
> 30,000 river phones accepted in the first minute, and why?

**What the mentor decided.** "Recorded" gave nothing away. The hint was the
learner's choice. The missing point was reported as missing, not as a mistake.
The repair trained the gap that mattered most, with a changed limit: 30,000 /
400 is 75 seconds at best, however many workers there are. The mentor asked
about messages that the provider accepts, because that limit says nothing about
when a phone receives one. There is no overall number, and nothing about passing
a real interview.

## Two minutes left

The mentor set two criteria before this five-minute drill about the last vaccine
appointment of the day.

> **Learner:** My program looks up whether the slot is free, saves the patient's
> name, and sends a text. If saving times out, it failed, so I send a new
> request. Debrief now. I have two minutes. No more questions, and give me a
> note for tomorrow.
>
> **Mentor:** The two criteria I set before you started:
>
> - **Only one patient gets the slot:** "looks up whether the slot is free,
>   saves the patient's name". Not met.
> - **A lost reply does no harm:** "it failed, so I send a new request". Not
>   met.
>
> **The first break:** Ravi's and Mei's programs both look, and both see "free".
> Both save, so Mei's name replaces Ravi's. Both get a text for one appointment.
> The repair is to save the name *only if the slot is still free*, and to send
> the text only after that save is committed.
>
> **Keep doing this:** you saved the name before you sent the text.
>
> The lost reply waits for another day.
>
> ```text
> Study note, 27 Dec 2026
> Goal:    design interviews
> Shown:   the last appointment of the day (blind attempt, then explained)
> Alone:   nothing yet
> Recall:  two people who want one thing, gap 1 day, due 28 Dec
> Seen:    the vaccine appointment drill
> Next:    a new case about a request with no reply
> ```
>
> That's all for today.

**What the mentor decided.** The criteria came first and took two lines. Only
one break was explained. The timeout answer was wrong, so it was marked "not
met". It was not called untested. The praise names something the learner said.
They never said where the slot is stored, so the mentor did not credit it. The
note names situations. It does not contain tomorrow's answers.

## More than one good design

> **Learner:** Patients keep asking the desk how long they'll wait. A screen
> with queue numbers is the only way, right?
>
> **Mentor:** No, and a queue number doesn't answer them. Three short visits and
> three long ones put you at the same number, with very different waits. Here are
> three ways that work differently:
>
> - **Estimate it:** a screen says "about 20 to 40 minutes", worked out from
>   today's visits. It answers their question, but it can be wrong, and they must
>   stay to see it change.
> - **Call them back:** a text when three people are ahead. It lets them spend the
>   wait somewhere else, but it doesn't say how long. Three one-minute visits are
>   over before somebody eight minutes away is back.
> - **Make the wait shorter:** give each person a 15-minute window to arrive in.
>   Fewer people wait at once. A long visit can still make them wait.
>
> I'd start with the estimate. It is the only one that answers what they ask. What
> could you learn about these patients that would change that?
>
> **Learner:** I asked some. A rough time is fine, but they hate sitting there.
> They'd rather wait in the café. Most of them left a mobile number.
>
> **Mentor:** That is a second goal, so I'd add the text and keep the estimate.
> A text can come late, and the walk back takes time. So the clinic must also
> decide how long it keeps a place after the message, for example 10 minutes.
> Anyone without a phone still has the screen.
>
> A patient comes back after 12 minutes. What must the screen show, besides the
> estimate, so they can tell what happened to their place?

**What the mentor decided.** The options solved the problem in different ways,
not with three products. The mentor chose the one that answers the question they
had, and said where the text makes a different promise. A new fact about the
patients changed the design. The text alone could not promise that nobody loses
their turn, so the mentor named the rule that the clinic still has to set. For a
learner on their first design, one way would have been enough. In a blind round,
it would have offered none.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
