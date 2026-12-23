# Editing these study pages

The reader is new to the topic. The test for every passage is: can they follow
it on the first read, without guessing?

## Keep the general rule and add the example

When you make a page clearer, keep the general statement (the rule, definition
or table) and put the example under it. Do not replace one with the other.

- **The rule** is what a reader carries to a new problem.
- **The example** is what makes the rule understandable on a first read.

For instance, keep the table "same key, same content → the original result",
then follow it with real values such as `run81-step3` and `checkout`.

## Introduce a new idea in this order

1. **The problem:** what goes wrong without it.
2. **The general definition** and how it works.
3. **The example,** using the same actors as the problem.
4. **The catch:** where it stops working, which leads to what comes next.

## Compare things that look alike

When two terms or steps are easy to confuse (a key and the content, a marker
and a key, `INSERT` and `COMMIT`), put them side by side. Say what each is for,
where each value comes from and why they are separate. In a diagram, show every
step that changes what happens, such as `BEGIN` before `COMMIT`.

## Say one thing at a time

- Put one idea in a sentence. Split a paragraph that packs several.
- List separate cases or choices as bullets.
- When a paragraph holds three or more parallel points (steps, checks,
  outcomes), split them into bullets the eye can scan.
- Do not use a bare letter as a name. "A writes" reads like the article "a".
  Use the real name (the pipeline, the web server), or write "worker A" every
  time.
- Use plain words, not figures of speech ("the referee", "silently assumed").

## Leave nothing for the reader to guess

- **Who and how.** Name who does each action and how it happens. "When the
  clock is corrected" needs: which program corrects it, and in what way.
- **Which side.** Say who is the client and who is the server, and say again
  when the roles swap. Keep what the client sees apart from what happened at
  the server.
- **Which thing.** Say which machine, database or copy you mean.
- **Moving parts.** When a worker, service or queue first appears, say what it
  is (process, container or machine), how many there are and why, how it gets
  its work, and what happens if it dies.
- **Words first.** Explain a term before or where it is first used. Do not give
  one word two meanings without saying so ("key", "version").
- **Every case.** If you ask the reader to predict, answer every case asked.
- **The reason.** When you say something happens, is needed or is not needed,
  say why in the same place. "An image needs no kernel" needs: the machine
  already runs one, and containers use it.
- **What a name says.** When a name hints at its job, explain it in plain
  words and say where the hint misleads. A scheduler chooses where a Pod runs,
  not when. Leave out word history.
- **Borrowed ideas.** If the page needs a concept to finish its story, give a
  short version there and link to the full one. A link alone is not enough.

## Make examples, tables and diagrams carry the rule

- Keep one story through a section. If the rules follow an example, point each
  rule at something visible in that example.
- Name table columns and rows so they read alone. Write the moment ("after
  `COMMIT`"), not a number the reader must look up ("after step 2").
- In sequence diagrams, label each column with its role. Show the real call,
  with its plain meaning in parentheses. Use HTTP between client and server,
  and SQL between server and database.

## Use realistic examples

- **Actors with a reason.** Say why each one acts. "A deploy pipeline and a
  rollback monitor both change one deployment" is better than "two workers".
- **One running story.** Where it fits, carry one story through a page, such as
  a team looking after a `checkout` service. Do not force it on a topic it does
  not suit, and keep client and server roles explicit.
- **Show the mechanism.** When something "numbers", "expires" or "retries", show
  who does it, where it is stored and where the result goes. Give the starting
  state.
- **Be honest about it.** Say when numbers are invented.

## Keep the main text short

- Put deeper detail, comparisons and code in a block marked **Optional**. The
  page must still make sense when the reader skips it.
- Do not let an aside split a list of rules from their examples.

## Do not overstate

State what a technique does not guarantee. "Only one sender" lowers the risk of
reordering; it does not remove it.

## Before you finish

- Read the diff. For every general sentence you removed, restore it or check
  that the new text still says it in general terms.
- Keep headings unchanged, because other pages link to them.
- Check that questions, answers and related pages still agree, including names
  used in code.
- Run `markdownlint-cli2` on the pages you changed.
- If a page grew noticeably, update its reading time there and in the guide's
  README.
