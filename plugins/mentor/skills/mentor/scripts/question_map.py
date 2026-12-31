"""Find questions in a study page without printing their answers.

    python3 question_map.py page.md
    python3 question_map.py --guide page.md
    python3 question_map.py -v show=27 page.md
    python3 question_map.py -v show=item:1 page.md
    python3 question_map.py -v show=opening page.md
    python3 question_map.py -v show=drill:18 page.md
    python3 question_map.py -v show=lesson:27 page.md
    python3 question_map.py -v show=study page.md
    python3 question_map.py -v show=study:120 page.md
    python3 question_map.py -v show=route README.md
    python3 question_map.py -v show=later:24 -v elapsed=5 -v finished=yes page.md
    python3 question_map.py -v show=answer:40 -v release=yes page.md

The map gives positions, neutral names and release conditions. --guide
adds selector reminders to the map only. Check scope before selecting.
Give each setting once. For later parts, use either a confirmed release
or the actual timing and completion facts, never both. Use elapsed
only with the learner's timer, finished=yes when earlier work is done, and
release=yes only on request or when the learner confirms a stage is due.
Use release=all only for a requested whole answer section.
Use the mapped line for a standalone question. For a numbered opening
question with shared setup use item:NUMBER with the requested question
number. A later heading opens a whole stage. For one standalone later
question use its own later:LINE when due. Never widen a refusal.
study shows a whole lesson for teaching. It leaves out the folds, check
sections and labelled answers that it recognises, and marks each gap. A long
lesson stops between paragraphs and gives the study:LINE that continues it.
route lists only the lessons that a README or course map links to. It leaves
out practice pages and links that the page asks the reader to save for later.

Pass one UTF-8 page, or - for standard input. All selectors use the same
page guards. A refused selection prints only UNSAFE and its reason and
exits with status 1. Read and encoding errors give status 2 without
showing the path or page. USAGE with status 3 means one identical option
was repeated before any read. Only then, and never after a refusal,
remove just that duplicate once. Only English labels and task words are known.
Position and length cannot identify every unlabelled answer.
"""

import re
import sys
from dataclasses import dataclass
from decimal import Decimal
from re import search


class Unsafe(Exception):
    """A selection cannot be shown in full."""


# Work on normalized text for recognition. Keep the original for display.
# The patterns deliberately use ASCII ranges, including for line numbers.
ITEM = r"^[ >\t]*([0-9]+[.)]|[-*+]) +"
SAY = r"explain|describe|name|state|say|estimate|predict|justify|calculate|give|draw|sketch"
TASK = r"(^|[.!:;][*_)]* +)[^a-z0-9]*((then|now|first|please) )?"
OBJECT = r"(an?|the|all|each|every|both|its|their|this|these|how|what|which|why|when|whether|where|one|two|three|four|five|ten|[0-9]+) "
SETUP = ("code", "TABLE", "image")
EDGES = ("ANSWER", "FOLD", "fold ends")
PARTS = ("later part", "linked part")
AFTER_QUESTION = r"\?[^a-z0-9]*[a-z0-9]"
ANSWER_KEY = r"^[^a-z0-9]*(check|compare)[*_:]* (with )?(the )?answer key"
SPACES = "\u00a0\u200b\ufeff"


def lower(text):
    # Simple per-character lowercase, including dotted I and final sigma.
    if text.isascii():
        return text.lower()
    return "".join(c.lower()[0] for c in text)


def item_text(t):
    return re.sub(ITEM, "", t)


def is_item(t):
    return search(ITEM, t)


def is_letter_item(t):
    return search(r"^[^a-z0-9]*[a-h][.)]", item_text(t))


def shape(t):
    indent = len(t) - len(t.lstrip(" >\t"))
    return str(indent) + ("n" if search("[0-9]", t[indent:indent + 1]) else "b")


def list_kind(t):
    if is_letter_item(t):
        return "letter"
    return shape(t) if is_item(t) else ""


def is_heading(t):
    return search(r"^#+ ", t)


def level(t):
    return len(t) - len(t.lstrip("#"))


def is_asked(t):
    return search(r"^[^a-z0-9]*(q[0-9]*[:.)]|question([^a-z]|$))", t)


def bare_label(t):
    return not foreign(t) and search(r"^[^a-z0-9]*(q|question)[^a-z0-9]*[0-9]*[^a-z0-9]*$", t)


DEFINITION = re.compile(r"^[ >\t]*(?:(?:[-*+]|\d+[.)])[ >\t]+)*\[[^]]+\]:")
INDEXED = re.compile(r"`[a-z_]\w*(?:\[(?:[a-z_]\w*|[0-9]+)\]){2,}`", re.I)


def has_link(t):
    # Only a complete indexed expression inside code can excuse adjacent brackets.
    if "][" in t and not names_answer(t, True):
        t = INDEXED.sub("variable", t)
    return DEFINITION.match(t) or search(r"\]\s*[(\[]|\[[^]]*$|<a\s|\b(?:href|src)\s*=|https?:", t)


def first_cell(t):
    return t.partition("|")[2].partition("|")[0]


def foreign(t):
    return search(r"[^ -~\t–—‐‑“”‘’«»…•·" + SPACES + "]", t)


def blank(t):
    if search("[a-z0-9]", t):
        return False
    t = re.sub("[" + SPACES + "]", " ", t)
    t = re.sub(r"^([ \t]*>)+", "", t)
    if "|" in t:
        return "-" in t and not search(r"[^ \t|:-]", t)
    return not t.strip(" \t") or search(r"^[ \t]*(- *- *(- *)+|\* *\* *(\* *)+|_ *_ *(_ *)+)[ \t]*$", t)


def quoted(t):
    prefix = search(r"^([ \t]*>)+", t)
    return prefix[0].count(">") if prefix else 0


# Only a mark that closes something before the question may follow it.
# A bare operator, emoji or character in another alphabet may be the answer.
OPENERS = dict(zip(")]”’»」』）", "([“‘«「『（"))


def stays_open(head, run):
    opened = False
    for match in re.finditer(re.escape(run[0]) + "+", head):
        if match[0] != run:
            continue
        before = head[match.start() - 1] if match.start() else " "
        after = head[match.end():match.end() + 1]
        if opened and before != " ":
            opened = False
        elif after != " " and not search("[a-z0-9]", before):
            opened = True
    return opened


def ends_here(head, tail):
    tail = re.sub("[\u00a0\u200b]", " ", tail).rstrip(" \t")
    pos = 0
    while pos < len(tail):
        c = tail[pos]
        if pos and tail[pos:] == ".":
            return True
        if c in OPENERS:
            if head.count(OPENERS[c]) <= head.count(c):
                return False
            pos += 1
        elif c in "*_`~\"'":
            end = pos + 1
            while end < len(tail) and tail[end] == c:
                end += 1
            if not stays_open(head, tail[pos:end]):
                return False
            pos = end
        else:
            return False
    return True


def clean(t):
    head, mark, tail = t.partition("?")
    return mark and "?" not in tail and (search("[a-z0-9]", head) or foreign(head)) and ends_here(head, tail)


def mark_text(t, above):
    # Make a non-word answer visible to subsequent word-based checks.
    chunks = t.split("?")
    out = [chunks[0]]
    for index, rest in enumerate(chunks[1:], 1):
        if not search("[a-z0-9]", rest) and (
            index < len(chunks) - 1 or not ends_here(above + " " + "".join(out), rest)
        ):
            out.append("? x ")
        else:
            out.append("?")
        out.append(rest)
    return "".join(out)


def mark_tails(t, above):
    if search(r"^ *\|", t):
        cells = t.split("|")
        return "|".join([cells[0]] + [mark_text(cell, "") for cell in cells[1:]])
    return mark_text(t, above)


def answer_starts(t):
    t = item_text(t)
    if search(r"^[^a-z0-9*_]*((worked|model) )?answers? (each|these|every|before|aloud|closed) ", t):
        return False
    return search(r"^[^a-z0-9]*((worked|core|model|sample|correct) )?answers?([^a-z]|$)", t) or search(
        r"^[^a-z0-9]*(a[0-9]*[:.)]|ans[^a-z]|hint|solution|scoring|rubric)", t
    )


def answer_inside(t):
    if search(r"(answers?|ans|solutions?|hints?|explanation|expected|correct|result)[^a-z0-9]*(:|=|–|—| - | is )", t):
        return True
    if search(r"(answers?|ans|solutions?)[*_]*\.[^a-z0-9]*[a-z0-9]", t):
        return True
    # In "Drill A: ..." the A names the drill.
    unnamed = re.sub(
        r"^[^a-z0-9]*([0-9]+[.)][^a-z0-9]*)?(drill|mock|exercise|round|example|part|case|option|plan|"
        r"design|scenario|appendix|section|stage|step|set|group|team|track|region|server|worker|service|"
        r"node|client|customer) a[0-9]*[*_]*:", " ", t
    )
    return search(r"[^a-z0-9]a[0-9]*[*_]*:", unnamed)


def answer_label(t):
    t = item_text(t)
    return search(
        r"^[^a-z0-9]*((worked|core|model|sample|correct) )?(answers?|ans|a[0-9]*|hints?|solutions?|scoring|rubric)"
        r"( [0-9]+)?([^a-z0-9 ]| *$)", t
    ) and not search(r"^[^a-z0-9]*[a-z]+[/`]", t)


def answer_heading(t):
    return (search(r"(^|[^a-z])(answers?|solutions?|hints?|scoring|scores?|rubric|explanations?|debrief)([^a-z]|$)", t)
            and not is_asked(t) and not search(r"\?[^a-z0-9]*$", t))


def fold_kind(label):
    if search(r"questions?[^a-z0-9]*(then|and|before) ", label):
        return "FOLD, question"
    if search(r"(^|[^a-z])(answers?|solutions?|hints?|scoring|scores?|rubric|explanations?|explained|debrief|"
              r"compare|reveal|show|check|discussion|worked|key|why|results?|outcome|fix|repair|resolution|"
              r"diagnosis|cause|walkthrough)([^a-z]|$)", label):
        return "FOLD, answer"
    if search(r"(^|[^a-z])(questions?|prompt|changes?|twist|follow-?ups?|update|evidence|part|stage)([^a-z]|$)", label):
        return "FOLD, later part"
    return "FOLD"


def opening_heading(t):
    return search(r"^#+ *[^a-z0-9]*((the|your) )?(opening|prompt|scenario|problem|setup|situation|context|"
                  r"task|brief|requirements|constraints|facts|rules|instructions|clock)( prompt)?[^a-z0-9]*$", t)


def plain_name(text):
    """Return only a neutral item name, never the subtitle."""
    text = re.sub(r"^[^A-Za-z0-9]+", "", re.sub("<[^>]*>", "", text))
    name = search(r"^((drill|question|mock|exercise|problem|scenario|round) ([0-9]+|[a-z]))( *([:.)*_?(-]|—|–)| *$)", lower(text))
    return " (" + text[:name.end(1)] + ")" if name else ""


def section_name(line):
    if not search(r"^#+ *[^a-z0-9]*([0-9]+[.)] *)?((quick|self|knowledge)[- ]?(checks?|test|quiz)|"
                  r"check yourself|check your understanding|test yourself|((practice|review|revision|quiz|"
                  r"interview|warm-?up) )?questions|quiz|practice|exercises|drills|warm-?up)( [0-9]+)?[^a-z0-9]*$", line.low):
        return ""
    name = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", re.sub("<[^>]*>", "", line.text))
    return " (" + name + ")"


def new_drill(line):
    return search(r"^ \((drill|mock|exercise|round) ", lower(plain_name(line.text)))


# A stage can give a start time, require earlier work, or name a cue that
# only the learner can confirm. Never treat an unclear time as no time.
NUMBER_WORDS = "one two three four five six seven eight nine ten".split()
NUMBERS = {word: n for n, word in enumerate(NUMBER_WORDS, 1)}
NUMBERS.update(fifteen=15, twenty=20, thirty=30)
NUMBER = r"[0-9]+|" + "|".join(NUMBERS)
UNIT = r"s|secs?|seconds?|m|mins?|minutes?|h|hrs?|hours?"
STAGE = (
    r"((the|a|first|second|third|next|new|final|last|later|injected) )*"
    r"(changes?|update|twist|curveball|complication|escalation|requirement|interruption|"
    r"follow ?ups?|question|q|part|stage|prompt)( card| question| requirement)?( [0-9]+| [a-h])? "
)
LEAD = r"^ ((@|please|now|then|first|but|also|and) )*"
NO_TIME = -1
UNCLEAR = -2


def words(t):
    """One space around each word. Keep decimals, split units such as 5m."""
    t = re.sub(r"<[^>]*>", " ", t)
    t = re.sub(r"[0-9]+:[0-9][0-9]", " clock ", t)
    t = t.replace("@", " at ").replace("+", " plus ")
    t = re.sub(r"[^a-z0-9.]+", " ", t)
    t = re.sub(r"\.( |$)", " ", t)
    t = re.sub(r"([0-9])(" + UNIT + r") ", r"\1 \2 ", " " + t + " ")
    return re.sub(" +", " ", t)


def maybe_later(t):
    t = words(item_text(t))
    return (search(rf"^ ((at|after|from|by) )?minute ({NUMBER})", t)
            or search(rf"^ (at|after|from|by) ({NUMBER}) ({UNIT}) ", t)
            or search(rf"^ ({NUMBER}) ({UNIT}) (in|later) ", t)
            or search(r"^ (at )?t (plus )?[0-9]+ ", t))


def later_label(t):
    t = item_text(t)
    return (search(r"^[^a-z0-9]*((the|first|second|third|next|new|final|later) )?(change|update|twist|"
                   r"curveball|complication|requirement|follow-?up( question)?)( card)?( [0-9]+)?"
                   r"[*_]*( *\([^)]*\))?[*_]*(:|\.|–|—| - )", t)
            or (maybe_later(t) and search(r"^[^:–—]*(minutes?|min)( [0-9]+)?( in)?[*_)]*(:|–|—| - )", t))
            or search(r"^[^a-z0-9]*(q|question) *[0-9]* *\(?[^:.?]*(change|twist|follow-?up|minute|later)[^:.?]*[:.)]", t))


def bold_start(t):
    t = re.sub(r"^[^a-z0-9*_]+", "", t)
    m = search(r"^(\*\*|__)([^*_]+)(\*\*|__)", t)
    return (m[2], t[m.end():]) if m else ("", "")


def label_parts(t):
    sep = search(r":[^0-9]|:$|–|—| - | · |\.[*_ ]|\.$", t)
    return (t[:sep.start()], t[sep.end():]) if sep else (t, "")


