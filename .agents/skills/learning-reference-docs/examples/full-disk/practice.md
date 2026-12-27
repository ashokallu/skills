# Full disk: practice

Do the [lesson](lesson.md) first. You need no server. The two drills can be done
in either order, and on different days. Their times are estimates.

## Drill A

Allow 20 minutes: 5 for these questions, 7 for the part that follows, and 8 to
compare. Work on paper, and give a reason each time. Keep what you wrote as it is
when the next part opens.

A shop program opened `app.log` when it started, and it has kept that file open.
It adds a line for every order. Nobody tells it about the job below.

At midnight a cleanup job runs these two commands. Here `mv` changes only the
name, and `touch` makes a new, empty file.

```bash
mv app.log app.log.1
touch app.log
```

At 01:00 the job runs `rm app.log.1`.

1. An order arrives at 00:30. Which file shows its line, `app.log` or
   `app.log.1`?
2. Does the space of the old log come back at 01:00?
3. At 01:05 a colleague wants to count the orders since midnight by reading
   `app.log`. What do you tell them, and where could they look instead?

<details>
<summary>Change at minute 5</summary>

It is 01:10. The log grows by 2 GB an hour, and its disk has 2 GB free. The shop
program cannot be restarted, or told to reopen its log, before 06:00. At 06:00 it
will be restarted. The accounts team needs every order line since midnight,
including those that are still to come tonight.

What you have:

- The same disk holds `photos.tar`, 10 GB. It has one name, and no program has it
  open. Its owner still needs it, and agrees that you may move it.
- A second disk has plenty of room. Copying 10 GB to it takes about 5 minutes.
- `/proc/PID/fd/NUMBER` leads to an open file of a program, even without a name.
  Another program can open the file through this path.

Give a reason each time.

1. How do you keep the shop program running until 06:00, and how long does the
   space last?
2. The restart closes the log. How do you make sure that no order line is lost?
3. A colleague says, "Copy the log to the second disk now. Then empty it through
   the program's open file. That frees far more." Do you agree?

</details>

<details>
<summary>Hint for the first questions</summary>

Draw the contents as boxes and the names as arrows. Which box is the program
connected to? Which arrows does each command move, add or remove?

</details>

<details>
<summary>Answer to the first questions</summary>

1. `app.log.1`. The program is connected to the contents, and `mv` only gave
   those contents another name.
2. No. No name is left, but the program still has the file open. It keeps growing.
3. Something like this: "`app.log` is empty, even though orders came in. The
   program still writes to the log that it opened before midnight, and that log
   has no name now. Count them in the shop's own order records, or read the log
   through the running program's open file."

**The right result with a different reason?** "No, because the program has the
new `app.log` open" also says no. Test it: by that reason, the 00:30 line would
be in `app.log`. It is not.

For question 3, any place that really records orders is a good answer. Reading
`app.log` again later is not, because nothing will write to it.

</details>

<details>
<summary>Answer to the change</summary>

1. **Move `photos.tar`.** Copy it to the second disk, compare the copy with the
   original, and only then delete the original. It has no other name and nobody
   has it open, so its space comes back. Tell its owner where it is now.

   Count from 01:10. The 2 GB that are free now and the 10 GB from the move give
   the log 12 GB to grow into. At 2 GB an hour that is 6 hours, until 07:10. The
   time spent on the move is part of those 6 hours. The first 2 GB last an hour,
   so the move is finished long before they run out. The restart is at 06:00, so
   70 minutes are spare.

   This holds only if the log keeps its pace, so look at `df` during the night.
   At 3 GB an hour the 12 GB last 4 hours, until 05:10. You would need 2.5 GB
   more.
2. **Let a second program hold the log open.** Before the restart, it opens the
   log through the `/proc` path and keeps it open. The restart closes the shop
   program's side. One open file is left, so the contents stay. When every old
   shop process has stopped, nobody writes to this log any more. Now copy it to
   the second disk and compare. Only then close the second program, because it is
   the last thing that holds the lines. New orders go to
   `app.log`, which the restarted program opens by name.
3. **No.** An order can arrive after the copy has reached the end, and before the
   log is emptied. Its line is then in neither place. If the copy fails and the
   log is emptied anyway, every line is lost. Checking the copy first prevents
   the second loss, but not the first.

**Another plan?** It is right if it meets three conditions. The log's own disk has
enough space until 06:00, every order line survives, and the program keeps
running. Making that disk 10 GB larger does as well as moving the file, if it is
done within the hour. If the shop's own order records hold all that accounts
needs, you can use those for question 2.

**"It lasts, because 10 GB is a lot"** reaches the right result without the
reason. At 3 GB an hour the same 10 GB are too little.

</details>

## Drill B

Allow 8 minutes: 5 to answer and 3 to compare. Work on paper, and give a
reason each time.

A bakery's web program opened `web.log` when it started, and it keeps that file
open. It adds a line for every visitor. At midnight a job runs this command,
which finishes within a minute:

```bash
cp web.log web.log.1
```

`cp` makes a second file with contents of its own. A backup program then opens
`web.log.1`, sends it to another server and closes it at 00:20. At 01:00 the job
runs `rm web.log.1`. The file has no other name, and nobody else opens it.

1. A visitor arrives at 00:30. Which file shows that line?
2. Does the space of `web.log.1` come back at 01:00?
3. Which single new fact would reverse your second result?

<details>
<summary>Answer</summary>

1. `web.log`. The program is still connected to those contents, and they still
   have that name. The copy was finished before 00:30, and nothing adds to it.
2. Yes. The copy had one name, now removed, and no program has it open.
3. For example, the backup program is slow and still has the copy open at 01:00,
   or the copy has a second name. Any fact is right if something could still
   reach those contents after `rm`.

**"Yes, because `rm` frees the space"** gives the right result here, but `rm` only
removes a name. If the backup program still had the copy open at 01:00, the same
`rm` would free nothing until that program closed it.

</details>

<!-- markdownlint-configure-file { "MD033": false } -->
