# Lost replies

Allow about 10 minutes.

Mei presses **Book**. The page waits five seconds and shows an error. The booking
program stopped waiting. That is a **timeout**.

A timeout means no reply arrived in time. It does not say what happened to the
booking. Three cases look the same to Mei:

1. The request never arrived.
2. The request is still running.
3. The booking was saved, and the reply was lost.

If Mei sends the same request with a new request ID, case 3 books two seats. A
request ID that stays the same on every attempt lets the server recognise the
repeat.

A gateway allows 3 attempts and the booking program allows 3 attempts for each of
those, so one press can cause 9 calls to the database.

## Check yourself

**Question 1.** A gateway allows 3 attempts, and the booking program allows 3 for
each one. How many database calls can one press cause?

**Question 2.** Mei's retry carries a new request ID. The first booking was saved.
How many seats does she have, and why?

<details>
<summary>Answers</summary>

1. Nine. The allowances multiply.
2. Two. The server compares request IDs, not people, so the second request looks
   new.

</details>

<!-- markdownlint-configure-file { "MD033": false } -->