def names_a_time(t):
    return (search(r" (secs?|seconds?|mins?|minutes?|hrs?|hours?|clock|half|halfway|midway|quarter|noon|midnight) ", t)
            or search(r" [0-9.]+ (s|m|h) ", t)
            or search(rf" (at|after|from|by|around|about|t|plus) ({NUMBER}) ", t))


def names_a_cue(t):
    return search(r" (at|after|when|once|until|before|by|open|opens) ", t)


def parse_number(s):
    if s in NUMBERS:
        return NUMBERS[s]
    # Compare whole minutes exactly. Rounding down could release a task early.
    digits = s.lstrip("0") or "0"
    if len(digits) > len(str(sys.maxsize)) or int(digits) > sys.maxsize:
        raise Unsafe("minute or line number is too large")
    return int(digits)


def start_minute(t):
    """Return (minute, relative). 'After 5 minutes' needs a known origin."""
    relative = False
    match = search(rf"( (at|after|from))? minute ({NUMBER}) ", t)
    if not match:
        match = (search(rf" (at|after|from) ({NUMBER}) (min|mins|minutes?)( in)? ", t)
                 or search(rf" ({NUMBER}) (min|mins|minutes?) in ", t))
        if not match:
            return NO_TIME, False
        relative = match[0].startswith(" after ")
    rest = t[:match.start()] + " @ " + t[match.end():]
    if not search(rf"^ ({STAGE})?(open (only )?)?@ ({STAGE})?$", rest):
        return NO_TIME, False
    return parse_number(search(rf" ({NUMBER}) ", match[0])[1]), relative


def stage_with_time(head):
    t = words(head)
    return start_minute(t)[0] >= 0 or (
        len(t.split()) < 10 and search(rf"^ ({STAGE})", t) and (names_a_time(t) or names_a_cue(t))
    )


def timed_label(t):
    t = item_text(t)
    head, _ = bold_start(t)
    if "?" in head:
        return False
    if head and (stage_with_time(head) or (
        search(r"^ ((the|first|second|third|next|final) )?(change|twist|curveball|follow ?up)( [0-9]+)? $", words(head))
        and (search("[0-9]", head) or search(r"^[^a-z]*[a-z0-9 -]+[^a-z0-9]*$", t))
    )):
        return True
    head, _ = label_parts(t)
    return head != t and stage_with_time(head)


def later_heading(t):
    title = "?" not in t and (
        search(r"(^|[^a-z])(changes?|twist|curveball|follow-?ups?|escalation|complication|new requirement)([^a-z]|$)", t)
        or search(r"(minute|after|part|stage) ([2-9]|[1-9][0-9])", t)
    )
    return later_label(t) or title or timed_label(t)


def page_rule(t):
    return (search(r" (changes?|twists?|curveballs?|follow ?ups?|interruptions?|cards?|(later|second|next) parts?) ", t)
            and names_a_time(t) and search(r" (open|opens|reveal|release|turn|read|unfold) ", t)
            and search(rf" minutes? ({NUMBER}) | (at|after|every|by|from) ({NUMBER}) ({UNIT}) | clock | (at|after|by) (half|halfway) ", t))


def opening_rule(s):
    t = words(s)
    match = search(r"^ (open|read|reveal|use|start|give) ((this|it|the)( (card|part|page|change))? )?"
                   rf"(only )?(at|after|from) minute (?P<minute>{NUMBER}) ", t)
    if match:
        rest = re.sub(r"^ of (the|this|your) (mock|round|drill|session|interview|clock|timer|test) ", " ", " " + t[match.end():])
        return UNCLEAR if names_a_time(rest[:80]) else parse_number(match["minute"])
    if (search(r"^ (do not|only|not before|wait|keep|stop|open|reveal) ", t)
            or search(r" (open|reveal|release|read|start) (this|it) ", t)
            or (search(r"^ (time|timing|when|starts?|due|clock) ", t) and names_a_time(t))
            or search(rf" minute ({NUMBER}) ", t) or maybe_later(s)):
        return UNCLEAR
    return NO_TIME


def finished_first(t):
    qualifiers = r"((both|your|the|all|each|2|every|these|those|previous|first|earlier|last) )*"
    condition = r" (until|till|unless|once|when|after|before|if|and|or|as) "
    return (search(condition + r"(you|both|all|they)( (have|ve|are|both|all|already|also|of|them))* "
                   r"(answer|answered|finish|finished|complete|completed|written|wrote|done|solved?|said|"
                   r"stated|explained|drawn|settled|submitted|ready|passed|tried) ", t)
            or search(condition + qualifiers +
                      r"(answers?|questions?|q|q[0-9]+|parts?|tasks?|tests?|steps?|exercise|attempt|answering|"
                      r"finishing|completing)( [0-9]+| and| q[0-9]+)* ((are|is|have|has|been) )*"
                      r"(answered|finished|complete|completed|done|written|ready|settled|pass|passed|solved) ", t)
            or search(r" (until|till|unless|once|after|@ and|@ plus|@ with|@ but) " + qualifiers +
                      r"(answers?|questions?|q|q[0-9]+|answering|finishing|completing) ", t))


def holds_back(t, comma):
    if search(r" (at|until|till|before|after|from|by) minute [a-z0-9]|^ [0-9]+ (min|mins|minutes?)( in)? $", t):
        return True
    # "Do not open this until ...", "read on when ...", "not before ...".
    action = r"open|read|reveal|unfold|release|turn|continue|start|begin"
    target = (r"( (this|it|on|the|these|next|any|card|change|part|page|section|update|twist|further|ahead|file|over|@))* "
              r"(only )?(until|till|before|unless|yet|if|when|once|after|at|from) ")
    if (search(LEAD + rf"((do not|don t|never|only|not) )*({action}|move|use|give|look)" + target, t)
            or search(rf" (do not|don t|never|only) ({action})" + target, t)
            or search(LEAD + r"(only|not|never) (before|after|until|till|at|once|when|if|from) ", t)):
        return True
    if (search(LEAD + r"((you|must|should|have|need|to) )*(wait|hold|pause|stay|stop|(keep|leave) (this|it|the (card|change|part|page))) ", t)
            and (search(r" (until|till|unless|for|before) ", t) or names_a_time(t))):
        return True
    if (search(r" (this|it|card|change|part|page|section|update|twist) ((is|only|then|must|should|not|be|stays|closed) )*"
               r"(opens?|starts?|begins?|comes|due|opened|revealed|released|for|until) ", t)
            and (names_a_time(t) or search(r" (you|your|answers?) ", t))):
        return True
    if (search(LEAD + r"((finish|complete|answer) .*(first|before|then)|(write|settle|solve) .*first) ", t)
            or search(r" (needs?|requires?) ((both|your|all|the) )+(answers?|questions?|parts?|tests?) ", t)):
        return True
    # "When you finish, compare your notes" concerns what comes next.
    if not finished_first(t) or search(r"^ (say|tell|stop|raise|let|type|note|mark|compare|check) ", t):
        return False
    return (not search(r"^ (after|when|once|before|if|until|unless) ", t) or not comma
            or search(r" (open|read|reveal|unfold|start|begin|use|turn|continue) (this|it|on|the (card|change|part|page|twist|update)) ", t))


def wait_condition(sentence, minute):
    """Remove the known start time before looking for additional conditions."""
    t = words(sentence)
    for name, n in NUMBERS.items():
        t = t.replace(f" {name} ", f" {n} ")
    for match in re.finditer(r" minute ([0-9.]+)(?= )", t):
        numeric = search(r"^([0-9]+(\.[0-9]*)?|\.[0-9]+)", match[1])
        if not numeric or Decimal(numeric[0]) != minute:
            return "unclear"
    time = rf"minute {minute}|{minute} (min|mins|minutes?)"
    t = re.sub(rf" ((at|after|from|until|till|before|by) )?({time})"
               r"( in)?( have passed| has passed| are up)?( of (the|this|your) [a-z]+)? ", " @ ", t)
    if not holds_back(t, "," in sentence):
        return ""
    if ((finished_first(t) or search(LEAD + r"(finish|complete|answer|write|settle|solve) ", t))
            and not names_a_time(t)
            and not search(r" (interviewer|partner|coach|mentor|teacher|asks?|asked|says?|tells?|signal|cue|or) ", t)):
        return "work"
    return "unclear"


@dataclass(frozen=True)
class Timing:
    due: int = NO_TIME
    vague: bool = False
    work: bool = False
    explicit: bool = False
    cue: str = ""

    def describe(self):
        if self.cue:
            return f" ({self.cue})"
        if self.vague:
            return " (time not clear)"
        if self.due < 0:
            return ""
        later = "" if self.explicit else " or later"
        work = ", after the work before it" if self.work else ""
        return f" (minute {self.due}{later}{work})"

    def check(self, release="", elapsed="", finished=""):
        if lower(release) == "yes":
            return
        if elapsed and not re.fullmatch(r"[0-9]+(\.[0-9]+)?", elapsed):
            raise Unsafe("elapsed must be a number of minutes")
        if self.cue:
            raise Unsafe(f"this part comes {self.cue}. Use release=yes only when the learner has reached it")
        if self.vague:
            raise Unsafe("the start time of this part is not clear. Use release=yes only when the learner says that its moment has come")
        # Rounding a value just below the deadline up to it opens the part early.
        if self.due >= 0 and (not elapsed or Decimal(elapsed) < self.due):
            raise Unsafe(f"not due before minute {self.due}. Use elapsed= with the minutes on the learner's timer, "
                         "or release=yes if the learner chooses to open it now")
        if self.work and lower(finished) != "yes":
            raise Unsafe("this part also waits until the work before it is finished. Use finished=yes when the learner says that it is, "
                         "or release=yes if they choose to open it now")


# Task recognition and the distinction between setup and possible results.
def plain_title(t):
    t = re.sub("^#+ *", "", t)
    if plain_name(t) or later_label(t) or timed_label(t):
        t = re.sub(r"^[^:–—]*[:–—]", "", t)
    return t


def asks(t):
    t = re.sub(r"say (done|so|stop|ready)", "", t)
    return ("?" in t or search(r"^[^a-z0-9]*((the|your) )?task[*_]*:", t)
            or search(rf"(,|[.!:;][*_)]+) +((and|then) )?({SAY}|choose|write) ", t)
            or search(TASK + rf"({SAY}|plan|trace|design|write|list|compute|work out|find|choose|decide|show|compare|implement) ", t))


def unlabel(t):
    return re.sub(r"^[^a-z0-9]*\([^)]*\)[*_]* *", "", item_text(t))


def is_task(t):
    t = unlabel(t)
    if asks(t):
        return True
    title = plain_title(t)
    if not search("[a-z]", title) and foreign(title):
        return True
    if (search(rf"(must|should|need to|have to|(task|job|goal|aim) is to|try to) ({SAY}|find|compute|work out|write|choose|decide|show|compare|design|add|count|solve) ", t)
            or search(TASK + r"(add|subtract|multiply|divide|fix|convert|simplify|translate|review|complete|identify|evaluate|solve) ", t)):
        return True
    # A sentence starting with a verb and an object can be an instruction.
    # Exclude names ("Step 2"), descriptions and directions about how to work.
    while True:
        match = search(TASK + rf"[a-z]+ ({OBJECT}|[0-9.]+[^ ]* )", t)
        if not match:
            return False
        s = words(match[0])
        t = "0" + t[match.end() - 1:]
        if search(r"(ing|[^s]s) [a-z0-9]+ $| (change|twist|update|question|part|step|stage|drill|mock|case|"
                  r"round|minute|day|option|page|figure|table|version|type|class) [0-9a-z]+ $", s):
            continue
        if not search(r"^ ((then|now|first|please) )?(the|an?|all|each|every|both|its|their|this|these|those|that|"
                      r"it|they|we|you|he|she|i|is|are|was|were|has|have|had|in|on|at|of|to|by|for|from|with|within|"
                      r"without|after|before|during|over|under|about|only|and|or|but|so|if|when|while|once|since|"
                      r"because|until|as|than|like|there|here|not|no|yes|just|even|sometimes|exactly|nearly|almost|"
                      r"up|one|two|three|four|five|ten|then|now|first|suppose|assume|given|imagine|remember|note|"
                      r"answer|run|open|read|take|spend|keep|start|stop|cover|close|wait|turn|return|skip|leave|do|use|set|check) ", s):
            return True


def is_short(t):
    return len(words(item_text(t)).split()) <= 3


def is_value(t):
    t = item_text(t)
    return "?" not in t and (not search("[a-z]", t) or search(r"^[^a-z0-9]*[0-9][0-9.,]*[^a-z0-9]*( [a-z/]+)?[^a-z0-9]*$", t))


def is_setup(t):
    t = item_text(t)
    return (search(r"^[^a-z0-9]*(setup|situation|context|constraints?|requirements?|assumptions?|facts?|limits?|"
                   r"inputs?|examples?|rules?|scope|time|time limit)[*_]*[:.]", t)
            or search(r"^[^a-z0-9]*(assume|suppose|given|imagine|allow|spend|do not|don.t|you have|you do not) ", t)
            or search(ANSWER_KEY, t))


def ends_with_result(t):
    return (search(r"[a-z0-9)][.!:][*_]* +[*_(]*[-+]?[0-9][^ ]*( [a-z]+)?[*_)]*[.!]?[*_)]* *$", t)
            and not search(r"(minutes?|mins?|seconds?|points?|marks?|hours?)[^a-z0-9]*$", t))


def timer_intro(t):
    """Only discard a time budget and directions for using the timer or files."""
    if not t:
        return True
    allocation = rf"({NUMBER}) (for (the )?(opening|change|review)|to (compare|review))"
    return re.fullmatch(
        rf"({NUMBER}) (minutes?|seconds?)(: {allocation}(, {allocation})*)?\."
        r"( (run|start|use) (a|your|your own) timer\.)?"
        r"( (answer|finish) each (question|part) before you open the next (file|part)\.)?", t)


WH = r"how|what|when|who|which|why|where"
QUESTION_START = rf"{WH}|is|are|can|will|do|does|did|was|were|could|would|should"


def item_prose(t):
    """Recognize simple emphasis and decimals without changing the printed text."""
    t = re.sub(r"\*\*([a-z]{2,})\*\*", r"\1", t.replace("’", "'"))
    t = re.sub(r"\b[0-9]+\.[0-9]+\b", "0", t)
    return re.sub(" +", " ", t)


def plain_item_text(t):
    """Reject possible labels, choices, dependencies and embedded markup."""
    t = re.sub(r"\b[0-9]{1,2}:[0-9]{2}\b", "clock", t)
    t = re.sub(r"\b(primary|foreign) key\b", r"\1 field", t)
    return (not search(r"[^a-z0-9 ,.'?%$£-]| -|- |\.[^ ]|\b[b-h]\b|\b[0-9]+\. |(?<![a-z])'|'(?![a-z])", t)
            and not names_answer(t, True)
            and not search(r"\b((q|questions?|items?|tasks?|parts?|steps?|stages?)[0-9]*|scor(?:e|ing)|rubric|key|"
                           r"bonus|clues?|marking|marks?|points?|correct|results?|options?|choices?|"
                           r"following|above|below|previous|earlier|"
                           r"next|then|later|follow-?up|change|open|reveal|release|wait|until|minute [0-9]+)\b", t))


