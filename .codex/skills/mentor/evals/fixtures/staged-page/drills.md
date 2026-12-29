<!-- SPOILER for editors: drill A is about a late reply -->

# Drills and questions

Answer aloud before you open anything.

## Drill A: Slow provider

Ten minutes. A ferry has 40 places. At 08:00, 900 people press **Reserve**.

1. Say how the last place goes to one person only.
2. What does the phone show if no reply arrives?

### Change at minute 5

Now the network splits. One server still thinks that it is in charge.

Which part refuses its write?

### Worked answer

Q: Why is the late write a SPOILER?

The database refuses the late write, because the row has a newer number.

## Drill B

One place is left. Two calls arrive, one after the other.

```python
holder = None


def take(name):
    global holder
    if holder is None:
        holder = name
    return holder
# take('ravi') runs first, then take('mei')
```

1. What does the second call return?

<details>
<summary>Answer</summary>

`ravi`. This is a SPOILER.

</details>

## Questions

**Question 1.** Two clients send work. Which router can spread it?
Which one keeps it together? Name the layer for each.

<details>
<summary>Answer</summary>

SPOILER

</details>

### 2. What does a queue protect?

<details>
<summary>Compare your answer</summary>

SPOILER

</details>

<!-- markdownlint-configure-file { "MD033": false } -->
