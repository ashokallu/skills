# Holding a seat

Allow about 12 minutes. You need [lost replies](01-lost-replies.md).

Ravi and Mei both open seat A7. Each program reads `free`. Each one then writes
its own name. The last writer wins, and both people see "confirmed".

The check has to be part of the change:

```sql
UPDATE seats SET holder = 'mei', held_until = :now + 600
WHERE id = 'A7' AND (holder IS NULL OR held_until <= :now);
```

One changed row means that Mei holds the seat once the transaction commits. Zero
rows means that this statement took nothing. Read the row to learn who holds it.
It may be Mei herself, from an earlier press.

A hold ends by itself after 10 minutes, so a buyer who leaves does not keep the
seat for ever. The runnable model is [holds.py](../holds.py).

## Check yourself

Ravi holds A7 and closes his laptop.

<details>
<summary>The question, then the answer</summary>

**Question.** Mei tries A7 just before Ravi's hold ends, and again just after.
What does she get each time?

**Answer.** First she is refused, because `held_until` is still in the future.
Then she gets the seat. Nobody has to clean up Ravi's row first.

</details>

<!-- markdownlint-configure-file { "MD033": false } -->