def shared_facts(setup):
    """Check each sentence before treating the paragraph as common to every item."""
    if not setup.endswith(".") or search(r"\n\n|^ | $|(?:^|\. +)\*\*", setup, re.M):
        return False
    facts = item_prose(lower(setup.replace("\n", " ")))
    if not plain_item_text(facts):
        return False
    for sentence in facts[:-1].split(". "):
        s = re.sub(r"\balso ", "", sentence)
        if (not search(r"^[a-z]", s) or search(rf"^({QUESTION_START}|count|use)\b", s)
                or answer_starts(s + ".") or is_task(s) or opening_rule(s) != NO_TIME
                or holds_back(words(s), False)):
            return False
    return True


def needs_other_item(task):
    """Treat possible references to an omitted task or result as ambiguous."""
    return search(r"\b(it|its|this|that|these|those|they|them|their|such|same|otherwise|both|the two|"
                  r"former|latter|first|second|third|last|your (calculation|estimate|choice)|"
                  r"(from|in|using|based on) ([0-9]+|one|two|three))\b", task)


def no_task_after(rest):
    # Recognise a complete navigation instruction. A verb such as
    # "compare" alone may introduce another task on this page.
    return re.fullmatch(
        r"\](?:\([^()]*\)|\[[^]]*\])"
        r"(?:\. +(after that, |then )?(compare with|check) (?:the )?"
        r"\[the (?:answer|solution)\]\([^()]*\))?[.)* ]*", rest)


def only_navigates(block):
    if "?" in block:
        return False
    s = item_text(block)
    link = search(r"\[[^]]*", s)
    if not link:
        return search(r"^[^a-z]*(compare|check your|back to|next|previous)([^a-z]|$)", s)
    return (search(r"^[^a-z]*(compare|check your|reveal|show|back to|return|next|previous|answers?|solutions?|"
                   r"scoring|sources?|related|further reading)([^a-z]|$)", s)
            or search(r"(^|, |and |then )[^a-z]*(open|compare|check|go to|turn to|continue with)[^.?!]*\[", s)
            ) and no_task_after(s[link.end():])


def linked_step(block):
    s = item_text(block)
    link = search(r"\[([^]]*)", s)
    if "?" in s or not link:
        return False
    name = words(link[1])
    before = words(s[:link.start()])
    if search(r" (answers?|solutions?|scoring|rubric|review|debrief|notes?|key|back|clock|index|map|list|drill|mock|part 1) ", name):
        return False
    if " before you " in before or words(s).endswith(" first "):
        return False
    if not search(r" (open|go to|turn to|continue with|read|reveal|take) ((the|this|your|only|its) )*$", before):
        return False
    return (search(r"^ (after|when|once|at|then|now|from) ", before) or search(rf"^ ({STAGE})$", name)
            or search(r" (changes?|updates?|twist|follow ups?|cards?|next part|second part) ", name)
            ) and no_task_after(s[link.end():])


def marker(t, letter):
    t = item_text(t)
    if search(rf"^[^a-z0-9(]*\({letter}\)", t):
        return "("
    match = search(rf"^[^a-z0-9]*{letter}([).])", t)
    return match[1] if match else ""


def visible(t, comment):
    parts = []
    while True:
        if comment:
            _, end, t = t.partition("-->")
            if not end:
                return "".join(parts), True
        before, start, t = t.partition("<!--")
        parts.append(before)
        if not start:
            return "".join(parts), False
        comment = True


def normalize(text):
    t = lower(text)
    if search(r"^[ >\t]*#+[ \t]", t):
        t = t.lstrip(" >\t").replace("\t", " ", 1)
    else:
        heading = search(r"<h([1-6])[ >]", t)
        if heading:
            t = "#" * int(heading[1]) + " " + re.sub("<[^>]*>", "", t).lstrip(" >\t")
    t = re.sub(r'</?(strong|b)( +(class|style|id)="[^"]*")* *>', "**", t)
    t = re.sub(r'</?(em|i|u|s|mark|span|p|div|code|kbd|samp|small|center|font)( +(class|style|id|align|color)="[^"]*")* *>', "", t)
    return re.sub("？|؟", "?", t)


@dataclass
class Line:
    text: str = ""
    low: str = ""
    kind: str = ""
    had_comment: bool = False
    fenced: bool = False
    guard: str = ""
    fence_end: bool = False
    depth: int = 0
    title_zone: bool = False
    stage: int = 0
    timing: Timing = Timing()
    follows: int = 0
    rest: bool = False
    end: int = 0
    before: int = 0

    def heading(self):
        return self.kind != "code" and is_heading(self.low)

    def space(self):
        return not self.kind and blank(self.low)


