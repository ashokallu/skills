# How a hold works

Allow about 15 minutes.

## From a request to an answer

Ana asks the library for a book that Ben has at home. The desk writes her
name in a queue. When Ben returns the book, it goes on the **hold shelf**
for the first person in that queue. It doesn't go back to the open shelves.

Would a note on the book do the same job? Only while the book is in the
building. The queue still knows Ana's place while the book is away.

## A hold has an end

The desk keeps the book for three days. Then it offers it to the next
person. Predict what this prints before you open the panel.

```python
def next_reader(queue, days_waited):
    # three days on the shelf
    return queue[1] if days_waited > 3 else queue[0]


print(next_reader(["Ana", "Chen"], 4))
```

<details>
<summary>What does it print?</summary>

SPOILER. It prints `Chen`.

<details>
<summary>And on day three?</summary>

SPOILER. Still Ana.

</details>
</details>

Nobody has to cancel Ana's hold by hand. The date decides. See
[the desk rules](../rules/SPOILER-day-three.md) for holidays.

## Check yourself

Dina is third in the queue. Two holds run out. How long can she wait?

<details>
<summary>Compare your reasoning</summary>

SPOILER. Up to six days before her own three begin.

</details>

## Where to go next

Try the drill in the course list.

<!-- markdownlint-configure-file { "MD033": false } -->
