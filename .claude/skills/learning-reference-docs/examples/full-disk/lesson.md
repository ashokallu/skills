# Why is the disk still full after you delete the log?

Allow about 12 minutes, an estimate. You need to be able to run commands in a
Linux shell. The shop and its numbers are invented. If your own disk is full now,
go straight to [getting the space back](#how-do-you-get-the-space-back).

Priya looks after the server of a small shop. The disk is full, so the shop
cannot save new orders. The largest file is `app.log`, at 40 GB. The shop program
adds a line to it for every order. Nobody needs the old lines, so Priya deletes
the file with `rm`. `ls` no longer shows it. But `df`, the command that reports
free space, still says that the disk is full.

Last week Priya deleted an old 40 GB download in the same way. That time the
space came back at once. What is different about the log?

## What does `rm` remove?

Linux keeps a file's name and its contents apart. The name is an entry in a
directory, and it leads to the contents. `rm` removes the name.

The contents stay for as long as something can still reach them. On an ordinary
disk there are two ways to do that:

- **Through a name.** One file can have several names. The command `ln` adds
  one. Each of these names is called a **hard link**.
- **Through an open file.** A program uses the name once, to open the file. From
  then on it is connected to the contents themselves, and no longer needs the
  name. Linux gives each open file of a program a number, the **file
  descriptor**.

So the space comes back when **no name is left and no program has the file
open**. One of the two is not enough.

| After `rm` | Names left | Programs that have it open | Space back? |
| --- | --- | --- | --- |
| Last week's download | 0 | 0 | Yes |
| `app.log` | 0 | 1, the shop program | No |

`ls` lists names, so it cannot show the log any more. The shop program is still
adding lines to it.

## Watch it happen

Here a small Bash program plays the shop program. Copy the whole block. It uses
about 5 MB in a new temporary directory, and removes what it made. If any step
fails, it stops there. Your own shell and files stay as they are. If you cannot
run it, read on: you can follow every step from the text.

```bash
bash -eu <<'EOF'
dir=$(mktemp -d)
cd "$dir"
trap 'cd / && rm -f -- "$dir/app.log" && rmdir -- "$dir"' EXIT

exec 3> app.log                 # open app.log and keep it open, as number 3
head -c 5000000 /dev/zero >&3   # write 5,000,000 bytes to it
stat -L -c 'names: %h, bytes: %s' /proc/$$/fd/3
rm app.log
stat -L -c 'names: %h, bytes: %s' /proc/$$/fd/3
exec 3>&-                       # close it
EOF
```

The two `stat` lines print this:

```text
names: 1, bytes: 5000000
names: 0, bytes: 5000000
```

`/proc/$$/fd/3` is the path that Linux gives to file number 3 of this program. It
still works after `rm`. The name is gone, and every byte is still there.

The last line closes the file. Then no name and no open file is left, so Linux
gives the space back.

## Is `df` only slow to notice?

That is a sensible guess. After most deletions the number changes, so perhaps it
needs a moment. But then waiting would help. Here the shop program keeps the file
open for as long as it runs, so an hour later the disk is just as full.

Another cause looks the same: something else is filling the disk. Then a restart
of the shop program would only interrupt the customers. The next section has the
check that separates the two.

## How do you get the space back?

A deleted file can still take up space while a program has it open. Find out
whether that is your problem before you stop anything.

1. **Find the disk that is full.** Run `df -h` with the directory where writing
   fails, such as `df -h /var/log`. The last column shows where that disk is
   mounted, for example `/var`. Space that you free on another disk does not help.
2. **List the deleted files that are still open on that disk.** For `/var`, run
   `sudo lsof +aL1 /var`. A large file here may be the cause.

   If the list has nothing large, do not restart anything for it. Something that
   still has a name is probably using the space. It can even be your deleted
   file, under a second name. `sudo du -xah /var | sort -h | tail` shows the
   largest files and directories on that disk.
3. **Find everyone who has the file open.** It can be in the list several times,
   for several programs. Lines with the same `DEVICE` and `NODE` are the same
   file. The space stays until the last of these programs closes it.
4. **Ask whether anyone needs the contents.** After the last program closes the
   file, they are gone. If they are needed, stop here and plan how to save them.
   A copy made while a program is still writing can miss the lines that come
   after it.
5. **Have each program close the file,** at a moment that the people who run it
   agree to. A restart does this, and it interrupts whoever is using the program.
   Some programs can reopen their log without a restart. Their manual says how.
6. **Check the same disk again** with `df -h /var`. If the people who run the
   program agree, also test a write: as the user that the program runs as,
   create a small new file in the directory where writing failed, and delete it
   again. Do not test with a real order. The gain can be smaller than the size
   in the list. Other programs keep writing, and some files have empty parts
   that take no space. If there is no gain at all, look at the list again. A
   program may still have the file open.

**Optional: what else can hold contents.** Some storage systems keep snapshots,
which are saved states of the whole disk. A snapshot can hold on to old contents
after the last name and the last open file are gone. `lsof` does not show that.

## Check yourself

**Question.** No program has the old archive `orders.tar` open. Long ago somebody
gave it a second name, with `ln orders.tar keep.tar`. Today Priya runs
`rm orders.tar`. Does the space come back, what decides it, and which one action
would change the result?

<details>
<summary>Hint</summary>

The rule counts two things. What is each count for this archive, after `rm`?

</details>

<details>
<summary>Answer</summary>

No. No program has the archive open, but one name is left: `keep.tar`. It leads
to the same contents. `rm keep.tar` would remove the last name, and then the
space comes back.

- **"No, because a program still has it open"** gives the right result for a
  reason that is not true here. It would send you to look for a program to
  restart, and there is none.
- **"Yes, because no program has it open"** uses half of the rule. The names
  count too.

Perhaps you wrote, "Yes, if `keep.tar` had been made with `cp`, because a copy has
contents of its own." That uses the rule well, on a different case. For the
archive as it is, `rm keep.tar` is the action.

</details>

When you can say why the log and the archive need different repairs, try the
[practice page](practice.md). It is better on another day.

Source: the Linux manual page `unlink(2)` says when a file's space is made
available again. `lsof(8)` describes `+aL1`.

<!-- markdownlint-configure-file { "MD033": false } -->