class Page:
    """Classify the entire page before making any part available to a selector."""

    def __init__(self, text):
        # Only LF ends a record. A final terminator doesn't add a blank line.
        records = text.split("\n")
        if not records[-1]:
            records.pop()
        self.size = len(records)
        self.indices = range(1, self.size + 1)
        # Empty sentinels keep lookahead and lookbehind in source line numbers.
        self.lines = [Line()] + [Line(t[:-1] if t.endswith("\r") else t) for t in records] + [Line()]
        self.prepare()
        self.classify()
        self.guard_lines()
        self.find_questions()
        for line in self.lines:
            if line.follows:
                rest = self.lines[line.follows]
                rest.rest = True
                if not rest.kind:
                    rest.kind = "later part"

    def prepare(self):
        lines = self.lines
        if search(r"^---+ *$", lines[1].text):
            for i in range(2, self.size + 1):
                if search(r"^(---+|\.\.\.) *$", lines[i].text):
                    for line in lines[1:i + 1]:
                        line.kind = "hidden"
                    break
        fence = ""
        comment = html = False
        self.unclosed = False
        paragraph = ""
        for i in self.indices:
            line, prev = lines[i], lines[i - 1]
            if line.kind:
                continue
            if fence:
                line.kind = "code"
                line.fenced = True
                line.low = lower(line.text)
                s = re.sub(r"[ >\t]", "", line.text)
                if s.startswith(fence) and search(r"^(`+|~+)$", s):
                    fence = ""
                    line.fence_end = True
                continue
            text, comment = visible(line.text, comment)
            if text != line.text:
                line.had_comment = True
                line.text = text.lstrip(" ")
                if not line.text.strip(" \t"):
                    line.kind = "hidden"
                    line.text = ""
                    continue
            t = normalize(line.text)
            if blank(t) or is_item(t) or is_heading(t):
                paragraph = ""
            above = paragraph
            paragraph += " " + t
            t = mark_tails(t, above)
            if search(r"^[ >\t]*>[ \t]*$", t) and quoted(t) > max(quoted(prev.text), quoted(lines[i + 1].text)):
                t += " x "
            line.low = t
            if search(r'^ *<a (id|name)="[^"]*" */?>(</a>)? *$', t):
                line.kind = "hidden"
            elif search(r"^[ >\t]*([-*+] +|[0-9]+[.)] +)?(```|~~~)", t):
                line.kind = "code"
                fence = search(r"```+|~~~+", t)[0]
            elif (t.startswith(("    ", "\t")) and not blank(t) and not is_item(t)
                  and not search(r"</?[a-z]", lower(line.text)) and (prev.kind == "code" or blank(prev.low))):
                line.kind = "code"
            elif html or "<table" in t:
                line.kind = "TABLE"
                html = "</table" not in t
            elif (search(r"^(==+|--+) *$", t) and not prev.kind and not blank(prev.low)
                  and blank(lines[i - 2].low) and "|" not in prev.low and not is_heading(prev.low) and not is_item(prev.low)):
                prev.low = ("# " if t.startswith("=") else "## ") + prev.low
                line.kind = "hidden"

        self.unclosed = bool(fence or comment)

    def block(self, i):
        """Return the paragraph or list item and its last line."""
        end = i
        while end < self.size:
            t = self.lines[end + 1].low
            if blank(t) or is_item(t) or is_heading(t):
                break
            end += 1
        return " ".join(line.low for line in self.lines[i:end + 1]), end

    def block_has_link(self, i):
        while i <= self.size and not blank(self.lines[i].low):
            if self.lines[i].kind == "link":
                return True
            i += 1
            if i <= self.size and (is_item(self.lines[i].low) or self.lines[i].kind.startswith(EDGES + ("code", "later part"))):
                break
        return False

    def next_text(self, i, skip_hidden=False):
        while i <= self.size:
            line = self.lines[i]
            if not (line.space() or (skip_hidden and line.kind == "hidden")):
                break
            i += 1
        return i

    def fresh_line(self, i):
        prev = self.lines[i - 1].low
        return is_item(self.lines[i].low) or blank(prev) or is_heading(prev)

    def fold_label(self, i):
        s = ""
        for line in self.lines[i:min(i + 4, self.size + 1)]:
            s += " " + line.low
            if "</summary" in line.low:
                break
        return re.sub("<[^>]*>", "", s.partition("</summary")[0])

    def summary_end(self, i):
        while i <= self.size and "</summary" not in self.lines[i].low:
            i += 1
        return i

    def first_paragraph(self, i):
        if self.lines[i].kind.startswith("FOLD"):
            i = self.summary_end(i)
        i = self.next_text(i + 1, skip_hidden=True)
        parts = []
        while i <= self.size:
            line = self.lines[i]
            if blank(line.low) or line.kind.startswith(("ANSWER", "FOLD", "code", "TABLE")) or is_heading(line.low):
                break
            parts.append(" " + line.low)
            i += 1
        return "".join(parts)

    def told_to_wait(self, i):
        t = words(self.first_paragraph(i))
        return (search(r"^ (do not |only )?(open|reveal|unfold) (this|it) ((file|page|card|part|section) )?(only )?(at|after|when|once|until|from|in) ", t)
                or search(r"^ (do not |only )?read (this|it) ((file|page|card|part|section) )?(only )?(at|after|when|once|until) (your |you |minute )", t))

    def is_choice(self, i):
        style = marker(self.lines[i].low, "a")
        if style:
            for line in self.lines[i + 1:i + 12]:
                if is_heading(line.low):
                    break
                if marker(line.low, "b") == style:
                    return True
        return False

    def line_kind(self, i):
        line, prev = self.lines[i], self.lines[i - 1]
        t = line.low
        if "<details" in t:
            return fold_kind(self.fold_label(i))
        if "</details" in t:
            return "fold ends"
        if "|" in t or search(r"</?(table|tr|td|th)[ >]", t):
            return "TABLE"
        if self.is_choice(i):
            if search(AFTER_QUESTION, t) or answer_inside(t):
                return "UNSAFE"
            return "link" if has_link(t) else ""
        if is_heading(t) and (answer_starts(t) or answer_heading(t)):
            return "ANSWER"
        if answer_starts(t):
            # A wrapped instruction can start a line with "answers/ closed".
            wrapped = (not blank(prev.low) and not prev.kind.startswith(EDGES + ("heading",))
                       and "?" not in prev.low and not is_item(t))
            continued = (search(r"^[ >\t]*[*_`]*(answers?|solutions?|hints?|scoring|rubric)[*_`]*([?.,;!)]|[ \t]*$)", line.text)
                         and search(r"[a-z,][*_]* *$", prev.low))
            return "UNSAFE" if wrapped and (not answer_label(t) or continued) else "ANSWER"
        if answer_inside(t):
            return "UNSAFE"
        if search(r"!\[|<(img|svg|video)", t):
            return "image"
        if is_heading(t):
            if later_heading(t) or self.told_to_wait(i):
                return "later part"
        elif later_label(t) or ((self.fresh_line(i) or bold_start(t)[0]) and timed_label(t)):
            return "later part"
        if has_link(t):
            return "link"
        if search(AFTER_QUESTION, t):
            return "UNSAFE"
        return "heading" if is_heading(t) else ""

    def classify(self):
        rows = False
        for i in self.indices:
            line, prev = self.lines[i], self.lines[i - 1]
            t = line.low
            if line.kind or (blank(t) and "|" not in t):
                rows = False
                continue
            line.kind = self.line_kind(i)
            if line.kind != "TABLE":
                rows = False
            elif search(r"^ *\|[ :|-]+$", t) and search(r"^ *\|", prev.low):
                rows = search(r"^[^a-z0-9]*([a-z]+ )?(questions?|prompts?)[^a-z0-9]*$", first_cell(prev.low))
            elif rows and search(r"^ *\|", t):
                cell = first_cell(t)
                if (not blank(cell) and not search(r"[\\`]", cell) and not answer_starts(cell)
                        and not answer_inside(cell) and not has_link(cell) and ("?" not in cell or clean(cell))
                        and not ends_with_result(cell)):
                    line.kind = "question in table"
                    line.end = i

    def label_minute(self, i, label, heading):
        minute, relative = start_minute(words(label))
        if minute >= 0:
            return minute, relative
        head, tail = ("", "") if heading else bold_start(item_text(label))
        if not head:
            head, tail = label_parts(label)
        minute, relative = start_minute(words(head))
        if minute >= 0:
            return minute, relative
        if heading and names_a_time(words(label)):
            # A long title and its first paragraph may agree on the time.
            minute = opening_rule(self.first_paragraph(i))
            if minute >= 0 and f" minute {minute} " in words(label):
                return minute, False
        if names_a_time(words(label if heading else head)) or names_a_cue(words(head)):
            return UNCLEAR, False
        if not blank(tail) and not heading:
            return opening_rule(tail), False
        if maybe_later(tail):
            return UNCLEAR, False
        return opening_rule(self.first_paragraph(i)), False

    def stage_sentences(self, i):
        line = self.lines[i]
        top = level(line.low) if is_heading(line.low) else 0
        if line.kind.startswith("FOLD"):
            parts = [self.fold_label(i)]
            top = 6
            i = self.summary_end(i)
        else:
            parts = [line.low]
        for j in range(i + 1, self.size + 1):
            line = self.lines[j]
            t = line.low
            if line.kind.startswith(EDGES) or line.kind.endswith("later part"):
                break
            if is_heading(t) and (not top or (line.kind != "code" and level(t) <= top)):
                break
            if line.kind in ("code", "TABLE", "hidden") or blank(t):
                parts.append("\n")
            else:
                parts.append(("\n" if is_item(t) or is_heading(t) else " ") + item_text(t))
        return re.split(r'[.!?;:]+[*_)"]*(?: |\Z)|—|–| - |\(|\n', "".join(parts))

    def timing(self, i, label, heading, previous, page_clock):
        minute, relative = self.label_minute(i, label, heading)
        work = previous.work
        if minute >= 0:
            for sentence in self.stage_sentences(i):
                if not sentence or sentence == " ":
                    continue
                condition = wait_condition(sentence, minute)
                if condition == "unclear":
                    minute = UNCLEAR
                    break
                if condition == "work":
                    work = True
        vague = (minute == UNCLEAR or previous.vague or (minute == NO_TIME and page_clock)
                 or (minute >= 0 and (minute < previous.due or (relative and previous.due >= 0))))
        return Timing(max(minute, previous.due), vague, work, minute >= 0)

    def continuation(self, end):
        i = self.next_text(end + 1, skip_hidden=True)
        line = self.lines[i]
        if (i > self.size or is_heading(line.low) or line.kind.startswith(EDGES + ("later part",))
                or (self.block_has_link(i) and only_navigates(self.block(i)[0]))):
            return 0
        return i

    def guard_lines(self):
        """Track answer sections, stages and nested folds independently.

        Stage numbers increase in source order. A later fold can own a line
        while a newer label inside it controls when that line can open.
        """
        zone = later = later_no = waiting_level = 0
        label_zone = later_heads = page_clock = False
        current = 6
        folds = []
        waiting = Timing()
        times = [waiting]
        for i in self.indices:
            line = self.lines[i]
            t, kind = line.low, line.kind
            if kind.startswith("FOLD"):
                for _ in range(t.count("<details")):
                    folds.append((kind, len(times)))
                    if kind == "FOLD, later part":
                        waiting = self.timing(i, self.fold_label(i), True, waiting, page_clock)
                        waiting_level = current
                    times.append(waiting)

            if line.heading():
                current = level(t)
                if current <= zone:
                    zone = 0
                if current <= later:
                    later = 0
                if new_drill(line):
                    if not later_heads:
                        later = 0
                    waiting_level = current
                if current < waiting_level or (current == waiting_level and kind not in ("later part", "ANSWER")):
                    waiting = Timing()
                    waiting_level = 0
            elif zone and label_zone and is_asked(t) and kind != "ANSWER":
                zone = 0
            if kind == "ANSWER" and not zone:
                label_zone = not is_heading(t)
                zone = current if not label_zone or answer_label(t) else 6

            if not zone and not folds and kind in ("link", "UNSAFE", "") and not blank(t) and self.fresh_line(i):
                if not later and not is_heading(t) and page_rule(words(self.block(i)[0])):
                    page_clock = True
                if kind != "UNSAFE" and self.block_has_link(i):
                    block, end = self.block(i)
                    if linked_step(block):
                        line.kind = kind = "linked part"
                        later = waiting_level = current
                        later_heads = True
                        later_no = len(times)
                        # Keep the continuation locked until the linked task itself
                        # is finished. Expose only neutral release metadata.
                        prefix = item_text(block).partition("[")[0]
                        clock = re.fullmatch(
                            r"at minute ([0-9]+), after answering (?:[0-9]+ and [0-9]+|both), open(?: the)?",
                            prefix.strip())
                        cue = "after the answers above"
                        if clock:
                            cue = f"minute {parse_number(clock[1])}, " + cue
                        elif names_a_time(words(prefix)):
                            cue = "time not clear, " + cue
                        waiting = Timing(waiting.due, True, waiting.work, cue=cue)
                        times.append(waiting)
                        line.follows = self.continuation(end)
            if kind == "later part":
                later_heads = bool(is_heading(t))
                later = waiting_level = current
                later_no = len(times)
                waiting = self.timing(i, t, later_heads, waiting, page_clock)
                times.append(waiting)

            guard = "answer" if zone else "later" if later else ""
            line.stage = later_no if later else 0
            timer = line.stage
            for fold, number in folds:
                if fold == "FOLD, later part":
                    timer = max(timer, number)
                if guard == "answer":
                    continue
                if fold == "FOLD, answer":
                    guard = "answer"
                elif fold == "FOLD, later part":
                    guard = "later"
                    line.stage = number
                elif fold == "FOLD":
                    guard = "fold"
            line.timing = times[timer]
            line.guard = guard
            line.depth = len(folds)
            line.title_zone = zone == 1 and not label_zone
            if "</details" in t and kind != "code":
                del folds[-t.count("</details"):]
                if label_zone:
                    zone = 0

    def ends_well(self, i, j):
        """Adjacent text might be an answer, option or missing setup."""
        first, after = self.lines[i].low, self.lines[j]
        if j <= self.size and not blank(after.low):
            if not (after.kind.startswith("FOLD, ") or after.kind in ("fold ends", "ANSWER", "later part")
                    or is_heading(after.low) or is_asked(after.low)
                    or (is_item(first) and is_item(after.low) and shape(first) == shape(after.low))):
                return False
        after = self.lines[self.next_text(j)]
        if after.kind in SETUP or after.kind == "FOLD" or is_letter_item(after.low):
            return False
        if is_item(after.low) and not is_asked(after.low):
            return is_item(first) and shape(first) == shape(after.low)
        return True

    def heading_question(self, i, hush, when):
        line = self.lines[i]
        if "?" not in line.low and not is_asked(line.low):
            return
        j = self.next_text(i + 1)
        after = self.lines[j]
        # On a page titled "First answers", a fold can locate the actual answer.
        if hush and not (line.guard == "answer" and line.title_zone and not line.depth and after.kind == "FOLD, answer"):
            return
        if clean(line.low) and (j > self.size or after.kind.startswith(("FOLD, ", "ANSWER"))
                                or (is_heading(after.low) and level(after.low) <= level(line.low))):
            if hush:
                line.guard = ""
            line.kind = "question" + when
            line.end = i
        else:
            line.kind = "heading, question with text after it"

    def find_questions(self):
        setup = above = label = 0
        skip_to = 1
        for i in self.indices:
            line = self.lines[i]
            if i < skip_to or line.kind == "hidden" or line.space():
                continue
            t = line.low
            if line.heading():
                setup = above = label = 0
            hush = line.guard in ("answer", "fold")
            when = ", later part" if line.guard == "later" else ""
            if line.kind in SETUP and not hush and not line.depth:
                setup = i
            if line.kind == "question in table":
                if hush:
                    line.kind = "TABLE"
                    line.end = 0
                else:
                    line.kind += when
                    line.before = above
                continue
            if line.kind == "heading" and not bare_label(t):
                self.heading_question(i, hush, when)
                continue
            asked = is_asked(t) or label
            if (bare_label(t) and not hush and line.kind in ("", "heading")
                    and (is_heading(t) or blank(self.lines[i + 1].low))):
                label = i
                continue
            label = 0
            if hush or (not asked and (line.depth or not is_item(t))):
                if not line.kind and not hush and not line.depth:
                    above = i
                continue
            if line.kind:
                continue
            j = i + 1
            while j <= self.size:
                tail = self.lines[j]
                if blank(tail.low) or tail.kind or is_asked(tail.low) or is_item(tail.low):
                    break
                j += 1
            text = " ".join(row.low for row in self.lines[i:j])
            if clean(text) and self.ends_well(i, j):
                line.end = j - 1
                line.kind = ("question needs setup" if setup or (above and not asked) else "question") + when
                line.before = above
            elif asked or "?" in text:
                line.kind = "UNSAFE"
            else:
                above = i
            skip_to = j

    def selector_hint(self, i, kind, line, items):
        """Only annotate existing map entries. Never quote text or suggest overrides."""
        if line.guard == "answer":
            return ""
        if line.rest:
            return " [whole continuation: check scope and prerequisites first]"
        if kind == "question":
            if line.before:
                return " [earlier text omitted: confirm setup first]"
            return f" [standalone: -v show={i}]"
        if kind == "question needs setup":
            if i in items:
                return f" [with setup: -v show=item:{items[i]}]"
            return " [ask for this question and its setup]"
        if kind.startswith("question") and kind.endswith(", later part"):
            if kind != "question, later part" or line.before:
                return " [when due, ask for this question and its setup]"
            scope = "one question if standalone and due"
        elif kind in ("later part", "FOLD, later part"):
            scope = "whole stage only if all due"
        else:
            return " [wait for the preceding work]" if kind == "linked part" else ""
        timing = line.timing
        if timing.vague or timing.cue:
            return f" [{scope}: confirm the rule first]"
        if not kind.startswith("question"):
            try:
                self._later_text(i)
            except Unsafe:
                return " [when due, ask for the stage and its setup]"
        args = f"-v show=later:{i}"
        if timing.due >= 0:
            args += " -v elapsed=MINUTES"
        if timing.work:
            args += " -v finished=yes"
        return f" [{scope}: {args}]"

    def positions(self, guide=False):
        out = []
        items = None
        for i in self.indices:
            line = self.lines[i]
            k = line.kind
            if not k or k == "hidden" or (k == "code" and self.lines[i - 1].kind == "code"):
                continue
            if line.guard == "answer" and k == "heading" and plain_name(line.text):
                out.append(f"{i}: ANSWER{plain_name(line.text)}\n")
                continue
            if not k.startswith(EDGES) and line.guard in ("answer", "fold"):
                continue
            if k == "heading" and line.guard == "later":
                k = "later part, continued"
            span = f"{i}-{line.end}" if line.end > i else str(i)
            timing = line.timing.describe() if k.endswith(PARTS) else ""
            name = ""
            if not line.guard and k.startswith(("heading", "question", "UNSAFE")):
                name = plain_name(line.text) or (section_name(line) if k == "heading" else "")
            if guide and k == "question needs setup" and items is None:
                # Validate once for the page. An unsupported opening still maps.
                try:
                    stop, _, _ = self._validated_part(1)
                    _, numbers = self._opening_items(stop)
                    items = {index: number for number, index in numbers.items()}
                except Unsafe:
                    items = {}
            hint = self.selector_hint(i, k, line, items) if guide else ""
            out.append(f"{span}: {k}{timing}{name}{hint}\n")
        return "".join(out)

    def asks_more(self, n):
        """Does the text below a question title ask a task of its own?"""
        found = False
        for i in range(n + 1, self.size + 1):
            line = self.lines[i]
            t = line.low
            if (line.kind.startswith(("ANSWER", "FOLD")) or line.kind.endswith(PARTS)
                    or (is_heading(t) and level(t) <= level(self.lines[n].low))):
                break
            if line.kind in ("code", "hidden"):
                continue
            if "?" in t or is_asked(t):
                return "yes"
            # "Plan A costs 5" names a thing.
            s = item_text(lower(re.sub(r"[A-Za-z]+ [A-Z]([^A-Za-z]|$)", " ", line.text)))
            if (search(TASK + r"(find|design|write|give|name|list|describe|choose|calculate|compute|work out|return|trace|"
                       r"implement|sketch|decide|predict|build|plan|estimate|pick|propose|draw|compare|solve) " + OBJECT, s)
                    and not search(TASK + r"[a-z]+ ((a|an|the|each|every|all|one) )?(final |short |full |whole )?"
                                   r"(answers?|results?|reasons?|units?|steps?|working|calculations?|assumptions?|number as|value as)([^a-z]|$)", s)):
                return "yes"
            if search(TASK + r"(keep|count|sort|store|track|hold|merge|split|match|remove|detect|group|rank|schedule|print|show) " + OBJECT, s):
                found = True
        return "maybe" if found else "no"

    def belongs(self, i, question, own):
        """Return (belongs to the question, last line, is choices or code)."""
        lines = self.lines
        end = i
        if lines[i].kind == "code":
            while end < self.size and lines[end + 1].kind == "code" and not (end > i and lines[end].fence_end):
                end += 1
            points = search(r"(following|below|here|(this|these) (code|function|program|query|script|snippet|log|"
                            r"output|loop|method|class|commands?|file|config[a-z]*|schema|trace|example|handler|version|"
                            r"lines?|test|error|do|print|return|give|mean|show|raise|cost)s?)([^a-z]|$)", question)
            return bool(points), end, True

        kin = list_kind(lines[i].low)
        sibling = kin == list_kind(lines[own].low)
        count = asking = boxes = 0
        for j in range(i, self.size + 1):
            line = lines[j]
            t = line.low
            if line.kind.startswith(EDGES) or line.kind.endswith(PARTS) or is_heading(t):
                break
            if blank(t) or line.kind == "hidden":
                continue
            if list_kind(t) == kin:
                count += 1
                s = unlabel(self.block(j)[0])
                if search("[a-z0-9]", s) or foreign(s):
                    if "?" in s or search(rf"^[^a-z0-9]*((then|now|first) )?({SAY}) ", s):
                        asking += 1
                    elif sibling and search(TASK + rf"({SAY}|plan|trace|design|write|list|compute|find|choose|decide|show) ", s):
                        asking += 1
                if search(r"^[ >\t]*[-*+] \[ \]", t):
                    boxes += 1
            elif blank(lines[j - 1].low) and not search(r"^[ \t>]*(  |\t)", t):
                break
            end = j
        if asking == count or sibling:
            return asking == count, end, False
        points = search(r"(^|[^a-z])((of|from|between|among) (these|the following|them)|for each|following|"
                        r"options?|choices?|choose|pick|select)([^a-z]|$)", question)
        return self.is_choice(i) or (count > 1 and (boxes == count or bool(points))), end, True

    def marked_later(self, i, top):
        for j in range(i, self.size + 1):
            line = self.lines[j]
            t = line.low
            if is_heading(t) and line.kind != "ANSWER" and level(t) <= top and j > 1:
                break
            if (line.kind == "FOLD, answer" or search(ANSWER_KEY, t)
                    or (line.kind == "link" and search("compare|answer", t) and only_navigates(self.block(j)[0]))
                    or (line.kind == "ANSWER" and not search(r"^[^a-z]*(hint|scoring|rubric)", t))):
                return True
        return False

    def result_risk(self, i, question, own, told, top):
        """A short result may follow an instruction without a question mark."""
        lines = self.lines
        if lines[i].kind == "code":
            if not told or self.belongs(i, question, own)[0]:
                return ""
            code = []
            for j in range(i, self.size + 1):
                if lines[j].kind != "code":
                    break
                t = lines[j].low
                if t.strip(" \t") and not search(r"^[ >\t]*(```|~~~)", t):
                    code.append(t)
            if (len(code) > 1 or (code and not is_short(code[-1]))) and self.marked_later(i, top):
                return ""
            return "code under a task may be its answer"

        block, end = self.block(i)
        kin = list_kind(lines[i].low)
        if asks(block):
            return ""
        if not search("[a-z]", block) and foreign(block):
            return "a text in another language may be an answer"
        count = 1
        values = is_value(block)
        j = end + 1
        while kin and j <= self.size:
            if blank(lines[j].low):
                j += 1
                continue
            if list_kind(lines[j].low) != kin:
                break
            count += 1
            following, end = self.block(j)
            values = values and is_value(following)
            j = end + 1
        if kin and kin == list_kind(lines[own].low):
            if not is_task(question):
                return ""
            count = 1
        if not is_setup(block) and not search(r":[*_]*$", block):
            if count == 1:
                short = is_value(block) or (is_short(block) and (told or not lines[i].stage))
            else:
                short = told and values and not is_setup(question) and not search(TASK + r"(design|build|implement|plan|sketch) ", question)
            if short:
                return "a short line under a task may be its answer"
        if not told or is_setup(block) or self.marked_later(i, top):
            return ""
        if count > 1 and (is_setup(question) or search(
                r"(^|[^a-z])(these|following|below|(for|in) each|each (one|of|case|number|pair|line|item|system)|"
                r"choose|pick|(two|three|four|five|six|[0-9]+) (cases|situations|proposals|changes))([^a-z]|$)", question)):
            return ""
        return "text under a task may be its answer"

    def starts_block(self, i):
        t, prev = self.lines[i].low, self.lines[i - 1].low
        return (blank(prev) or is_item(t)
                or (is_letter_item(t) and (is_letter_item(prev) or search(r"[.:?!][*_)]* *$", prev))))

    def more_after(self, i, own):
        while i < self.size:
            i += 1
            line = self.lines[i]
            if line.kind == "hidden" or line.space():
                continue
            if (line.stage != own or line.guard == "answer" or is_heading(line.low)
                    or line.kind.startswith(EDGES) or line.kind.endswith(PARTS)):
                return False
            if self.block_has_link(i):
                block, end = self.block(i)
                if only_navigates(block):
                    i = end
                    continue
            return True
        return False

    def title_risk(self, start, own, top, body):
        t = self.lines[start - 1].low
        if start < 2 or not is_heading(t):
            t = self.lines[1].low if is_heading(self.lines[1].low) else ""
        t = plain_title(t)
        if is_value(body):
            return True
        if own:
            if "?" not in t:
                return asks(t)
            return (not self.marked_later(start, top) or len(words(body).split()) < 2
                    or (is_short(body) and not search(r"[.!][^a-z0-9]*$", body)))
        return is_task(t) or (is_short(body) and not search(r"^ ((drills?|practice|exercises?|mock|page|questions?|quiz)( [0-9a-z])? )?$", words(t)))

    def _validated_part(self, start, title="", top=1, own=0):
        """Validate a complete opening or stage before returning any text."""
        lines = self.lines
        out = [title]
        title_seen = start > 1
        fresh = True
        asked = picked = told = titled = False
        question = last = ""
        body = []
        own_line = until = 0
        i = start
        stop = ""
        while i <= self.size:
            line = lines[i]
            t, k = line.low, line.kind
            if k == "hidden" or line.space():
                if k != "hidden":
                    out.append((line.text if not line.text.strip(" >\t") else "") + "\n")
                fresh = True
                i += 1
                continue
            if (line.guard == "answer" or line.stage != own or k.startswith(("FOLD", "fold ends"))
                    or (k == "later part" and i > start)):
                break
            if line.heading():
                if "text after" in k or k == "UNSAFE":
                    raise Unsafe(f"the text under the heading at line {i} may be its answer")
                if body and not opening_heading(t):
                    if level(t) > top:
                        raise Unsafe(f"another section of this part starts at line {i}")
                    break
                if own:
                    out.append(line.text + "\n")
                elif not opening_heading(t):
                    if title_seen:
                        out.append(f"[a title at line {i} is not shown]\n")
                    title_seen = True
                if (asks if own else is_task)(plain_title(t)):
                    titled = True
                fresh = True
                i += 1
                continue

            if is_item(t) or is_letter_item(t):
                fresh = True
            why = ""
            if fresh and self.block_has_link(i):
                block, end = self.block(i)
                if only_navigates(block) and not self.more_after(end, own):
                    stop = "a link to another place"
                    break
                raise Unsafe(f"the part is not complete at line {i}: it needs a link")
            if k == "link":
                why = "it needs a link"
            elif k == "UNSAFE":
                why = "it may show an answer"
            elif k in ("TABLE", "image"):
                why = "it needs a " + k.lower()
            elif k == "code" and code_clue(line):
                why = "its code may show an answer"
            elif picked and i > until and not (not k and search(TASK + r"(explain|say|give|justify|choose|describe) ", t)):
                why = "text follows the choices or the code of a question"
            elif asked and i > until and (k == "code" or list_kind(t)):
                belongs, until, picked = self.belongs(i, question, own_line)
                if not belongs:
                    why = "what follows a question may be its answer"
            elif (asked and i <= until and k != "code" and list_kind(t) and list_kind(lines[own_line].low)
                  and list_kind(t) != list_kind(lines[own_line].low)):
                if not self.belongs(i, question, own_line)[0]:
                    why = "what follows a question may be its answer"
            elif k == "code":
                if body and lines[i - 1].kind != "code":
                    why = self.result_risk(i, question, own_line, told, top)
            elif body and not search("[a-z0-9]", t) and not foreign(t):
                why = "a line of symbols may be an answer"
            elif search(AFTER_QUESTION, t):
                why = "text follows a question"
            elif fresh and maybe_later(t) and i > start:
                why = "it may hold a later stage"
            elif asked and not list_kind(t):
                why = "text follows a question"

            if not why and k != "code" and body and not asked and not picked and i > until:
                if self.starts_block(i):
                    why = self.result_risk(i, question, own_line, told, top)
                elif (is_short(t) and not asks(t) and not search(r":[*_]*$", t) and blank(lines[i + 1].low)
                      and (search(r"[.!][^a-z0-9]*$", last) or (told and len(last) < 40 and search("[a-z0-9]$", last)))):
                    why = "a short last line may be an answer"
            if not why and k != "code" and not is_setup(t) and ends_with_result(t) and is_task(t):
                why = "it may hold its own result"
            if why:
                raise Unsafe(f"the part is not complete at line {i}: {why}")
            out.append(line.text + "\n")
            fresh = False
            last = t
            if k != "code":
                asked = search(r"\?[^a-z0-9]*$", t)
                if self.starts_block(i):
                    question = ""
                    own_line = i
                question += " " + t
                body.append(" " + t)
                if is_task(question):
                    told = True
            i += 1

        if not body:
            raise Unsafe("no text to show")
        text = "".join(body)
        if (not title or own) and not told and not asks(text) and (titled or self.title_risk(start, own, top, text)):
            raise Unsafe("the text under this title asks for nothing, and may be an answer")
        if search(r"[:,][^a-z0-9?]*$", last):
            raise Unsafe(f"the part ends before what it announces, at line {i}")
        after = lines[i]
        if after.kind in ("FOLD", "FOLD, question"):
            raise Unsafe(f"an unlabelled fold at line {i} may belong to it")
        if title and not own and after.kind not in ("ANSWER", "FOLD, answer"):
            raise Unsafe("the text under this heading may be its answer")
        return i, out, stop

    def part(self, start, title="", top=1, own=0, *, item=None):
        i, out, stop = self._validated_part(start, title, top, own)
        if item is not None:
            setup, numbers = self._opening_items(i)
            if item not in numbers:
                raise Unsafe("cannot isolate one opening question with its setup")
            return setup + "\n\n" + self.lines[numbers[item]].text + "\n"
        after = self.lines[i]
        reason = ", the end"
        if i <= self.size:
            reason = ": " + (stop or after.kind)
            if after.kind.endswith(PARTS):
                reason += after.timing.describe()
            if after.follows:
                reason += f". More of it starts at line {after.follows}"
        return "".join(out) + f"[stopped before line {i}{reason}]\n"

    def _item_boundary(self, stop):
        """An opening can stop at a link or apparent answer that the question needs."""
        if stop > self.size:
            return True
        boundary = self.lines[stop]
        if boundary.kind in ("link", "linked part"):
            # Only post-attempt navigation. A link "for the initial height"
            # may supply an input even when the opening treats it as navigation.
            block, end = self.block(stop)
            if not finished_first(words(block.partition("[")[0])):
                return False
            for instruction in re.split(r"\. +", block):
                if not only_navigates(instruction) or not re.fullmatch(r"[^][.?]*\[[^]]+\]\([^)]+\)\.?", instruction):
                    return False
            stop = end + 1
        elif boundary.kind in ("ANSWER", "FOLD, answer"):
            # "Answer in minutes" can be a continuation. An inline answer
            # can also leave a second drill inside the same answer zone.
            label = self.fold_label(stop) if boundary.depth else plain_title(boundary.low)
            if not answer_label(label.strip().replace("**", "")):
                return False
            if not boundary.depth and not boundary.heading() and self.next_text(stop + 1) <= self.size:
                return False
        # Even guarded text can contain a new drill without a heading. A
        # malformed fold must not hide a restarted list or a continuation.
        for row in self.lines[stop:self.size + 1]:
            if row.space():
                continue
            if (not row.guard or new_drill(row) or search(r"^ (drill|mock|round|exercise) [a-z0-9]+ ", words(row.low))
                    or search(r"</details> *\S", row.low)):
                return False
        last = self.lines[self.size]
        return last.depth == last.low.count("</details>")

    def _opening_items(self, stop):
        """Map selectable numbers to lines only after validating the whole opening."""
        refuse = Unsafe("cannot isolate one opening question with its setup")
        if not self._item_boundary(stop):
            raise refuse
        rows = self.lines[1:stop]
        if any(row.guard or row.stage or row.depth or row.had_comment or lower(row.text) != row.low
               or row.kind not in ("", "heading", "question", "question needs setup") for row in rows):
            raise refuse

        # Only a neutral drill title and a single opening/setup heading.
        # Timing instructions above an explicit opening are not problem facts.
        first = next((i for i, row in enumerate(rows) if is_item(row.low)), len(rows))
        prefix = rows[:first]
        if prefix and re.fullmatch(r"#+ (drill|mock|exercise|round)( [a-z]| [0-9]+)?", prefix[0].low):
            prefix = prefix[1:]
        headings = [i for i, row in enumerate(prefix) if row.heading()]
        if headings:
            header = headings[0]
            if (len(headings) != 1 or not re.fullmatch(r"#+ (opening|prompt|setup|scenario|context|situation)",
                                                       prefix[header].low)
                    or not timer_intro(" ".join(row.low for row in prefix[:header]).strip())):
                raise refuse
            prefix = prefix[header + 1:]

        # One paragraph of ordinary facts. No earlier task, embedded labels,
        # disguised list markers, formatting that can carry a link, or options.
        setup = "\n".join(row.text for row in prefix).strip("\n")
        if (not shared_facts(setup)
                or any(row.kind or is_letter_item(row.low) or maybe_later(row.low) for row in prefix)):
            raise refuse

        numbers = {}
        marker = None
        count = 0
        for index, row in enumerate(rows[first:], first + 1):
            if not row.text:
                continue
            match = re.fullmatch(r"([1-9][0-9]*)([.)]) +([a-z].*)", row.low)
            count += 1
            if not match or match[1] != str(count) or (marker and match[2] != marker):
                raise refuse
            marker, task = match[2], item_prose(match[3])
            # Treat member access and empty calls as words for validation.
            # Retain each name for the clue, timing and dependency checks.
            if search(r"\.(?:md|markdown|txt|html?|pdf|py|js|sql)`", task):
                raise refuse
            task = re.sub(r"`([a-z]\w*(?:\.[a-z]\w*)*)(?:\(\))?`",
                          lambda m: m[1].replace(".", " "), task)
            # A single question or a simple imperative. Wrapped, nested or
            # dependent tasks need an excerpt from the learner.
            question = row.end and re.fullmatch(rf"(?:{QUESTION_START}) ([^.?]+)\?", task)
            instruction = re.fullmatch(rf"(?:{SAY}) (?:{WH}|the|an?|your|one) ([^.?]+)\.", task)
            prompt = question or instruction
            # Allow identifiers and ratios in a task only. Keep labels,
            # paths, compound questions and references to other items closed.
            plain = re.sub(r"(?<=[a-z])[/_](?=[a-z])", "", task)
            if (not prompt or names_answer(task, True) or not plain_item_text(plain) or opening_rule(task) != NO_TIME
                    or holds_back(words(task), False) or search(rf"\b({SAY}|write|choose|list|show|find|compute)\b", prompt[1])
                    or search(rf"(?:, |\b(?:and|or) )({QUESTION_START})\b", prompt[1])
                    or search(rf"\b(?:{WH})\b", prompt[1].replace(" when ", " "))):
                raise refuse
            if count == 1 or not needs_other_item(task):
                numbers[match[1]] = index
        return setup, numbers

    def question(self, n, own=0):
        line = self.lines[n]
        if not line.end:
            raise Unsafe(f"no question can be shown from line {n}")
        rows = self.lines[n:line.end + 1]
        for row in rows:
            if row.guard in ("answer", "fold"):
                raise Unsafe(f"line {n} is closed")
            if row.stage != own:
                raise Unsafe(f"line {n} belongs to a later part. Use later:{n} when it is due")
        if "needs setup" in line.kind:
            raise Unsafe(f"the question at line {n} needs the text, code or table above it")
        if "in table" in line.kind:
            out = first_cell(line.text) + "\n"
        else:
            out = "".join(row.text + "\n" for row in rows)
        if line.before:
            out += f"[text above it, near line {line.before}, is not shown]\n"
        i = self.next_text(line.end + 1)
        after = self.lines[i]
        if after.kind == "FOLD, later part":
            out += f"[a later part follows at line {i}{after.timing.describe()}]\n"
        return out

    def drill(self, n):
        if n not in self.indices:
            raise Unsafe(f"line {n} is not the heading of an opening")
        line = self.lines[n]
        if not line.heading() or line.guard or line.kind == "UNSAFE":
            raise Unsafe(f"line {n} is not the heading of an opening")
        title = ""
        if clean(line.low):
            more = self.asks_more(n)
            if more == "yes":
                title = f"[the title at line {n} is a question too, and is not shown]\n"
            elif more == "maybe" or (plain_name(line.text) and not is_asked(line.low)):
                raise Unsafe(f"the title at line {n} may be the question, or may give the method away. Ask the learner to paste the task")
            else:
                title = line.text + "\n"
        return self.part(n + 1, title, level(line.low))

    def later(self, n, release, elapsed, finished):
        if n not in self.indices:
            raise Unsafe(f"no later part starts at line {n}")
        line = self.lines[n]
        if line.guard == "answer" or (not line.kind.endswith("later part") and not line.rest):
            raise Unsafe(f"no later part starts at line {n}")
        line.timing.check(release, elapsed, finished)
        return self._later_text(n)

    def _later_text(self, n):
        """Validate a stage for the guide or an already authorized selection."""
        line = self.lines[n]
        if line.rest:
            if line.kind == "UNSAFE":
                raise Unsafe(f"line {n} may show an answer. Ask the learner to read this part out")
            return self.part(n, "", 6, line.stage)
        if line.kind.startswith("question"):
            return self.question(n, line.stage)
        if line.kind.startswith("FOLD"):
            end = self.summary_end(n)
            if end > n + 4 or end > self.size or not search(r"</summary> *$", self.lines[end].low):
                raise Unsafe(f"the fold at line {n} has no separate text")
            label = " ".join(row.text for row in self.lines[n:end + 1])
            title = re.sub("<[^>]*>", "", label).strip(" ") + "\n"
            return self.part(end + 1, title, 0, line.stage)
        if is_heading(line.low):
            return self.part(n + 1, line.text + "\n", level(line.low), line.stage)
        return self.part(n, "", 6, line.stage)

    def lesson(self, n):
        """Show the lesson up to its first question, omitting link targets."""
        lines = self.lines
        if (n not in self.indices or lines[n].kind not in ("question", "question needs setup")
                or not lines[n].end or lines[n].guard or lines[n].stage):
            raise Unsafe(f"no question of a lesson starts at line {n}")
        # For a question in a fold the lesson ends where the fold starts.
        boundary = n
        while boundary > 1 and lines[boundary].depth:
            if lines[boundary].kind.startswith("FOLD") and lines[boundary].depth == 1:
                break
            boundary -= 1
        headings = []
        for i in self.indices:
            if lines[i].heading():
                if new_drill(lines[i]):
                    raise Unsafe("this page holds a drill, not only a lesson")
                if i < boundary:
                    headings.append(i)
        first = own = 0
        if headings:
            first, own = headings[0], headings[-1]
            for i in headings:
                if (i < own or i == first) and plain_name(lines[i].text):
                    raise Unsafe(f"a task of its own starts at line {i}")
            # A smaller heading does not end the section around the question.
            for i in reversed(headings[1:-1]):
                if level(lines[i].low) < level(lines[own].low):
                    own = i
            for i in headings[1:]:
                if plain_name(lines[i].text) or section_name(lines[i]):
                    own = min(own, i)
                    break
        out = []
        for i in range(1, boundary):
            line = lines[i]
            t, k = line.low, line.kind
            if line.guard or line.stage or k.startswith(EDGES) or search(r"(later|linked) part", k):
                raise Unsafe(f"a closed part starts before the question, at line {i}")
            if k.startswith("question"):
                raise Unsafe(f"an earlier question starts at line {i}")
            if k not in ("hidden", "code") and names_answer(t, i > own):
                raise Unsafe(f"line {i} may show an answer")
            if k == "code" and code_clue(line):
                raise Unsafe(f"the code at line {i} may show an answer")
            if k != "code" and search(r"\]\([^)]*$", t):
                raise Unsafe(f"a link at line {i} does not end there")
            if i > own and (k in ("UNSAFE", "TABLE", "image", "link") or (k != "code" and has_link(t))):
                raise Unsafe(f"line {i} beside the question may show its answer")
            if k == "hidden":
                continue
            if k == "code":
                out.append(line.text)
            elif is_heading(t) and i >= own and i > first and not section_name(line):
                name = plain_name(line.text)
                prefix = "######"[:level(t)] + name + " " if name else ""
                out.append(f"{prefix}[the title at line {i} is not shown]")
            else:
                out.append(without_targets(line.text, lines[i + 1].text))
        if boundary < n:
            end = next((i for i in range(boundary, n) if "</summary>" in lines[i].low), n)
            if not search(r"</summary> *$", lines[end].low):
                raise Unsafe(f"the fold at line {boundary} has no separate text")
            for i in range(end + 1, n):
                if lines[i].kind != "hidden" and not blank(lines[i].low):
                    raise Unsafe(f"more text stands before the question, at line {i}")
        out.append(f"[the question, line {n}]")
        out.extend(row.text for row in lines[n:lines[n].end + 1])
        out.append(f"[stopped after line {lines[n].end}]")
        return "\n".join(out) + "\n"

    def in_one_drill(self, n):
        top = 7
        for i in range(n - 1, 0, -1):
            line = self.lines[i]
            if line.heading() and level(line.low) < top:
                top = level(line.low)
                if is_heading(self.lines[n].low) and top >= level(self.lines[n].low):
                    continue
                if new_drill(line):
                    return True
        return False

    def count_items(self, n):
        """Count all questions and the uninterrupted run just before an answer.

        Group a named drill's parts together. If there is nothing before
        the answer, count the questions that follow instead.
        """
        seen, recent = set(), set()
        for start, last in ((1, n - 1), (n + 1, self.size)):
            item = top = 0
            bare = False
            i = start
            while i <= last:
                index = i
                line = self.lines[i]
                t, k = line.low, line.kind
                i += 1
                if k in ("code", "hidden"):
                    continue
                if line.guard == "answer":
                    if k in ("ANSWER", "FOLD, answer") and last < n:
                        label = t if k == "ANSWER" else self.fold_label(index)
                        if search(r" (answers?|ans|solutions?) |^ a[0-9]* $", words(label)):
                            recent.clear()
                    continue
                if is_heading(t):
                    if item and level(t) <= top and not opening_heading(t) and not later_heading(t):
                        item = 0
                    if not item and plain_name(line.text):
                        item = index
                        top = level(t)
                if not (("question" in k and not k.startswith("FOLD")) or is_asked(t)
                        or (is_item(t) and "?" in self.block(index)[0])):
                    if not blank(t) and not item and last < n:
                        recent.clear()
                    continue
                if bare and not is_asked(t):
                    bare = False
                    continue
                bare = bare_label(t)
                seen.add(item or index)
                if last < n:
                    recent.add(item or index)
                block, end = self.block(index)
                if k == "UNSAFE" and (answer_inside(t) or (block.count("?") == 1 and not clean(block))):
                    recent.clear()
                if not is_heading(t):
                    i = end + 1
            if seen:
                break
        return len(seen), len(recent)

    def answer(self, n, release):
        if n not in self.indices:
            raise Unsafe(f"no answer starts at line {n}")
        whole = lower(release) == "all"
        if lower(release) != "yes" and not whole:
            raise Unsafe("an answer opens only with release=yes, after the learner asks for it or for the review")
        lines = self.lines
        first = lines[n]
        own = level(first.low) if is_heading(first.low) else 0
        fold = first.kind.startswith("FOLD")
        if first.kind not in ("ANSWER", "FOLD, answer") and not (
            first.guard == "answer" and ((own and plain_name(first.text)) or first.kind == "later part")
        ):
            raise Unsafe(f"no answer starts at line {n}")
        label = self.fold_label(n) if fold else first.low if own else label_parts(item_text(first.low))[0]
        many = search(r" (answers|solutions|answer key) ", words(label))
        single = not whole and not self.in_one_drill(n)
        if single:
            asked, since = self.count_items(n)
            if not names_one(label) and ((many and asked > 1) or (
                    search(r" (answer|ans|solution|key) |^ a $", words(label)) and since > 1)):
                raise Unsafe("this answer follows several questions. Ask the learner to read out only theirs")

        numbered = bullets = labelled = 0
        why = ""
        i = n
        while i <= self.size:
            line = lines[i]
            t, k = line.low, line.kind
            if i > n and k != "code":
                if is_heading(t) and not fold:
                    if not own or level(t) <= own:
                        break
                    if not whole and plain_name(line.text):
                        raise Unsafe("this section answers several items. Use the line of one of them")
                if k == "later part":
                    why = ": what follows is for a later part"
                    break
                if fold and line.depth < first.depth:
                    break
                if not own and not fold:
                    if k == "TABLE":
                        why = ": a table that may belong to it"
                        break
                    if k.startswith(EDGES + ("question",)) or line.guard != "answer" or is_asked(t):
                        break
                    if (is_item(t) or (blank(lines[i - 1].low) and not blank(t))) and "?" in self.block(i)[0]:
                        break
                    if is_item(t) and is_item(first.low) and shape(t) == shape(first.low):
                        break
                if (is_item(t) and shape(t) == "0n") or search(r"^[ >\t]*([-*+] +)?[*_]+[0-9]+[*_]*[.):]", t):
                    numbered += 1
                elif is_item(t) and shape(t) == "0b":
                    bullets += 1
                if search(r"^[^a-z0-9]*(q|question|a|ans|answer) ?[0-9]+[^a-z0-9]", item_text(t)):
                    labelled += 1
            i += 1
            if fold and k == "fold ends" and line.depth == first.depth:
                break
        if single:
            items = sum(1 for row in lines if row.guard != "answer" and row.heading() and plain_name(row.text))
            if ((many and not plain_name(first.text) and (items > 1 or numbered > 1 or (bullets > 1 and not asked)))
                    or (labelled > 1 and not (items == 1 and asked == 1))):
                raise Unsafe("this section may answer several items. Ask the learner to read out only theirs")
        out = "".join(row.text + "\n" for row in lines[n:i])
        end = ", the end" if i > self.size else ""
        return out + f"[stopped before line {i}{end}{why}]\n"

    def select(self, show="", release="", elapsed="", finished=""):
        if not show:
            return self.positions()
        if show == "opening":
            return self.part(1)
        if show.startswith("item:"):
            if release or elapsed or finished or not re.fullmatch(r"item:[1-9][0-9]*", show):
                raise Unsafe("use item:NUMBER alone for one numbered opening question")
            return self.part(1, item=show[5:])
        selector = re.fullmatch(r"(?:(drill|lesson|later|answer):)?([0-9]+)", show)
        if selector:
            mode, digits = selector.groups()
            n = parse_number(digits)
            if mode == "drill":
                return self.drill(n)
            if mode == "lesson":
                return self.lesson(n)
            if mode == "later":
                return self.later(n, release, elapsed, finished)
            if mode == "answer":
                return self.answer(n, release)
            if n <= self.size:
                return self.question(n)
        raise Unsafe(f"no question can be shown from line {show}")


def names_one(t):
    t = words(t)
    if len(re.findall("[0-9]+", t)) != 1:
        return False
    return search(r" (q|question|part|item) ?[0-9]+ | (a|answer|ans|solution|hint) ?[0-9]+ |^ [0-9]+ [b-z]", t)


def names_answer(t, near):
    if search(r"(^|[^a-z])(answers?|ans|solutions?|hints?|spoilers?|expected[ _-](outputs?|results?|values?))([^a-z]|$)", t):
        return True
    t = item_text(t)
    return (search(r"^[^a-z0-9]*(the )?explanations?( (of|for|to) [^:]*)?[*_]*:", t)
            or (near and search(r"^[^a-z0-9]*(the )?(key|results?|outputs?|outcome|verdict|conclusion|because|reason|why)[*_]*:", t)))


ENDPOINT = r"https?://[a-z0-9.-]+(?::[0-9]+)?(?:/[a-z0-9]+)*/?"
API_CALL = re.compile(
    rf"""curl\s+{ENDPOINT}|[a-z_]\w*\s*=\s*(["']){ENDPOINT}\1"""
    rf"""|(?:[a-z_]\w*\.)*(?:get|post|put|fetch)\((["']){ENDPOINT}\2\)"""
)


def code_clue(line):
    t = line.low.strip()
    # Recognize whole starter statements only inside fences. A comment,
    # string containing a clue, or nonempty computed result is still suspect.
    if line.fenced and re.fullmatch(r"(?:ans|result)\s*=\s*(?:0|\[\]|\{\})", t):
        return False
    if (DEFINITION.match(t) or names_answer(t, False) or answer_starts(t) or answer_inside(t)
            or search(r"\]\(|(?:href|src|title|alt)\s*=|\b(?:rubric|scoring|grading)\b", t)):
        return True
    # A compound field name can be a configuration key. A bare choice
    # like "Key: B" could give away the answer.
    if line.fenced and re.fullmatch(r"key:\s*[a-z][a-z0-9]*(?:_[a-z0-9]+)+", t):
        return False
    if "http:" in t or "https:" in t:
        # An API endpoint in starter code is data. Don't admit free links,
        # file paths with extensions, queries, fragments or encoded text.
        return not (line.fenced and API_CALL.fullmatch(t)
                    and not search(r"answer|solution|hint|spoiler|rubric|scor|grading", t))
    return names_answer(t, True)


def without_targets(s, following):
    """Strip destinations from prose without rewriting instructional code."""
    if DEFINITION.match(s):
        if not s.partition("]:")[2].strip() or following.strip():
            raise Unsafe("a link definition may continue on another line")
        return "[a link target is not shown]"
    spans = s.split("`")
    if len(spans) % 2 == 0 or "``" in s or "\\`" in s or search(r"https?:[^\s>]*`", s, re.I):
        raise Unsafe("cannot isolate inline code")
    for i, span in enumerate(spans):
        if i % 2:
            if has_link("`" + lower(span) + "`") or search(r"\[\[|\b(?:title|alt)\s*=", span, re.I):
                raise Unsafe("cannot isolate a link inside code")
        else:
            spans[i] = prose_without_targets(span)
    return "`".join(spans)


def prose_without_targets(s):
    # Bare program text can look like a reference or an HTML start tag.
    # Don't silently shorten an expression when the author omitted code spans.
    if search(r"\w\[[^]]+\]\[|<[a-zA-Z][^<>]*?(?:&&|\|\|)", s):
        raise Unsafe("cannot distinguish code from a link")
    # Drop all attributes together, including adjacent ones and quoted '>'.
    # Never consume part of an unclosed tag and print the tail.
    s = re.sub(r"""<([a-zA-Z][\w:-]*)(?:\s(?:[^<>"']|"[^"]*"|'[^']*')*)?/?>""", r"<\1>", s)
    if search(r"<[a-zA-Z]|\b(?:href|src|title|alt)\s*=", re.sub(r"<[\w:-]+>", "", s), re.I):
        raise Unsafe("cannot isolate an HTML link")
    s = re.sub(r"""\]\([^()\\\s<>"']*\)""", "]", s)

    s = re.sub(r"\]\s*\[[^][\\\n]*\]", "]", s)
    if search(r"\]\s*[(\[]|\[\[", s):
        raise Unsafe("cannot isolate a link target")
    return re.sub(r"https?:[^\s>]*", "[link]", s, flags=re.I)


# Teaching from a lesson. Nothing below changes what the other selectors show.
COUNT = r"([0-9]+|[a-h]|one|two|three|four|five|six)"
LEADS = (r"(([0-9]+(\.[0-9]+)*[.)]?|(lesson|section|chapter|module|unit|part|week|day) [0-9]+(\.[0-9]+)*[:.]?|"
         r"an?|the|your|one|two|three|four|five|some|more|another|first|next|last|final|quick|short|small|mini|extra|"
         r"bonus|optional|recap|review|revision|practi[cs]e|warm-?up|lesson|section|chapter|unit|module|interview|"
         r"coding|hands-on|knowledge|end[- ]of[- ](chapter|lesson|section|unit|module)) )*")
# The words must end the title or stand before a subtitle. "Practice in
# production" and "Questions this answers" name subjects.
TITLE_END = (r"( " + COUNT + r")?([^a-z0-9 ]*$| *[*_]*(:|\(|–|—| - )|[.!?][*_ ]*| (for (you|this|practice|review)|"
             r"to (try|answer|practi[cs]e|ask yourself|think about)|on this|about this)( |$))")
CHECKS = re.compile(
    r"^[^a-z0-9]*" + LEADS + r"((exercises?|quiz(zes)?|questions?|practi[cs]e|drills?|mocks?|challenges?|homework|"
    r"assignments?|labs?|katas?|(self|quick|knowledge)[- ]?(checks?|tests?|assessment|quiz)|your (task|turn)|"
    r"task " + COUNT + r"|reveal|predict|try (it|this|these)( (yourself|out|now))?|think about it|"
    r"check for understanding)" + TITLE_END +
    r"|(check|test) your(self| (understanding|knowledge|answers?|work|learning|reasoning|recall|memory|predictions?))|"
    r"try (it|this|these) (yourself|before)|challenge yourself|practi[cs]e explaining|"
    r"predict (the (output|result|answer|outcome)|what|which|how|before))")
# A label can open a paragraph instead. "Predict" is left out on purpose. In a
# lesson the text after it is the teaching, not an answer kept apart.
CHECK_LABEL = re.compile(
    r"^[^a-z0-9]*((one|a|an|the|last|quick|final|another) )*((exercise|drill|quiz)( " + COUNT + r")?|"
    r"(question|challenge|problem|task) " + COUNT + r"|your (turn|task)|try (it|this)( (yourself|out|now))?|(check|test) (yourself|your understanding)|(self|quick)[- ]check)"
    r"[^a-z0-9 ]*( *[:(–—]|$)")
# These also name ordinary subjects, such as a saved checkpoint.
MAYBE_CHECKS = re.compile(r"^[^a-z0-9]*" + LEADS + r"(checkpoints?|tasks?|problems?|tests?|checks?)[^a-z0-9]*$")
# "Model answer" and "Compare your answers" name an answer. "A timeout is not
# an answer" names a subject.
ANSWER_TITLE = re.compile(
    r"^[^a-z0-9]*" + LEADS + r"(((level|case|step|stage|problem|question|task|exercise|drill) " + COUNT + r"[:,]?|worked|core|"
    r"model|sample|correct|right|strong|full|whole|good|better|best|suggested|possible|expected|reference|complete|"
    r"example|detailed|spoken|written|[a-z]+-(second|minute)) )*"
    r"(answers?|solutions?|hints?|scoring|scores?|rubrics?|explanations?|debriefs?)"
    r"([^a-z0-9 -]|$|[ -]*([^a-z0-9 -]|$)| (" + COUNT + r"|to|for|of|and|in|key|keys|sheet|guide|cues|notes?|walkthrough|sketch|"
    r"code|outline|explained|below)([^a-z]|$))|"
    r"^[^a-z0-9]*(compare|check|reveal|see|show|review|open|mark|score|grade)[^a-z].*(answers?|solutions?|hints?)([^a-z]|$)|"
    r"(rubric|scoring|debrief|answer key)[^a-z0-9]*$")
PRACTICE_PAGE = re.compile(
    r"^[^a-z0-9]*" + LEADS + r"(labs?|answers?|solutions?|quiz(zes)?|exams?|mocks?|exercise|drill)( " + COUNT + r")?([^a-z0-9 ]|$)|"
    r"(^|[^a-z])(drills|drill " + COUNT + r"|katas?|exercises|exercise [0-9]+|mock (interviews?|exams?|rounds?|tests?)|"
    r"question bank|interview questions|problem set|answer key|rubric)([^a-z]|$)|[^a-z](drill|quiz)( *[:(–—]|[^a-z0-9]*$)")
PRACTICE_NAME = re.compile(
    r"(^|[^a-z])(drills?|mocks?|quiz(zes)?|exercises?|katas?|answers|solutions|answer-?key|rubrics?|"
    r"question[-_ ]bank|(interview|practice|review)[-_ ]questions?)([^a-z]|$)|(^|/)practice/")
ASKED = r"^[^a-z0-9|]*(q|question) ?[0-9]*[*_]*[:.)]"
KEY = r"(answers?|ans|solutions?|hints?|spoilers?)( [0-9]+)?"
INLINE_ANSWER = (rf"(^|[^a-z]){KEY}[*_)]*(:|=)|[*_]{KEY}[*_]*\.|\?[^a-z0-9]*(the )?{KEY}[*_)]*(\.|–|—| - )|"
                 r"\?.*[^a-z0-9]a[0-9]*[*_]*:")
# "Short answer: it depends" is prose unless a question comes before it.
PLAIN_SUMMARY = (r"^[^a-z0-9]*((the|a|an|one) )?(simple|simplest|short|shortest|quick|naive|easy|common|usual|obvious|"
                 r"cheap|cheapest|long|longer) (answer|solution)[*_]*:")
EXPECTED = r"^[^a-z0-9]*(the )?expected (outputs?|results?|values?|answers?)[*_]*[:.]"
CODE_ANSWER = (
    r"(#|//|--|/\*|;|%)[^a-z0-9]*((the|correct|expected|model|worked) )*"
    r"(answers?|ans|solutions?|hints?|spoilers?|(expected|correct) (outputs?|results?|values?|choice|option)|"
    r"(expected|correct) *[:=])([^a-z]|$)|"
    r"^[^a-z0-9]*((the|correct|model|worked) )*(answers?|solutions?|hints?|spoilers?|expected (outputs?|results?|values?)) *:"
)
CODE_RESULT = r"(#|//|--|/\*|;|%) *(it )?(prints?|outputs?|gives|returns|result|=>|->|→)([^a-z]|$)"
# Folds that this script can't match with their end.
OTHER_FOLDS = re.compile(
    r"^[ >\t]*(([-*+]|[0-9]+[.)]) +)?(\?\?\?\+?( |$)|<(accordion|collaps|expand|spoiler|reveal|toggle|dialog|flashcard)|"
    r"(:::+|```+|~~~+) *\{?\.?(details|spoiler|collaps|toggle|dropdown|solution|answer|hint|exercise)|"
    r"\{% *(spoiler|details|collaps|expand|accordion))|\[![a-z -]+\][-+]|(^|[ (])>![^ ].*!<|"
    r"class *= *[\"'][^\"']*(spoiler|answer|solution|hidden|collaps|reveal|toggle)")
# Someone's own try. "Until you know" is not one, and nor is a job's attempt.
TRIED = (r"((you|ve|learner|reader|student|they)( [a-z0-9]+){0,3} (tried|try|tries|attempts?|attempted|finish|finished|done|"
         r"answers?|answered|solved?|completed?|written|predicted|spoken|sketched)|"
         r"(your|an|a|one|each)( (own|first|blind|full|honest|serious))* (attempts?|try|answers?|mock|drill|exercise|quiz)|"
         r"(the|that|both|those|these) (exercises?|drills?|mocks?|quiz|challenge))")
UNTIL = rf"( [a-z0-9]+){{0,14}} (until|till|before|for after)( [a-z0-9]+){{0,6}} {TRIED} "
AFTER = rf"( [a-z0-9]+){{0,6}} (after|once|when)( [a-z0-9]+){{0,4}} {TRIED} "
OPEN = r"(read|open|show|reveal|unfold|use)"
WAITS = (
    rf" (skip|leave|avoid|save|(do not|don t|never) (read|open|look|scroll|peek|unfold|reveal|continue|go)){UNTIL}",
    rf" keep( [a-z0-9]+){{0,8}} (closed|shut|folded|hidden|covered|for){UNTIL}",
    rf" (only {OPEN}|{OPEN}( [a-z0-9]+){{0,4}} only){AFTER}",
    rf" {OPEN} (this|these|(the|this) (next|rest|following|section|part|page|table|file|notes?|picture)){AFTER}",
    r" (contains?|has|have|major|mild) (the )?spoilers? | spoilers? (ahead|below|warning|alert|follow|follows) ",
    r" ((this|these|the (next|following)|the [a-z]+ below)( [a-z]+)?|the (table|page|file|section|map|list|picture|summary|readme|titles?|links?)) "
    r"(can |will |may |also )*(gives? (the |an |any |some |its |all )*([a-z]+ )?(answers?|solutions?|drills?)( [a-z0-9]+)? away|"
    r"gives? away (the |an |any |some |its |all )*([a-z]+ )?(answers?|solutions?|drills?)) ",
)
SENTENCE = r"[.!?]+[*_)\"]*(?: |$)"
STUDY_SIZE = 20000  # Characters, so that a host doesn't cut the output short.


def asks_to_wait(block):
    """Say whether a sentence tells the reader to save something for later."""
    block = re.sub(r"`[^`]*`|\]\([^)]*\)", " ", block)
    return any(search(rule, words(s)) for s in re.split(SENTENCE, block) for rule in WAITS)


def label_text(t):
    """Return the words of a label that opens a paragraph, if it has one."""
    t = item_text(t).lstrip(" >\t")
    match = search(r"^(\*{1,3}|_{1,3})([^*_]+)\1(.?)", t)
    if match and (search(r"[.:?!)] *$", match[2]) or search(r"^[a-z0-9 -]{3,24}:", match[2]) or match[3] in ("", ":", ".")):
        return match[2]
    match = search(r"^[a-z0-9 -]{3,40}[:.]( |$)", t)
    return match[0] if match else ""


def anchor(text):
    text = re.sub(r"\]\([^)]*\)", "", lower(text).lstrip("# "))
    return re.sub(" ", "-", re.sub(r"[^\w\- ]", "", text).strip())


class Lesson(Page):
    """A page opened to teach from, where questions are not being attempted.

    Leave out a part with a clear end. Refuse the page when it has none.
    """

    def __init__(self, text, path="-"):
        self.name = lower("/".join(re.split(r"[/\\]", path)[-2:]))
        super().__init__(text)
        self.gaps = None

    def prepare(self):
        super().prepare()
        for line in self.lines:
            if line.kind != "code" and "`" in line.low and not search(r"^[ >\t]*<", line.low):
                # A tag named in code is not a fold.
                line.low = re.sub(r"`[^`]*`", lambda m: re.sub(r"<(/?(details|summary))", r"\1", m[0]), line.low)

    def line_kind(self, i):
        kind = super().line_kind(i)
        if kind == "ANSWER" and self.ordinary(i):
            return "heading" if is_heading(self.lines[i].low) else ""
        return kind

    def ordinary(self, i):
        """Recognise a subject whose name only looks like an answer label."""
        line = self.lines[i]
        t = line.low
        if is_heading(t):
            if self.practice_above(i):
                return False
            return not ANSWER_TITLE.search(t.lstrip("# ")) or (
                bool(search(r"^#+ *(the |a |our )?solutions?([^a-z0-9 ]|$)", t)) and self.after_problem(i))
        if not self.fresh_line(i) and search(r"^[ >\t]*[a-z]", line.text) and not search(r"^[^a-z0-9]*[a-z]+ ?[0-9]* *[:=] *[^ ]", t):
            # A wrapped sentence can start a line with "answers".
            start = i
            while not self.fresh_line(start):
                start -= 1
            return "?" not in " ".join(row.low for row in self.lines[start:i])
        # "Answer quality" and "answer-generation calls" name parts of a system.
        t = item_text(t)
        return bool(search(r"^[^a-z0-9]*(answer|rubric|hint|solution)s?[ -][\"“']?(?!(is|are|was|key|keys|sheet|to|for|below|here|and)[^a-z])[a-z]{2,}", t)
                    and not search(r"^[^a-z0-9]*[a-z -]{1,40}[*_]*([:=]|–|—| - )", t)
                    and not search(r"^[^a-z0-9]*[a-z -]{1,24}[*_]*\.", t)
                    and not self.wondering(i) and not self.practice_above(i))

    def practice_above(self, i):
        return any(search(ASKED, line.low) or line.heading() and self.is_check(j)
                   for j, line in enumerate(self.lines[1:i], 1))

    def after_problem(self, i):
        """Tell a stated problem and its solution from a task and its answer."""
        top = level(self.lines[i].low)
        for j in range(i - 1, 0, -1):
            line = self.lines[j]
            if line.heading() and level(line.low) <= top:
                stated = search(r"^#+ *(the |a |our )?(problem|issue|symptom|limitation)s?([^a-z0-9 ]|$)", line.low)
                return level(line.low) == top and bool(stated) and not self.wondering(i)
            if self.fresh_line(j) and line.kind != "code" and is_task(line.low):
                return False
        return False

    def wondering(self, i):
        """Say whether this section has already asked the reader something."""
        for j in range(i - 1, 0, -1):
            line = self.lines[j]
            if line.kind != "code" and (search(r"\?[^a-z0-9|]*(\||$)", line.low) or search(ASKED, line.low)
                                        or search(r"(^|[.:!] )[^a-z0-9]*(predict|guess|work out) ", line.low)):
                return True
            if line.heading():
                return False
        return False

    def is_check(self, i):
        line = self.lines[i]
        title = line.low.lstrip("# ")
        if CHECKS.search(title) or section_name(line) or plain_name(line.text):
            return True
        if not MAYBE_CHECKS.search(title):
            return False
        block = self.block(self.next_text(i + 1, skip_hidden=True))[0]
        return bool(search(r"\?[^a-z0-9]*$", block)) or is_task(block)

    def later_section(self, i):
        t = self.lines[i].low
        title = words(t.lstrip("# "))
        return (later_label(t) or timed_label(t) or self.told_to_wait(i)
                or search(r"^ ((the|a|first|second|third|next|new|final|last) )?(change|twist|curveball|follow ?ups?|"
                          rf"new requirement|complication|escalation)( {COUNT})? $", title))

    def check_whole_page(self):
        """Refuse a page when a part to leave out has no clear end."""
        lines = self.lines
        if PRACTICE_NAME.search(self.name if self.name.startswith("practice/") else self.name.rpartition("/")[2]):
            raise Unsafe("the file name says that this page is for practice")
        if self.unclosed:
            raise Unsafe("a code block or comment never ends")
        first = next((i for i in self.indices if lines[i].heading()), 0)
        if first and PRACTICE_PAGE.search(lines[first].low.lstrip("# ")):
            raise Unsafe("this page is for practice, not only a lesson")
        depth = 0
        for i in self.indices:
            line = lines[i]
            t = line.low
            opens_code = line.kind == "code" and t.lstrip(" >\t").startswith(("`", "~"))
            if (line.kind != "code" or opens_code) and OTHER_FOLDS.search(lower(line.text)):
                raise Unsafe(f"line {i} opens a closed panel that this reader can't divide")
            if line.kind == "code":
                # Some renderers would treat this as a real fold.
                if search(r"</?(details|summary)", t):
                    raise Unsafe(f"the code at line {i} may hide a fold")
                continue
            for tag in re.findall(r"</?details", t):
                depth += -1 if "/" in tag else 1
                if depth < 0:
                    raise Unsafe("the folds do not match up")
            if line.heading() and new_drill(line) and not line.depth:
                raise Unsafe("this page holds a drill, not only a lesson")
            label = self.fold_label(i) if "<details" in t else t.lstrip("# ") if line.kind == "later part" else ""
            if label and (search(rf" minute ({NUMBER}) ", words(label)) or start_minute(words(label))[0] >= 0):
                raise Unsafe(f"a timed part starts at line {i}")
        if depth:
            raise Unsafe("the folds do not match up")

    def check_waiting(self):
        for i in self.indices:
            line = self.lines[i]
            if (line.depth or line.kind in ("code", "hidden") or "details" in line.kind or blank(line.low)
                    or not (line.kind == "TABLE" or self.fresh_line(i))):
                continue
            block = line.low if line.kind == "TABLE" else self.block(i)[0]
            # A check may say when to open its own panel. That part is left out already.
            if asks_to_wait(block) and (not self.gaps[i] or search(r" (next|below|rest|following|past|further|ahead|page|file|lesson) ", words(block))):
                raise Unsafe(f"the page asks to keep something for after an attempt, at line {i}")

    def find_gaps(self):
        """Give the reason that each line is left out, or an empty string."""
        lines = self.lines
        self.gaps = gaps = [""] * (self.size + 2)
        section = asked = 0
        section_why = ""
        current = 6
        i = 1
        while i <= self.size:
            line = lines[i]
            t, k = line.low, line.kind
            start = i
            if k == "code":
                while i < self.size and lines[i + 1].kind == "code" and not lines[i].fence_end:
                    i += 1
            elif k == "TABLE":
                while i < self.size and lines[i + 1].kind in ("TABLE", "question in table"):
                    i += 1
            elif line.heading():
                current = level(t)
                section = 0 if current <= section else section
                asked = 0 if current <= asked else asked
                if not section and self.is_check(i):
                    section, section_why = current, "practice section"
                elif not section and self.later_section(i):
                    section, section_why = current, "later part"
            fold = line.depth or search(r"</?details", t) and k != "code"
            if not section and not fold and k not in ("code", "TABLE", "hidden") and self.starts_check(i):
                # An answer without a label may follow, so wait for a new section.
                # After a label such as "Your turn", any heading resumes the lesson.
                asked = asked or (6 if CHECK_LABEL.search(label_text(t)) else current)
            why = ""
            if section:
                why = section_why
            elif fold:
                why = "closed panel"
            elif line.guard == "answer":
                why = "possible answer"
            elif asked:
                why = "question and what follows"
            elif k == "code" and self.code_answers(start, i) or k == "TABLE" and self.table_answers(start, i):
                why = "possible answer"
            elif k not in ("code", "TABLE") and self.fresh_line(i) and search(EXPECTED, item_text(t)):
                # The value can stand in the next paragraph or block of code.
                why = "possible answer"
                i = self.next_text(self.block(i)[1] + 1)
                if i > self.size or lines[i].heading() or lines[i].kind.startswith(EDGES):
                    i = self.block(start)[1]
                elif lines[i].kind == "code":
                    while i < self.size and lines[i + 1].kind == "code" and not lines[i].fence_end:
                        i += 1
                else:
                    i = self.block(i)[1]
            elif k != "code" and DEFINITION.match(line.text):
                # A definition owns the lines up to a gap, and indented ones after it.
                while i < self.size and (not blank(lines[i + 1].low) or lines[i + 1].text.startswith("    ")):
                    if DEFINITION.match(lines[i + 1].text) or lines[i + 1].heading():
                        break
                    i += 1
                why = "link details"
            gaps[start:i + 1] = [why] * (i + 1 - start)
            i += 1

    def starts_check(self, i):
        """Recognise a question or label whose answer may follow."""
        line = self.lines[i]
        t, k = line.low, line.kind
        if k == "linked part" or k.startswith("question"):
            return True
        if self.fresh_line(i) and not line.heading():
            label = label_text(t)
            if (search(ASKED, t) or k == "later part" and (later_label(t) or timed_label(t))
                    or label and CHECK_LABEL.search(label)):
                return True
        prose = re.sub(r"`[^`]*`|\]\([^)]*\)", " ", t)
        if not search(INLINE_ANSWER, prose):
            return False
        return (line.heading() and k != "heading" or not line.heading()) and not (
            search(PLAIN_SUMMARY, item_text(prose)) and not self.wondering(i) and not self.practice_above(i))

    def code_answers(self, start, end):
        rows = [line.low for line in self.lines[start:end + 1]]
        return (any(search(CODE_ANSWER, t) for t in rows)
                or any(search(CODE_RESULT, t) for t in rows) and self.wondering(start))

    def table_answers(self, start, end):
        cells = [cell.strip(" *_") for cell in self.lines[start].low.strip(" |").split("|")]
        rows = self.lines[start:end + 1]
        answers = [c for c in cells if search(r"^((the|correct|model|sample|worked|better) )?(answers?|solutions?|answer key)$", c)]
        if answers:
            # "Request | Answer" can record what a system did.
            facts = cells[0] in ("request", "input", "customer", "caller", "service", "system", "model", "source", "route",
                                 "issue", "symptom", "symptoms", "error", "failure", "cause")
            return (not facts or answers not in (["answer"], ["solution"]) or any("?" in row.low for row in rows)
                    or self.wondering(start) or self.practice_above(start))
        return any(row.kind == "question in table" for row in rows) and any(
            search(r"(^|[^a-z])(answers?|solutions?|repl(y|ies)|responses?|expected|results?|correct|key|"
                   r"explanations?|why)([^a-z]|$)", c) for c in cells)

    def starts_part(self, i):
        """Say whether a lesson can stop before this line and continue from it."""
        line, above = self.lines[i], self.lines[i - 1]
        if self.gaps[i] or line.kind in ("code", "TABLE", "hidden") or blank(line.low):
            return False
        if line.heading() or i == 1:
            return True
        # Keep a paragraph, list, quotation, table or block of code whole.
        return not above.text.strip() and not search(r"^([ \t>|]|[-*+] |[0-9]+[.)] )", line.text)

    def study(self, start=0):
        """Show a lesson without the folds, checks and answers it recognises."""
        self.check_whole_page()
        self.find_gaps()
        self.check_waiting()
        lines, gaps = self.lines, self.gaps
        if start and (start > self.size or start != 1 and not self.starts_part(start)):
            raise Unsafe(f"no part of the lesson starts at line {start}. Use show=study, or the line it gives")
        if not any(not gaps[i] and lines[i].kind != "hidden" and not lines[i].heading()
                   and not blank(lines[i].low) for i in self.indices):
            raise Unsafe("no lesson text stands apart from its questions")
        left_out = {anchor(lines[i].text) for i in self.indices if gaps[i] and lines[i].heading()}
        out = []
        size = 0
        i = start or 1
        while i <= self.size:
            line = lines[i]
            if size > STUDY_SIZE and self.starts_part(i):
                out.append(f"[the lesson continues: use -v show=study:{i}]")
                break
            end = i
            if gaps[i]:
                while end < self.size and (gaps[end + 1] == gaps[i]
                                           or (lines[end + 1].space() and gaps[min(end + 2, self.size)] == gaps[i])):
                    end += 1
                piece = f"[lines {i}-{end} not shown: {gaps[i]}]"
            elif line.kind == "hidden":
                i += 1
                continue
            elif line.kind == "code" or blank(line.low):
                piece = line.text
            else:
                # Clean a whole paragraph because a link or code can wrap.
                while (end < self.size and not gaps[end + 1] and not lines[end + 1].heading()
                       and lines[end + 1].kind not in ("code", "hidden") and not blank(lines[end + 1].low)
                       and not line.heading()):
                    end += 1
                try:
                    piece = study_text("\n".join(row.text for row in lines[i:end + 1]), left_out)
                except Unsafe:
                    piece = f"[lines {i}-{end} not shown: a link that cannot be hidden]"
            out.append(piece)
            size += len(piece) + 1
            i = end + 1
        else:
            out.append("[end of the lesson]")
        return "\n".join(out) + "\n"

    def route(self):
        """List the lessons that a README or course map links to, and nothing else."""
        lines = self.lines
        self.check_whole_page()
        self.find_gaps()
        found, saved = {}, set()
        left_out = 0
        for i in self.indices:
            line = lines[i]
            if line.kind in ("code", "hidden") or blank(line.low) or line.low.count("`") % 2:
                continue
            start = i
            while line.kind != "TABLE" and start > 1 and not self.fresh_line(start):
                start -= 1
            block = line.low if line.kind == "TABLE" else self.block(start)[0]
            wait = asks_to_wait(block)
            closed = line.depth or self.gaps[i] in ("practice section", "closed panel", "later part")
            for label, target in re.findall(r"(?<![!\]\w])\[([^][]+)\]\(([^()\\\s<>\"']*)\)", line.text):
                target = target.partition("#")[0]
                if not search(r"^[^:?%]+\.md$", target) or target.startswith("/"):
                    continue
                if closed or wait or search(r"(answers|solutions?|hints?|spoilers?)([^a-z]|$)", line.low):
                    saved.add(target)
                elif PRACTICE_NAME.search(lower(target)) or PRACTICE_NAME.search(lower(label)):
                    left_out += 1
                else:
                    found.setdefault(target, re.sub("[*`]", "", label))
        out = [f"{target} ({label})" for target, label in found.items() if target not in saved]
        if not out:
            raise Unsafe("no lesson link stands apart from the practice links")
        if saved or left_out:
            out.append("[links to practice, answers or material to keep for later are not listed]")
        return "\n".join(out) + "\n"

    def select(self, show="", **_):
        if show == "route":
            return self.route()
        return self.study(parse_number(show[6:]) if ":" in show else 0)


def study_text(s, left_out=()):
    """Hide link targets in one paragraph. Code in backticks is shown as it is."""
    def name(match):
        if s.count("`", 0, match.start()) % 2:
            return match[0]
        return "a part that is not shown" if match[2][:1] == "#" and match[2][1:] in left_out else match[1]

    s = re.sub(r"(?<![!\]\w])\[((?:[^][`]|`[^`]*`)+)\]\(([^()\\\s<>\"'`]*)\)", name, s)
    spans = s.split("`")
    if len(spans) % 2 == 0 or "``" in s:
        raise Unsafe("cannot isolate inline code")
    for i, span in enumerate(spans):
        if i % 2:
            if search(r"\]\(|\b(?:href|src)\s*=", span, re.I):
                raise Unsafe("cannot isolate a link inside code")
        else:
            spans[i] = prose_without_targets(re.sub(r"<https?://[^\s<>]*>", "[link]", span))
    return "`".join(spans)


def check_settings(settings):
    """Refuse ambiguous scope before opening a file or consuming stdin."""
    show = settings.get("show", "")
    if show.startswith("item:") and not re.fullmatch(r"item:[1-9][0-9]*", show):
        raise Unsafe("use item:NUMBER alone for one numbered opening question")
    if not all(settings.values()):
        raise Unsafe("empty setting")
    if not show or show in ("opening", "study", "route") or re.fullmatch(r"(?:(drill|lesson|item|study):)?[0-9]+", show):
        if settings.keys() - {"show"}:
            raise Unsafe("timing and release do not apply to this selection")
        return
    release = lower(settings.get("release", ""))
    if re.fullmatch(r"answer:[0-9]+", show):
        if settings.keys() - {"show", "release"} or release not in ("", "yes", "all"):
            raise Unsafe("invalid answer settings")
        return
    if not re.fullmatch(r"later:[0-9]+", show):
        raise Unsafe("invalid selector")
    if release and (release != "yes" or "elapsed" in settings or "finished" in settings):
        raise Unsafe("invalid or conflicting later release")
    if "finished" in settings and lower(settings["finished"]) != "yes":
        raise Unsafe("invalid completion setting")
    if "elapsed" in settings and not re.fullmatch(r"[0-9]+(\.[0-9]+)?", settings["elapsed"]):
        raise Unsafe("elapsed must be a number of minutes")


def arguments(args):
    """Read a map request or distinct -v settings and one page path."""
    settings = {}
    guide = repeated = False
    args = iter(args)
    for arg in args:
        if arg == "--":
            arg = next(args, None)
        elif arg == "--guide":
            if guide:
                if repeated:
                    raise Unsafe("duplicate option")
                repeated = True
            guide = True
            continue
        elif arg.startswith("-v"):
            assignment = arg[2:] or next(args, "")
            name, sep, value = assignment.partition("=")
            if not sep or name not in ("show", "elapsed", "finished", "release"):
                raise Unsafe("expected -v show=, elapsed=, finished= or release=")
            # POSIX can pass undecodable bytes as surrogate characters.
            # Reject them before a refusal could echo them to UTF-8 stdout.
            if search(r"[\ud800-\udfff]", value):
                raise Unsafe("option values must be valid UTF-8")
            if settings.get(name) == value and not repeated:
                # A second error anywhere still closes the route.
                repeated = True
                continue
            if ((name == "show" and value.startswith("item:") and settings)
                    or settings.get("show", "").startswith("item:")):
                raise Unsafe("use item:NUMBER alone for one numbered opening question")
            if name in settings:
                raise Unsafe("duplicate option")
            settings[name] = value
            continue
        elif arg.startswith("-") and arg != "-":
            raise Unsafe("unknown option")
        if arg is not None and next(args, None) is None:
            if guide and settings:
                raise Unsafe("--guide is for the map alone")
            check_settings(settings)
            return arg, settings, guide, repeated
        break
    raise Unsafe("expected one page")


def main(args):
    if not args or args in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    try:
        path, settings, guide, repeated = arguments(args)
        if repeated:
            print("USAGE: identical option repeated. No page read. Remove only that duplicate once, never after a refusal.")
            return 3
        if path == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as source:
                data = source.read()
        text = data.decode("utf-8")
        if re.match("study|route", settings.get("show", "")):
            page = Lesson(text, path)
        else:
            page = Page(text)
        output = page.positions(guide=True) if guide else page.select(**settings)
    except Unsafe as exc:
        print(f"UNSAFE: {exc}")
        return 1
    except UnicodeDecodeError:
        print("UNSAFE: the page is not valid UTF-8")
        return 2
    except (OSError, UnicodeError):
        # A diagnostic with the path could be a spoiler.
        print("UNSAFE: cannot read the page")
        return 2
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(main(sys.argv[1:]))
