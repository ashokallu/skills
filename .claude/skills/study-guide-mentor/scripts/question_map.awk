# Find questions in a study page without printing their answers.
#
#   awk -f question_map.awk page.md                  labels and line numbers only
#   awk -v show=29 -f question_map.awk page.md       the question that starts at 29
#   awk -v show=opening -f question_map.awk page.md  a drill page's opening
#   awk -v show=drill:18 -f question_map.awk page.md the opening under heading 18
#   awk -v show=lesson:29 -f question_map.awk page.md
#                                                    a lesson, then its first question
#   awk -v show=later:24 -v elapsed=5 -f question_map.awk page.md
#                                                    the change at line 24, when due
#   awk -v show=answer:40 -v release=yes -f question_map.awk page.md
#                                                    one answer, when they ask for it
#   the same with release=all                        a whole answer section, when they
#                                                    ask for every answer in it
#
# The map gives the minute of a later part when the page states one clearly. That
# part opens only with elapsed=<minutes on the learner's timer> at or after it. Any
# other sign of a time or a cue gives "time not clear", and so do two different times.
# Such a part opens only with release=yes: the learner said that its moment has come, or
# chose to open it now. "Minute 5, after both answers" gives "minute 5, after the work
# before it". That part needs finished=yes as well: the learner said that they are done.
# A "linked part" is a step that sends the learner to another file. The script never
# follows it.
#
# The map names an item only by a plain name, such as "Drill A" or "Question 2", and a
# section only by a common title that says nothing about its content: "Quick check".
# First it gives every line a guard: "answer", "later", "fold" or none. Every way
# of printing then goes through the same guard. It prints a whole part or none of
# it, and exits with 1 when it refuses. It does not
# understand language. An answer with no label is noticed only by where it stands
# and how short it is, and only English labels and task words are known.

# The line without its list marker.
function item_text(t) { sub(/^[ >\t]*([0-9]+[.)]|[-*+]) +/, "", t); return t }
function answer_starts(t) {
    t = item_text(t)
    # "Answer each part" and "keep the worked answer closed" are instructions.
    if (t ~ /^[^a-z0-9*_]*((worked|model) )?answers? (each|these|every|before|aloud|closed) /) return 0
    return t ~ /^[^a-z0-9]*((worked|core|model|sample|correct) )?answers?([^a-z]|$)/ ||
        t ~ /^[^a-z0-9]*(a[0-9]*[:.)]|ans[^a-z]|hint|solution|scoring|rubric)/
}
function answer_inside(t) {
    return t ~ /(answers?|ans|solutions?|hints?|explanation|expected|correct|result)[^a-z0-9]*(:|=|–|—| - | is )/ ||
        t ~ /(answers?|ans|solutions?)[*_]*\.[^a-z0-9]*[a-z0-9]/ ||
        without_name(t) ~ /[^a-z0-9]a[0-9]*[*_]*:/
}
# In "Drill A: ..." the A is a name. It is not the label of an answer.
function without_name(t) {
    sub(/^[^a-z0-9]*([0-9]+[.)][^a-z0-9]*)?(drill|mock|exercise|round|example|part|case|option|plan|design|scenario|appendix|section|stage|step|set|group|team|track|region|server|worker|service|node|client|customer) a[0-9]*[*_]*:/, " ", t)
    return t
}
# "Answer:", "**Answer**" or "Answer." alone. "Answers are folded" is a sentence.
function answer_label(t) {
    return item_text(t) ~ /^[^a-z0-9]*((worked|core|model|sample|correct) )?(answers?|ans|a[0-9]*|hints?|solutions?|scoring|rubric)( [0-9]+)?([^a-z0-9 ]| *$)/ &&
        item_text(t) !~ /^[^a-z0-9]*[a-z]+[\/`]/
}
function answer_word(t) {
    return t ~ /(^|[^a-z])(answers?|solutions?|hints?|scoring|scores?|rubric|explanations?|explained|debrief|compare|reveal|show|check|discussion|worked|key|why|results?|outcome|fix|repair|resolution|diagnosis|cause|walkthrough)([^a-z]|$)/
}
# A heading over answers. A heading that is itself a question is not one.
function answer_heading(t) { return t ~ /(^|[^a-z])(answers?|solutions?|hints?|scoring|scores?|rubric|explanations?|debrief)([^a-z]|$)/ && !is_asked(t) && t !~ /\?[^a-z0-9]*$/ }
# A label that starts a later stage of a drill, such as "Change 1:" or
# "At minute 5:". It may hold a question.
function later_label(t) {
    t = item_text(t)
    return t ~ /^[^a-z0-9]*((the|first|second|third|next|new|final|later) )?(change|update|twist|curveball|complication|requirement|follow-?up( question)?)( card)?( [0-9]+)?[*_]*( *\([^)]*\))?[*_]*(:|\.|–|—| - )/ ||
        (maybe_later(t) && t ~ /^[^:–—]*(minutes?|min)( [0-9]+)?( in)?[*_)]*(:|–|—| - )/) ||
        t ~ /^[^a-z0-9]*(q|question) *[0-9]* *\(?[^:.?]*(change|twist|follow-?up|minute|later)[^:.?]*[:.)]/
}
# "**Change at minute 5:** ..." and "Twist, 90 seconds in - ..." name a stage and
# then say when. "**Change 1**" can also stand alone on its line.
function timed_label(t, head) {
    t = item_text(t); head = bold_start(t)
    if (head ~ /\?/) return 0
    if (head != "") { if (stage_with_time(head) || words(head) ~ /^ ((the|first|second|third|next|final) )?(change|twist|curveball|follow ?up)( [0-9]+)? $/ && (head ~ /[0-9]/ || t ~ /^[^a-z]*[a-z0-9 -]+[^a-z0-9]*$/)) return 1 }
    head = label_head(t)
    return head != t && stage_with_time(head)
}
function stage_with_time(head, n, part) {
    head = words(head)
    if (start_minute(head) >= 0) return 1
    return split(head, part, " ") < 10 && head ~ ("^ (" STAGE ")") && (names_a_time(head) || names_a_cue(head))
}
# The words in bold at the start of a line: "Change 1 - 5m" in "**Change 1 - 5m** X".
function bold_start(t) {
    sub(/^[^a-z0-9*_]+/, "", t)
    return match(t, /^(\*\*|__)[^*_]+(\*\*|__)/) ? substr(t, 3, RLENGTH - 4) : ""
}
# The part of a label before its first colon, dash or full stop.
function label_head(t) {
    label_tail = ""
    if (!match(t, /:[^0-9]|:$|–|—| - | · |\.[*_ ]|\.$/)) return t
    label_tail = substr(t, RSTART + RLENGTH)
    return substr(t, 1, RSTART - 1)
}
function later_heading(t) {
    return later_label(t) || later_title(t) || timed_label(t)
}
function later_title(t) {
    return t !~ /\?/ && (t ~ /(^|[^a-z])(changes?|twist|curveball|follow-?ups?|escalation|complication|new requirement)([^a-z]|$)/ ||
        t ~ /(minute|after|part|stage) ([2-9]|[1-9][0-9])/)
}
# "At minute 5" may start a new stage, or belong to the problem. "Ten minutes."
# is only a length.
function maybe_later(t) {
    t = words(item_text(t))
    return t ~ ("^ ((at|after|from|by) )?minute (" NUMBER ")") ||
        t ~ ("^ (at|after|from|by) (" NUMBER ") (" UNIT ") ") ||
        t ~ ("^ (" NUMBER ") (" UNIT ") (in|later) ") || t ~ /^ (at )?t (plus )?[0-9]+ /
}
# A label as plain words, with one space around each: " change at minute 5 ".
function words(t) {
    gsub(/<[^>]*>/, " ", t); gsub(/[0-9]+:[0-9][0-9]/, " clock ", t)
    gsub(/@/, " at ", t); gsub(/\+/, " plus ", t)
    gsub(/[^a-z0-9.]+/, " ", t); gsub(/\.( |$)/, " ", t)
    # "10min", "90s" and "5m" are a number and a unit.
    t = " " t " "
    while (match(t, /[0-9](s|secs?|seconds?|m|mins?|minutes?|h|hrs?|hours?) /)) t = substr(t, 1, RSTART) " " substr(t, RSTART + 1)
    gsub(/ +/, " ", t)
    return t
}
# The minute in a label that holds only a stage name and one start time, or -1.
# "Change 1 (minute 5)" has one. "Change, 5 min" may be a length, so it has none.
# "after" counts from the start only when no timed stage came before.
function start_minute(t, s) {
    counts_from = 0
    if (!match(t, "( (at|after|from))? minute (" NUMBER ") ")) {
        if (!match(t, " (at|after|from) (" NUMBER ") (min|mins|minutes?)( in)? ") &&
            !match(t, " (" NUMBER ") (min|mins|minutes?) in ")) return -1
        counts_from = (substr(t, RSTART, RLENGTH) ~ /^ after /)
    }
    s = substr(t, RSTART, RLENGTH)
    t = substr(t, 1, RSTART - 1) " @ " substr(t, RSTART + RLENGTH)
    if (t !~ ("^ (" STAGE ")?(open (only )?)?@ (" STAGE ")?$")) return -1
    return minute_in(s)
}
function minute_in(s) {
    gsub(/ (at|after|from|minutes?|mins?|in)( |$)/, " ", s); gsub(/ (at|after|from|minutes?|mins?|in)( |$)/, " ", s)
    gsub(/ /, "", s)
    return s ~ /^[0-9]+$/ ? s + 0 : number[s]
}
# Any sign of a time. A form that is not known must never count as "no time".
function names_a_time(t) {
    return t ~ / (secs?|seconds?|mins?|minutes?|hrs?|hours?|clock|half|halfway|midway|quarter|noon|midnight) / ||
        t ~ / [0-9.]+ (s|m|h) / || t ~ (" (at|after|from|by|around|about|t|plus) (" NUMBER ") ")
}
# Any sign that a stage waits for something: "open at the cue", "after part 1".
function names_a_cue(t) { return t ~ / (at|after|when|once|until|before|by|open|opens) / }
# The first paragraph below a label may say when to open it: "Open this at minute
# 45 of the mock". -1: it says nothing. -2: it says something else.
function opening_rule(s, t, m) {
    m = -1
    t = words(s)
    if (match(t, "^ (open|read|reveal|use|start|give) ((this|it|the)( (card|part|page|change))? )?(only )?(at|after|from) minute (" NUMBER ") ")) {
        s = substr(t, 1, RLENGTH); t = " " substr(t, RLENGTH + 1)
        sub(/^.* minute/, "", s)
        m = minute_in(s)
        sub(/^ of (the|this|your) (mock|round|drill|session|interview|clock|timer|test) /, " ", t)
        return names_a_time(substr(t, 1, 80)) ? -2 : m
    }
    if (t ~ /^ (do not|only|not before|wait|keep|stop|open|reveal) / || t ~ / (open|reveal|release|read|start) (this|it) / ||
        (t ~ /^ (time|timing|when|starts?|due|clock) / && names_a_time(t)) || t ~ (" minute (" NUMBER ") ")) return -2
    return maybe_later(s) ? -2 : -1
}
function first_paragraph(i, s) {
    if (kind[i] ~ /^FOLD/) { for (; i <= NR && low[i] !~ /<\/summary/; i++); }
    for (i++; i <= NR && (kind[i] == "hidden" || (blank(low[i]) && kind[i] == "")); i++);
    for (s = ""; i <= NR && !blank(low[i]) && kind[i] !~ /^(ANSWER|FOLD|code|TABLE)/ && !is_heading(low[i]); i++) s = s " " low[i]
    return s
}
# "Open this at minute 28" under a title makes a page or section a later part, even
# when the title has no such word.
function told_to_wait(i, t) {
    t = words(first_paragraph(i))
    return t ~ /^ (do not |only )?(open|reveal|unfold) (this|it) ((file|page|card|part|section) )?(only )?(at|after|when|once|until|from|in) / ||
        t ~ /^ (do not |only )?read (this|it) ((file|page|card|part|section) )?(only )?(at|after|when|once|until) (your |you |minute )/
}
# When does this stage start? -1: the page gives no time for it. -2: it may give
# one that cannot be read safely, or the time is not the only thing to wait for.
function stage_minute(i, t, heading, m, from, n, k, s, w) {
    after_work = 0
    m = label_minute(i, t, heading); from = counts_from
    if (m < 0) return m
    n = split(stage_text(i), s, "\n")
    for (k = 1; k <= n; k++) {
        w = says_to_wait(s[k], m)
        if (w == 1) return -2
        if (w == 2) after_work = 1
    }
    counts_from = from
    return m
}
# The label and the text of a stage, with one sentence or clause on each line.
function stage_text(i, s, top) {
    top = is_heading(low[i]) ? level(low[i]) : 0
    if (kind[i] ~ /^FOLD/) { s = fold_label(i); top = 6; for (; i <= NR && low[i] !~ /<\/summary/; i++); }
    else s = low[i]
    for (i++; i <= NR; i++) {
        if (kind[i] ~ /^(ANSWER|FOLD|fold ends)|later part$/) break
        if (is_heading(low[i]) && kind[i] != "code" && level(low[i]) <= top) break
        if (is_heading(low[i]) && !top) break
        if (kind[i] ~ /^(code|TABLE|hidden)$/ || blank(low[i])) s = s "\n"
        else s = s (is_item(low[i]) || is_heading(low[i]) ? "\n" : " ") item_text(low[i])
    }
    gsub(/[.!?;:]+[*_)"]*( |$)|—|–| - |\(/, "\n", s)
    return s
}
# Does this sentence hold the stage back for anything except minute m? 2: only until
# the learner has finished earlier work, "once you have answered both". 1: for something
# else, "wait until minute 8". 0: no, "after 20 minutes it fails" is part of the story.
# A wrong yes only means that the learner must confirm the moment.
function says_to_wait(t, m) {
    if (!holds_back(t, m)) return 0
    t = rest_of_sentence
    return (finished_first(t) || t ~ (LEAD "(finish|complete|answer|write|settle|solve) ")) && !names_a_time(t) &&
        t !~ / (interviewer|partner|coach|mentor|teacher|asks?|asked|says?|tells?|signal|cue|or) / ? 2 : 1
}
function holds_back(t, m, comma, w, u, s) {
    comma = index(t, ","); t = words(t)
    for (w in number) gsub(" " w " ", " " number[w] " ", t)
    u = t
    rest_of_sentence = " wait 1 min "
    while (match(u, / minute [0-9.]+ /)) {
        s = substr(u, RSTART + 8, RLENGTH - 9); if (s + 0 != m) return 1
        u = substr(u, RSTART + RLENGTH - 1)
    }
    gsub(" ((at|after|from|until|till|before|by) )?(minute " m "|" m " (min|mins|minutes?))( in)?( have passed| has passed| are up)?( of (the|this|your) [a-z]+)? ", " @ ", t)
    rest_of_sentence = t
    if (t ~ / (at|until|till|before|after|from|by) minute [a-z0-9]/ || t ~ /^ [0-9]+ (min|mins|minutes?)( in)? $/) return 1
    # "Do not open this until ...", "read on when ...", "not before ...".
    if (t ~ (LEAD "((do not|don t|never|only|not) )*(open|read|reveal|unfold|release|turn|continue|move|start|begin|use|give|look)( (this|it|on|the|these|next|any|card|change|part|page|section|update|twist|further|ahead|file|over|@))* (only )?(until|till|before|unless|yet|if|when|once|after|at|from) ")) return 1
    if (t ~ / (do not|don t|never|only) (open|read|reveal|unfold|release|turn|continue|start|begin)( (this|it|on|the|these|next|any|card|change|part|page|section|update|twist|further|ahead|file|over|@))* (only )?(until|till|before|unless|yet|if|when|once|after|at|from) /) return 1
    if (t ~ (LEAD "(only|not|never) (before|after|until|till|at|once|when|if|from) ")) return 1
    if (t ~ (LEAD "((you|must|should|have|need|to) )*(wait|hold|pause|stay|stop|(keep|leave) (this|it|the (card|change|part|page))) ") && (t ~ / (until|till|unless|for|before) / || names_a_time(t))) return 1
    # "This card opens after 8 minutes."
    if (t ~ / (this|it|card|change|part|page|section|update|twist) ((is|only|then|must|should|not|be|stays|closed) )*(opens?|starts?|begins?|comes|due|opened|revealed|released|for|until) / && (names_a_time(t) || t ~ / (you|your|answers?) /)) return 1
    if (t ~ (LEAD "((finish|complete|answer) .*(first|before|then)|(write|settle|solve) .*first) ") || t ~ / (needs?|requires?) ((both|your|all|the) )+(answers?|questions?|parts?|tests?) /) return 1
    if (!finished_first(t)) return 0
    # "When you finish, compare your notes" is about what comes next, and so is "say
    # done when you finish".
    if (t ~ /^ (say|tell|stop|raise|let|type|note|mark|compare|check) /) return 0
    return t !~ /^ (after|when|once|before|if|until|unless) / || !comma || t ~ / (open|read|reveal|unfold|start|begin|use|turn|continue) (this|it|on|the (card|change|part|page|twist|update)) /
}
# "once you have answered", "after your tests pass", "minute 5 and both answers".
function finished_first(t) {
    return t ~ / (until|till|unless|once|when|after|before|if|and|or|as) (you|both|all|they)( (have|ve|are|both|all|already|also|of|them))* (answer|answered|finish|finished|complete|completed|written|wrote|done|solved?|said|stated|explained|drawn|settled|submitted|ready|passed|tried) / ||
        t ~ / (until|till|unless|once|when|after|before|if|and|or|as) ((both|your|the|all|each|2|every|these|those|previous|first|earlier|last) )*(answers?|questions?|q|q[0-9]+|parts?|tasks?|tests?|steps?|exercise|attempt|answering|finishing|completing)( [0-9]+| and| q[0-9]+)* ((are|is|have|has|been) )*(answered|finished|complete|completed|done|written|ready|settled|pass|passed|solved) / ||
        t ~ / (until|till|unless|once|after|@ and|@ plus|@ with|@ but) ((both|your|the|all|each|2|every|these|those|previous|first|earlier|last) )*(answers?|questions?|q|q[0-9]+|answering|finishing|completing) /
}
function label_minute(i, t, heading, m, head, tail) {
    m = start_minute(words(t))
    if (m >= 0) return m
    # The words in bold are the label when a line starts with them.
    head = heading ? "" : bold_start(item_text(t))
    if (head != "") { tail = item_text(t); sub(/^[^a-z0-9*_]+/, "", tail); tail = substr(tail, length(head) + 5) }
    else { head = label_head(t); tail = label_tail }
    m = start_minute(words(head))
    if (m >= 0) return m
    counts_from = 0
    # A long title and the first paragraph can both name the same minute.
    if (heading && names_a_time(words(t))) { m = opening_rule(first_paragraph(i)); if (m >= 0 && words(t) ~ (" minute " m " ")) return m }
    if (names_a_time(words(heading ? t : head)) || names_a_cue(words(head))) return -2
    if (!blank(tail) && !heading) return opening_rule(tail)
    if (maybe_later(tail)) return -2
    return opening_rule(first_paragraph(i))
}
# Record the start of stage p. A stage is never due before the one it follows.
function set_due(p, i, t, heading, m) {
    m = stage_minute(i, t, heading)
    vague[p] = (m == -2 || waiting_vague || (m >= 0 && (m < waiting || (counts_from && waiting >= 0))) || (m == -1 && page_clock))
    cue[p] = ""
    if (after_work) waiting_work = 1
    work[p] = waiting_work
    from_label[p] = (m >= 0)
    due[p] = m > waiting ? m : waiting
    waiting = due[p]; waiting_vague = vague[p]; waiting_level = cur
}
function due_text(p) {
    if (cue[p] != "") return " (" cue[p] ")"
    if (vague[p]) return " (time not clear)"
    if (due[p] < 0) return ""
    return " (minute " due[p] (from_label[p] ? "" : " or later") (work[p] ? ", after the work before it" : "") ")"
}
function check_due(p) {
    if (tolower(release) == "yes") return
    if (elapsed != "" && elapsed !~ /^[0-9]+(\.[0-9]+)?$/) refuse("elapsed must be a number of minutes")
    if (cue[p] != "") refuse("this part comes " cue[p] ". Use release=yes only when the learner has reached it")
    if (vague[p]) refuse("the start time of this part is not clear. Use release=yes only when the learner says that its moment has come")
    if (due[p] >= 0 && (elapsed == "" || elapsed + 0 < due[p]))
        refuse("not due before minute " due[p] ". Use elapsed= with the minutes on the learner's timer, or release=yes if the learner chooses to open it now")
    if (work[p] && tolower(finished) != "yes")
        refuse("this part also waits until the work before it is finished. Use finished=yes when the learner says that it is, or release=yes if they choose to open it now")
}
function opening_heading(t) {
    return t ~ /^#+ *[^a-z0-9]*((the|your) )?(opening|prompt|scenario|problem|setup|situation|context|task|brief|requirements|constraints|facts|rules|instructions|clock)( prompt)?[^a-z0-9]*$/
}
function marks(t) { return gsub(/\?/, "", t) }
# Exactly one question mark, with nothing after it that could be an answer.
function clean(t, p) { p = index(t, "?"); return marks(t) == 1 && (substr(t, 1, p) ~ /[a-z0-9]/ || foreign(substr(t, 1, p))) && ends_here(substr(t, 1, p - 1), substr(t, p + 1)) }
# May "tail" stand after a question mark? Only marks that close something in the text
# before it may, as in "**Why?**", and then one full stop. "✗", "+", "?\" and a word in
# any other alphabet can each be the whole answer.
function ends_here(head, tail, c, closed) {
    gsub("\302\240|\342\200\213", " ", tail); sub(/[ \t]+$/, "", tail)
    for (closed = 0; tail != "" && !(closed && tail == "."); closed = 1) {
        c = closing_mark(head, tail)
        if (c == "") return 0
        tail = substr(tail, length(c) + 1)
    }
    return 1
}
# The mark at the start of "tail", when "head" holds the mark that it closes.
function closing_mark(head, tail, i, c, run) {
    for (i = 1; i in close_mark; i++) {
        c = close_mark[i]
        if (index(tail, c) == 1) return count_of(head, open_mark[i]) > count_of(head, c) ? c : ""
    }
    c = substr(tail, 1, 1)
    if (c == "" || index("*_`~\"'", c) == 0) return ""
    for (run = c; substr(tail, length(run) + 1, 1) == c; run = run c);
    return stays_open(head, c, run) ? run : ""
}
# Does "head" open this run of marks without closing it? "5 * 6" opens nothing.
function stays_open(head, c, run, p, n, was, next_one, open) {
    open = 0; was = " "
    while ((p = index(head, c))) {
        if (p > 1) was = substr(head, p - 1, 1)
        head = substr(head, p)
        for (n = 1; substr(head, n + 1, 1) == c; n++);
        next_one = substr(head, n + 1, 1); head = substr(head, n + 1)
        if (n == length(run)) {
            if (open && was != " ") open = 0
            else if (next_one != " " && was !~ /[a-z0-9]/) open = 1
        }
        was = c
    }
    return open
}
function count_of(t, s, n, p) { for (n = 0; (p = index(t, s)); n++) t = substr(t, p + length(s)); return n }
# Give an answer of symbols or of another alphabet a plain letter in front, so that
# every later check sees that text follows the question. "above" is the paragraph so
# far, where a mark can open. The cells of a table row are separate texts.
function mark_tails(t, above, out, cell, n, i) {
    if (t ~ /^ *\|/) {
        n = split(t, cell, "|"); out = cell[1]
        for (i = 2; i <= n; i++) out = out "|" mark_text(cell[i], "")
        return out
    }
    return mark_text(t, above)
}
function mark_text(t, above, out, p, rest) {
    out = ""
    while ((p = index(t, "?"))) {
        out = out substr(t, 1, p); t = substr(t, p + 1)
        p = index(t, "?"); rest = p ? substr(t, 1, p - 1) : t
        if (rest !~ /[a-z0-9]/ && (p || !ends_here(above " " substr(out, 1, length(out) - 1), rest))) out = out " x "
    }
    return out t
}
# Is there nothing to read here? Only an empty line, an empty line of a quote, a rule
# of three marks and the line under a table's head are blank. "==" can be an answer.
function blank(t) {
    if (t ~ /[a-z0-9]/) return 0
    gsub("\302\240|\342\200\213|\357\273\277", " ", t); sub(/^([ \t]*>)+/, "", t)
    if (t ~ /\|/) return t ~ /^[ \t|:-]*-[ \t|:-]*$/
    return t ~ /^[ \t]*$/ || t ~ /^[ \t]*(- *- *(- *)+|\* *\* *(\* *)+|_ *_ *(_ *)+)[ \t]*$/
}
# How many quote marks start this line?
function quoted(t) { if (!match(t, /^([ \t]*>)+/)) return 0; t = substr(t, 1, RLENGTH); return gsub(/>/, "", t) }
# Any character outside plain ASCII, apart from common punctuation and spaces.
function foreign(t) {
    gsub(/[ -~\t]/, "", t)
    if (t == "") return 0
    gsub(/–|—|‐|‑|“|”|‘|’|«|»|…|•|·/, "", t); gsub("\302\240|\342\200\213|\357\273\277", "", t)
    return t != ""
}
function level(t) { match(t, /^#+/); return RLENGTH }
function is_heading(t) { return t ~ /^#+ / }
function is_item(t) { return t ~ /^[ >\t]*([0-9]+[.)]|[-*+]) / }
function is_asked(t) { return t ~ /^[^a-z0-9]*(q[0-9]*[:.)]|question([^a-z]|$))/ }
# "### Question 1" or "**Question.**" with nothing after the label.
function bare_label(t) { return !foreign(t) && t ~ /^[^a-z0-9]*(q|question)[^a-z0-9]*[0-9]*[^a-z0-9]*$/ }
function is_table(t) { return t ~ /\|/ || t ~ /<\/?(table|tr|td|th)[ >]/ }
function is_image(t) { return t ~ /!\[|<(img|svg|video)/ }
function has_link(t) { return t ~ /\]\(|\]\[|^ *\[[^]]*\]:|\[[^]]*$|<a |https?:/ }
function first_cell(s, part) { split(s, part, "|"); return part[2] }
# Two items of the same list: same indent and the same kind of marker.
function shape(t) { match(t, /^[ >\t]*/); return RLENGTH (substr(t, RLENGTH + 1, 1) ~ /[0-9]/ ? "n" : "b") }
function setup_kind(k) { return k == "code" || k == "TABLE" || k == "image" }
# In a table cell the question mark is optional, but nothing may follow it.
function is_asked_with_answer(t) { return marks(t) > 1 || (marks(t) == 1 && !clean(t)) }
# The words on a fold's label, without tags. They may be on the next lines.
function fold_label(i, j, s) {
    s = ""
    for (j = i; j <= NR && j < i + 4; j++) {
        s = s " " low[j]
        if (low[j] ~ /<\/summary/) break
    }
    sub(/<\/summary.*/, "", s); gsub(/<[^>]*>/, "", s)
    return s
}
# "The question, then the answer": a labelled question inside may be shown.
function mixed_fold(s) { return s ~ /questions?[^a-z0-9]*(then|and|before) / }
# A fold that holds the next stage, so it can be released when it is due.
function later_fold(s) {
    return s ~ /(^|[^a-z])(questions?|prompt|changes?|twist|follow-?ups?|update|evidence|part|stage)([^a-z]|$)/
}
# "(a) ...", "a) ..." or "a. ..." is a choice when a matching "b" follows it.
function marker(t, letter) {
    t = item_text(t)
    if (t ~ ("^[^a-z0-9(]*\\(" letter "\\)")) return "("
    if (t ~ ("^[^a-z0-9]*" letter "\\)")) return ")"
    if (t ~ ("^[^a-z0-9]*" letter "\\.")) return "."
    return ""
}
function is_choice(i, j, m) {
    m = marker(low[i], "a")
    if (m == "") return 0
    for (j = i + 1; j <= NR && j < i + 12 && !is_heading(low[j]); j++) if (marker(low[j], "b") == m) return 1
    return 0
}
function is_letter_item(t) { return item_text(t) ~ /^[^a-z0-9]*[a-h][.)]/ }
# May a question end here? Text that touches its last line could be an answer,
# an option or the rest of the question.
function ends_well(i, j, k) {
    if (j <= NR && !blank(low[j])) {
        k = kind[j]
        if (!(k ~ /^FOLD, / || k == "fold ends" || k == "ANSWER" || k == "later part" || is_heading(low[j]) ||
              is_asked(low[j]) || (is_item(low[i]) && is_item(low[j]) && shape(low[i]) == shape(low[j])))) return 0
    }
    for (; j <= NR && blank(low[j]) && kind[j] == ""; j++);
    if (j > NR) return 1
    if (setup_kind(kind[j]) || kind[j] == "FOLD" || is_letter_item(low[j])) return 0
    if (is_item(low[j]) && !is_asked(low[j]))
        return is_item(low[i]) && shape(low[i]) == shape(low[j])
    return 1
}
# "Drill A" from "## Drill A: Slow provider". Never any other word of the title.
function plain_name(s, t) {
    gsub(/<[^>]*>/, "", s); sub(/^[^A-Za-z0-9]+/, "", s); t = tolower(s)
    if (!match(t, /^(drill|question|mock|exercise|problem|scenario|round) ([0-9]+|[a-z])( *([:.)*_?(-]|—|–)| *$)/)) return ""
    match(t, /^[a-z]+ [a-z0-9]+/)
    return " (" substr(s, 1, RLENGTH) ")"
}
# "Quick check" from "## Quick check". Only a whole title that is common to any subject.
function section_name(i, s) {
    if (low[i] !~ /^#+ *[^a-z0-9]*([0-9]+[.)] *)?((quick|self|knowledge)[- ]?(checks?|test|quiz)|check yourself|check your understanding|test yourself|((practice|review|revision|quiz|interview|warm-?up) )?questions|quiz|practice|exercises|drills|warm-?up)( [0-9]+)?[^a-z0-9]*$/) return ""
    s = line[i]; gsub(/<[^>]*>/, "", s); sub(/^[^A-Za-z0-9]+/, "", s); sub(/[^A-Za-z0-9]+$/, "", s)
    return " (" s ")"
}
function page_rule(t) {
    return t ~ / (changes?|twists?|curveballs?|follow ?ups?|interruptions?|cards?|(later|second|next) parts?) / && names_a_time(t) &&
        t ~ / (open|opens|reveal|release|turn|read|unfold) / && t ~ (" minutes? (" NUMBER ") | (at|after|every|by|from) (" NUMBER ") (" UNIT ") | clock | (at|after|by) (half|halfway) ")
}
function new_drill(i) { return tolower(plain_name(line[i])) ~ /^ \((drill|mock|exercise|round) / }
# What does the text under a title that asks something ask for? 2: something of its
# own. 1: perhaps, "Keep the ten highest". 0: nothing, or only how to answer the title:
# "1. Each takes 100", "Show your working", "Explain why".
function asks_more(n, i, t, s, found) {
    found = 0
    for (i = n + 1; i <= NR && kind[i] !~ /^(ANSWER|FOLD)|(later|linked) part$/ && !(is_heading(low[i]) && level(low[i]) <= level(low[n])); i++) {
        t = low[i]
        if (kind[i] == "code" || kind[i] == "hidden") continue
        if (t ~ /\?/ || is_asked(t)) return 2
        # "Plan A costs 5" names a thing.
        s = line[i]; gsub(/[A-Za-z]+ [A-Z]([^A-Za-z]|$)/, " ", s); s = item_text(tolower(s))
        if (s ~ (TASK "(find|design|write|give|name|list|describe|choose|calculate|compute|work out|return|trace|implement|sketch|decide|predict|build|plan|estimate|pick|propose|draw|compare|solve) " OBJECT) &&
            s !~ (TASK "[a-z]+ ((a|an|the|each|every|all|one) )?(final |short |full |whole )?(answers?|results?|reasons?|units?|steps?|working|calculations?|assumptions?|number as|value as)([^a-z]|$)")) return 2
        if (s ~ (TASK "(keep|count|sort|store|track|hold|merge|split|match|remove|detect|group|rank|schedule|print|show) " OBJECT)) found = 1
    }
    return found
}
# May the list or the code at line i stand under the question q? It may when the
# question points at it, when it offers choices, or when each item asks something too.
# Anything else may be the answer. "own" is the line of the question itself.
function belongs(i, q, own, j, n, asking, boxes, kin, s, sibling) {
    list_end = i; choices = 0
    if (kind[i] == "code") {
        for (; list_end < NR && kind[list_end + 1] == "code" && !(list_end > i && fence_end[list_end]); list_end++);
        choices = 1
        return q ~ /(following|below|here|(this|these) (code|function|program|query|script|snippet|log|output|loop|method|class|commands?|file|config[a-z]*|schema|trace|example|handler|version|lines?|test|error|do|print|return|give|mean|show|raise|cost)s?)([^a-z]|$)/
    }
    kin = list_kind(low[i]); sibling = (kin == list_kind(low[own])); n = asking = boxes = 0
    for (j = i; j <= NR && kind[j] !~ /^(ANSWER|FOLD|fold ends)|(later|linked) part$/ && !is_heading(low[j]); j++) {
        if (blank(low[j]) || kind[j] == "hidden") continue
        if (list_kind(low[j]) == kin) {
            n++; s = item_text(block(j)); sub(/^[^a-z0-9]*\([^)]*\)[*_]* */, "", s)
            if (s ~ /[a-z0-9]/ || foreign(s)) {
                if (s ~ /\?/ || s ~ ("^[^a-z0-9]*((then|now|first) )?(" SAY ") ")) asking++
                # In a list that began with a question, the next item may tell first.
                else if (sibling && s ~ (TASK "(" SAY "|plan|trace|design|write|list|compute|find|choose|decide|show) ")) asking++
            }
            if (low[j] ~ /^[ >\t]*[-*+] \[ \]/) boxes++
        }
        else if (blank(low[j - 1]) && low[j] !~ /^[ \t>]*(  |\t)/) break
        list_end = j
    }
    if (asking == n) return 1
    if (sibling) return 0
    choices = 1
    return is_choice(i) || (n > 1 && (boxes == n || q ~ /(^|[^a-z])((of|from|between|among) (these|the following|them)|for each|following|options?|choices?|choose|pick|select)([^a-z]|$)/))
}
# A task has no mark that ends it, so what stands below "Work out 2 + 3." may be its
# result. Does this text tell the learner to do something? "Add 2 and 3" counts too:
# a word that opens a sentence before "the", "a" or a number. "Answer each part" and
# "Run your own timer" only say how to work.
function is_task(t, s) {
    t = item_text(t); sub(/^[^a-z0-9]*\([^)]*\)[*_]* */, "", t)
    if (asks(t)) return 1
    s = plain_title(t); if (s !~ /[a-z]/ && foreign(s)) return 1
    if (t ~ ("(must|should|need to|have to|(task|job|goal|aim) is to|try to) (" SAY "|find|compute|work out|write|choose|decide|show|compare|design|add|count|solve) ")) return 1
    if (t ~ (TASK "(add|subtract|multiply|divide|fix|convert|simplify|translate|review|complete|identify|evaluate|solve) ")) return 1
    while (match(t, TASK "[a-z]+ (" OBJECT "|[0-9.]+[^ ]* )")) {
        # words() uses match() too. The "0" stops the rest from looking like a new sentence.
        s = substr(t, RSTART, RLENGTH); t = "0" substr(t, RSTART + RLENGTH - 1)
        if (words(s) !~ /(ing|[^s]s) [a-z0-9]+ $| (change|twist|update|question|part|step|stage|drill|mock|case|round|minute|day|option|page|figure|table|version|type|class) [0-9a-z]+ $/ && words(s) !~ /^ ((then|now|first|please) )?(the|an?|all|each|every|both|its|their|this|these|those|that|it|they|we|you|he|she|i|is|are|was|were|has|have|had|in|on|at|of|to|by|for|from|with|within|without|after|before|during|over|under|about|only|and|or|but|so|if|when|while|once|since|because|until|as|than|like|there|here|not|no|yes|just|even|sometimes|exactly|nearly|almost|up|one|two|three|four|five|ten|then|now|first|suppose|assume|given|imagine|remember|note|answer|run|open|read|take|spend|keep|start|stop|cover|close|wait|turn|return|skip|leave|do|use|set|check) /) return 1
    }
    return 0
}
# The words that ask a learner for something, as the next step of a task does.
function asks(t) {
    gsub(/say (done|so|stop|ready)/, "", t)
    return t ~ /\?/ || t ~ /^[^a-z0-9]*((the|your) )?task[*_]*:/ || t ~ ("(,|[.!:;][*_)]+) +((and|then) )?(" SAY "|choose|write) ") || t ~ (TASK "(" SAY "|plan|trace|design|write|list|compute|work out|find|choose|decide|show|compare|implement) ")
}
# One to three words, a number or a symbol: a result looks like this, and so does no
# full step of a task.
function is_short(t, w) { return split(words(item_text(t)), w, " ") <= 3 }
# "5", "= 5" and "5 servers" are values. So is a mark with no letters.
function is_value(t) { t = item_text(t); return t !~ /\?/ && (t !~ /[a-z]/ || t ~ /^[^a-z0-9]*[0-9][0-9.,]*[^a-z0-9]*( [a-z\/]+)?[^a-z0-9]*$/) }
# "Constraints: ...", "Assume that ..." and "You have 20 minutes" set a task up.
function is_setup(t) {
    t = item_text(t)
    return t ~ /^[^a-z0-9]*(setup|situation|context|constraints?|requirements?|assumptions?|facts?|limits?|inputs?|examples?|rules?|scope|time|time limit)[*_]*[:.]/ ||
        t ~ /^[^a-z0-9]*(assume|suppose|given|imagine|allow|spend|do not|don.t|you have|you do not) / || t ~ /^[^a-z0-9]*(check|compare)[*_:]* (with )?(the )?answer key/
}
# Does this drill mark its answer further down? Then plain text above that is setup.
function marked_later(i, top) {
    for (; i <= NR && !(is_heading(low[i]) && kind[i] != "ANSWER" && level(low[i]) <= top && i > 1); i++)
        if (kind[i] == "FOLD, answer" || low[i] ~ /^[^a-z0-9]*(check|compare)[*_:]* (with )?(the )?answer key/ || (kind[i] == "link" && low[i] ~ /(compare|answer)/ && only_navigates(i)) || (kind[i] == "ANSWER" && low[i] !~ /^[^a-z]*(hint|scoring|rubric)/)) return 1
    return 0
}
# Why the block at line i may be the result of the task above it, or "". "told" says
# that a task was seen, and q is the paragraph before.
function result_risk(i, q, own, told, top, b, j, n, kin, values) {
    if (kind[i] == "code") {
        if (!told || belongs(i, q, own)) return ""
        # One short line of code is a result, also on a page that marks its answer.
        for (j = i; j <= NR && kind[j] == "code"; j++) if (low[j] ~ /[^ \t]/ && low[j] !~ /^[ >\t]*(```|~~~)/) { n++; b = low[j] }
        return (n > 1 || !is_short(b)) && marked_later(i, top) ? "" : "code under a task may be its answer"
    }
    b = block(i); kin = list_kind(low[i])
    if (asks(b)) return ""
    if (b !~ /[a-z]/ && foreign(b)) return "a text in another language may be an answer"
    n = 1; values = is_value(b)
    if (kin != "") for (j = block_end + 1; j <= NR && (blank(low[j]) || list_kind(low[j]) == kin); j++) if (!blank(low[j])) { n++; if (!is_value(block(j))) values = 0; j = block_end }
    # The next item of a list that gives tasks is no fact for the item before it.
    if (kin != "" && kin == list_kind(low[own])) { if (!is_task(q)) return ""; n = 1 }
    # A change can state a fact in two words, "Traffic doubles". Limits stand under a design.
    if (!is_setup(b) && b !~ /:[*_]*$/ && (n == 1 ? is_value(b) || (is_short(b) && (told || !stage[i])) : told && values && !is_setup(q) && q !~ (TASK "(design|build|implement|plan|sketch) "))) return "a short line under a task may be its answer"
    if (!told || is_setup(b) || marked_later(i, top)) return ""
    if (n > 1 && (is_setup(q) || q ~ /(^|[^a-z])(these|following|below|(for|in) each|each (one|of|case|number|pair|line|item|system)|choose|pick|(two|three|four|five|six|[0-9]+) (cases|situations|proposals|changes))([^a-z]|$)/)) return ""
    return "text under a task may be its answer"
}
# Does a paragraph or an item start here? "(a) to (d)" in the middle of one does not.
function starts_block(i) { return blank(low[i - 1]) || is_item(low[i]) || (is_letter_item(low[i]) && (is_letter_item(low[i - 1]) || low[i - 1] ~ /[.:?!][*_)]* *$/)) }
# "Work out 2 + 3. 5" holds its own result, and so may a last line that a wrap does
# not explain.
function ends_with_result(t) { return t ~ /[a-z0-9)][.!:][*_]* +[*_(]*[-+]?[0-9][^ ]*( [a-z]+)?[*_)]*[.!]?[*_)]* *$/ && t !~ /(minutes?|mins?|seconds?|points?|marks?|hours?)[^a-z0-9]*$/ }
# The words of a title after "Drill A:" or "Change at minute 5:".
function plain_title(t) { sub(/^#+ */, "", t); if (plain_name(t) != "" || later_label(t) || timed_label(t)) sub(/^[^:–—]*(:|–|—)/, "", t); return t }
function list_kind(t) { return is_letter_item(t) ? "letter" : is_item(t) ? shape(t) : "" }
function fresh_line(i) { return is_item(low[i]) || blank(low[i - 1]) || is_heading(low[i - 1]) }
function refuse(why) { print "UNSAFE: " why; exit 1 }

# The paragraph or item that starts at line i, as one line.
function block(i, s) {
    s = low[i]; block_end = i
    for (i++; i <= NR && !blank(low[i]) && !is_item(low[i]) && !is_heading(low[i]); i++) { s = s " " low[i]; block_end = i }
    return s
}
# Is there nothing left to do after a link? "Open [the schema](x) and write the
# rule" is a task, so its text matters. "Open [the card](x)." is only a step.
function no_task_after(rest) {
    sub(/^\]?(\([^)]*\)|\[[^]]*\])?/, "", rest)
    if (rest !~ /[a-z0-9]/) return !foreign(rest)
    if (rest ~ /^[^a-z0-9.]*(and|then|to) /) return rest ~ /^[^a-z0-9.]*(and|then|to) (then )?(compare|check|return|go back|come back|score|mark) /
    if (rest ~ /^[*_)]*\./) return rest ~ /^[^a-z0-9]*((then|after that|afterwards|when you finish)[^a-z]*)?(compare|check|return|go back|come back|open|use|do not|leave|keep|stop)[^a-z]/
    return rest ~ /^[^a-z0-9]*(for|when|after|before|once|only|if|at|in|on) /
}
# Does this paragraph or item only send the reader to another place?
function only_navigates(i, s) {
    s = block(i)
    if (s ~ /\?/) return 0
    s = item_text(s)
    if (!match(s, /\[[^]]*/)) return s ~ /^[^a-z]*(compare|check your|back to|next|previous)([^a-z]|$)/
    return (s ~ /^[^a-z]*(compare|check your|reveal|show|back to|return|next|previous|answers?|solutions?|scoring|sources?|related|further reading)([^a-z]|$)/ ||
        s ~ /(^|, |and |then )[^a-z]*(open|compare|check|go to|turn to|continue with)[^.?!]*\[/) &&
        no_task_after(substr(s, RSTART + RLENGTH))
}
# "After answering 1 and 2, open the [update](x.md)." starts the next stage.
function linked_step(i, s, name, before_link) {
    s = item_text(block(i))
    if (s ~ /\?/ || !match(s, /\[[^]]*/)) return 0
    name = substr(s, RSTART + 1, RLENGTH - 1); before_link = words(substr(s, 1, RSTART - 1))
    if (words(name) ~ / (answers?|solutions?|scoring|rubric|review|debrief|notes?|key|back|clock|index|map|list|drill|mock|part 1) /) return 0
    if (before_link ~ / before you / || words(s) ~ / first $/) return 0
    if (before_link !~ / (open|go to|turn to|continue with|read|reveal|take) ((the|this|your|only|its) )*$/) return 0
    if (!(before_link ~ /^ (after|when|once|at|then|now|from) / || words(name) ~ ("^ (" STAGE ")$") || words(name) ~ / (changes?|updates?|twist|follow ups?|cards?|next part|second part) /)) return 0
    return no_task_after(substr(s, RSTART + RLENGTH))
}
# Does more of this part come after line i, apart from links to other places?
function more_after(i, own) {
    for (i++; i <= NR; i++) {
        if (kind[i] == "hidden" || (blank(low[i]) && kind[i] == "")) continue
        if (stage[i] != own || guard[i] == "answer" || is_heading(low[i]) || kind[i] ~ /^(ANSWER|FOLD|fold ends)|(later|linked) part$/) return 0
        if (block_has_link(i) && only_navigates(i)) { block(i); i = block_end; continue }
        return i
    }
    return 0
}
function block_has_link(i) {
    for (; i <= NR && !blank(low[i]); i++) {
        if (kind[i] == "link") return 1
        if (i < NR && (is_item(low[i + 1]) || kind[i + 1] ~ /^(FOLD|fold ends|ANSWER|code|later part)/)) return 0
    }
    return 0
}

# Print one part from line i on, or refuse. "top" is the level of its heading,
# and "own" is the stage it belongs to: 0 for an opening.
function part(i, title, top, own, first, t, k, out, body, fresh, asked_before, why, last, title_seen, q, own_line, until, picked, told, titled, all, start, w) {
    told = titled = 0; all = ""; start = i
    q = ""; own_line = until = picked = 0; title_seen = (i > 1); fresh = 1; out = title; why = ""; body = 0; asked_before = 0; last = ""; first = i
    for (; i <= NR; i++) {
        t = low[i]; k = kind[i]
        if (k == "hidden") { fresh = 1; continue }
        # A rule is decoration, and "***" could be an answer, so it is left out.
        if (blank(t) && k == "") { out = out (line[i] ~ /^[ >\t]*$/ ? line[i] : "") "\n"; fresh = 1; continue }
        if (guard[i] == "answer" || stage[i] != own) break
        if (k ~ /^(FOLD|fold ends)/) break
        if (k == "later part" && i > first) break
        if (is_heading(t) && k != "code") {
            # Titles can give the change away, so they are never printed.
            if (k ~ /text after/ || k == "UNSAFE") refuse("the text under the heading at line " i " may be its answer")
            if (body && !opening_heading(t)) {
                if (level(t) > top) refuse("another section of this part starts at line " i)
                break
            }
            # A part that is due shows its titles, because they can hold the change.
            if (own) out = out line[i] "\n"
            else if (!opening_heading(t) && title_seen++) out = out "[a title at line " i " is not shown]\n"
            if (own ? asks(plain_title(t)) : is_task(plain_title(t))) titled = 1
            fresh = 1; continue
        }
        if (is_item(t) || is_letter_item(t)) fresh = 1
        if (fresh && block_has_link(i)) {
            if (only_navigates(i)) {
                block(i)
                if (more_after(block_end, own)) refuse("the part is not complete at line " i ": it needs a link")
                kind[i] = "a link to another place"; break
            }
            refuse("the part is not complete at line " i ": it needs a link")
        }
        if (k == "link") why = "it needs a link"
        else if (k == "UNSAFE") why = "it may show an answer"
        else if (setup_kind(k) && k != "code") why = "it needs a " tolower(k)
        else if (k == "code" && (answer_starts(t) || answer_inside(t))) why = "its code may show an answer"
        else if (picked && i > until && !(k == "" && t ~ (TASK "(explain|say|give|justify|choose|describe) "))) why = "text follows the choices or the code of a question"
        else if (asked_before && i > until && (k == "code" || list_kind(t) != "")) {
            if (!belongs(i, q, own_line)) why = "what follows a question may be its answer"
            until = list_end; picked = choices
        }
        else if (asked_before && i <= until && k != "code" && list_kind(t) != "" && list_kind(t) != list_kind(low[own_line]) && list_kind(low[own_line]) != "") {
            if (!belongs(i, q, own_line)) why = "what follows a question may be its answer"
        }
        else if (k == "code") { if (body && kind[i - 1] != "code") why = result_risk(i, q, own_line, told, top) }
        else if (body && t !~ /[a-z0-9]/ && !foreign(t)) why = "a line of symbols may be an answer"
        else if (t ~ /\?[^a-z0-9]*[a-z0-9]/) why = "text follows a question"
        else if (fresh && maybe_later(t) && i > first) why = "it may hold a later stage"
        else if (asked_before && list_kind(t) == "") why = "text follows a question"
        if (why == "" && k != "code" && body && !asked_before && !picked && !(until && i <= until)) {
            if (starts_block(i)) why = result_risk(i, q, own_line, told, top)
            else if (is_short(t) && !asks(t) && t !~ /:[*_]*$/ && (blank(low[i + 1]) || i == NR) && (last ~ /[.!][^a-z0-9]*$/ || (told && length(last) < 40 && last ~ /[a-z0-9]$/))) why = "a short last line may be an answer"
        }
        if (why == "" && k != "code" && !is_setup(t) && ends_with_result(t) && is_task(t)) why = "it may hold its own result"
        if (why != "") refuse("the part is not complete at line " i ": " why)
        out = out line[i] "\n"; fresh = 0; last = t
        if (k != "code") {
            body = 1; asked_before = (t ~ /\?[^a-z0-9]*$/)
            if (starts_block(i)) { q = ""; own_line = i }
            q = q " " t; all = all " " t
            if (is_task(q)) told = 1
        }
    }
    if (!body) refuse("no text to show")
    # Under "Work out 2 + 3" as a title, a body that asks for nothing may be the result.
    # A change under a title such as "Change 1" may be two words: "Traffic doubles".
    if ((title == "" || own) && !told && !asks(all)) {
        t = low[start - 1]; if (start < 2 || !is_heading(t)) t = is_heading(low[1]) ? low[1] : ""
        t = plain_title(t)
        if (titled || (own ? asks(t) && t !~ /\?/ : is_task(t)) || is_value(all) || (own && t ~ /\?/ && (!marked_later(start, top) || split(words(all), w, " ") < 2 || (is_short(all) && all !~ /[.!][^a-z0-9]*$/))) || (!own && is_short(all) && words(t) !~ /^ ((drills?|practice|exercises?|mock|page|questions?|quiz)( [0-9a-z])? )?$/)) refuse("the text under this title asks for nothing, and may be an answer")
    }
    # "in three situations:" announces something that is not here.
    if (last ~ /[:,][^a-z0-9?]*$/) refuse("the part ends before what it announces, at line " i)
    if (kind[i] ~ /^FOLD(, question)?$/) refuse("an unlabelled fold at line " i " may belong to it")
    # Under a heading that asks a question, plain text may be the answer. It is
    # setup only when an answer fold or an answer label comes after it.
    if (title != "" && !own && kind[i] !~ /^(ANSWER|FOLD, answer)$/) refuse("the text under this heading may be its answer")
    printf "%s", out
    print "[stopped before line " i (i <= NR ? ": " kind[i] (kind[i] ~ /(later|linked) part$/ ? due_text(timer[i]) : "") (follows[i] ? ". More of it starts at line " follows[i] : "") : ", the end") "]"
}

# Remove comments from a line, and remember a comment that stays open.
function visible(t, out, p) {
    out = ""
    while (1) {
        if (comment) {
            p = index(t, "-->")
            if (!p) return out
            t = substr(t, p + 3); comment = 0
        }
        p = index(t, "<!--")
        if (!p) return out t
        out = out substr(t, 1, p - 1); t = substr(t, p + 4); comment = 1
    }
}
# "<strong>Answer</strong> 5" is the same label as "**Answer** 5".
function plain_marks(t) {
    gsub(/<\/?(strong|b)( +(class|style|id)="[^"]*")* *>/, "**", t)
    gsub(/<\/?(em|i|u|s|mark|span|p|div|code|kbd|samp|small|center|font)( +(class|style|id|align|color)="[^"]*")* *>/, "", t)
    return t
}
# Give quoted, HTML and underlined headings the form "## text".
function plain_heading(t, n) {
    if (t ~ /^[ >\t]*#+[ \t]/) { sub(/^[ >\t]+/, "", t); sub(/\t/, " ", t); return t }
    if (match(t, /<h[1-6][ >]/)) {
        n = substr(t, RSTART + 2, 1); gsub(/<[^>]*>/, "", t); sub(/^[ >\t]+/, "", t)
        return substr("######", 1, n) " " t
    }
    return t
}

{ sub(/\r$/, ""); line[NR] = $0 }

END {
    # Give every element a value first. Some versions of gawk 5.2 crash when an
    # element that was never set is passed to a function.
    line[0] = line[NR + 1] = ""
    for (i = 0; i <= NR + 1; i++) { low[i] = kind[i] = guard[i] = ""; end[i] = before[i] = stage[i] = timer[i] = follows[i] = rest_of[i] = 0 }

    SAY = "explain|describe|name|state|say|estimate|predict|justify|calculate|give|draw|sketch"
    TASK = "(^|[.!:;][*_)]* +)[^a-z0-9]*((then|now|first|please) )?"
    OBJECT = "(an?|the|all|each|every|both|its|their|this|these|how|what|which|why|when|whether|where|one|two|three|four|five|ten|[0-9]+) "
    n = split("( ) [ ] “ ” ‘ ’ « » 「 」 『 』 （ ）", names, " ")
    for (i = 1; i <= n / 2; i++) { open_mark[i] = names[2 * i - 1]; close_mark[i] = names[2 * i] }
    LEAD = "^ ((@|please|now|then|first|but|also|and) )*"
    NUMBER = "[0-9]+|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|thirty"
    UNIT = "s|secs?|seconds?|m|mins?|minutes?|h|hrs?|hours?"
    STAGE = "((the|a|first|second|third|next|new|final|last|later|injected) )*(changes?|update|twist|curveball|complication|escalation|requirement|interruption|follow ?ups?|question|q|part|stage|prompt)( card| question| requirement)?( [0-9]+| [a-h])? "
    n = split("one two three four five six seven eight nine ten", names, " ")
    for (i = 1; i <= n; i++) number[names[i]] = i
    number["fifteen"] = 15; number["twenty"] = 20; number["thirty"] = 30

    # Comments, front matter and code first. Their text is never a question.
    if (line[1] ~ /^---+ *$/) {
        for (i = 2; i <= NR && line[i] !~ /^(---+|\.\.\.) *$/; i++);
        if (i <= NR) for (; i > 0; i--) kind[i] = "hidden"
    }
    fence = ""; comment = 0; html = 0; para = ""
    for (i = 1; i <= NR; i++) {
        if (kind[i] != "") continue
        if (fence != "") {
            kind[i] = "code"; low[i] = tolower(line[i])
            s = line[i]; gsub(/[ >\t]/, "", s)
            if (index(s, fence) == 1 && s ~ /^(`+|~+)$/) { fence = ""; fence_end[i] = 1 }
            continue
        }
        s = line[i]; line[i] = visible(s)
        if (line[i] != s) { sub(/^ +/, "", line[i]); if (line[i] !~ /[^ \t]/) { kind[i] = "hidden"; line[i] = ""; continue } }
        t = plain_marks(plain_heading(tolower(line[i])))
        # Other scripts have their own question mark.
        gsub(/？|؟/, "?", t)
        if (blank(t) || is_item(t) || is_heading(t)) para = ""
        s = para; para = para " " t
        t = mark_tails(t, s)
        # An empty quote line belongs to the quote around it. Alone, ">" is a text.
        if (t ~ /^[ >\t]*>[ \t]*$/ && quoted(t) > quoted(line[i - 1]) && quoted(t) > quoted(line[i + 1])) t = t " x "
        low[i] = t
        # A bare anchor is only a link target. It holds no text.
        if (t ~ /^ *<a (id|name)="[^"]*" *\/?>(<\/a>)? *$/) { kind[i] = "hidden"; continue }
        if (t ~ /^[ >\t]*([-*+] +|[0-9]+[.)] +)?(```|~~~)/) {
            kind[i] = "code"
            match(t, /```+|~~~+/); fence = substr(t, RSTART, RLENGTH)
        } else if (t ~ /^(    |\t)/ && !blank(t) && !is_item(t) && tolower(line[i]) !~ /<\/?[a-z]/ && (kind[i - 1] == "code" || blank(low[i - 1]))) kind[i] = "code"
        # Text can sit on its own line between the tags of an HTML table.
        else if (html || t ~ /<table/) { kind[i] = "TABLE"; html = (t !~ /<\/table/) }
        # A line under one line of text makes that text a heading.
        else if (t ~ /^(==+|--+) *$/ && kind[i - 1] == "" && !blank(low[i - 1]) && blank(low[i - 2 < 0 ? 0 : i - 2]) &&
                 low[i - 1] !~ /\|/ && !is_heading(low[i - 1]) && !is_item(low[i - 1])) {
            low[i - 1] = (t ~ /^=/ ? "# " : "## ") low[i - 1]; kind[i] = "hidden"
        }
    }

    for (i = 1; i <= NR; i++) {
        t = low[i]
        if (kind[i] != "") { rows = 0; continue }
        if (blank(t) && t !~ /\|/) { rows = 0; continue }
        if (t ~ /<details/) {
            s = fold_label(i)
            kind[i] = "FOLD" (mixed_fold(s) ? ", question" : answer_word(s) ? ", answer" : later_fold(s) ? ", later part" : "")
        }
        else if (t ~ /<\/details/) kind[i] = "fold ends"
        else if (is_table(t)) kind[i] = "TABLE"
        else if (is_choice(i)) kind[i] = (t ~ /\?[^a-z0-9]*[a-z0-9]/ || answer_inside(t)) ? "UNSAFE" : has_link(t) ? "link" : ""
        else if (is_heading(t) && (answer_starts(t) || answer_heading(t))) kind[i] = "ANSWER"
        else if (answer_starts(t)) {
            # A wrapped line of an instruction can begin with "answers/ closed".
            wrapped = !blank(low[i - 1]) && kind[i - 1] !~ /^(ANSWER|FOLD|fold ends|heading)/ && low[i - 1] !~ /\?/ && !is_item(t)
            kind[i] = (wrapped && (!answer_label(t) || (line[i] ~ /^[ >\t]*[*_`]*(answers?|solutions?|hints?|scoring|rubric)[*_`]*([?.,;!)]|[ \t]*$)/ && low[i - 1] ~ /[a-z,][*_]* *$/))) ? "UNSAFE" : "ANSWER"
        }
        else if (answer_inside(t)) kind[i] = "UNSAFE"
        else if (is_image(t)) kind[i] = "image"
        else if (is_heading(t) ? (later_heading(t) || told_to_wait(i)) : (later_label(t) || ((fresh_line(i) || bold_start(t) != "") && timed_label(t)))) kind[i] = "later part"
        else if (has_link(t)) kind[i] = "link"
        else if (t ~ /\?[^a-z0-9]*[a-z0-9]/) kind[i] = "UNSAFE"
        else if (is_heading(t)) kind[i] = "heading"

        # A table is usable only when its first column is labelled as questions.
        if (kind[i] == "TABLE") {
            if (t ~ /^ *\|[ :|-]+$/ && low[i - 1] ~ /^ *\|/)
                rows = (first_cell(low[i - 1]) ~ /^[^a-z0-9]*([a-z]+ )?(questions?|prompts?)[^a-z0-9]*$/)
            else if (rows && t ~ /^ *\|/) {
                c = first_cell(t)
                if (!blank(c) && c !~ /[\\`]/ && !answer_starts(c) &&
                    !answer_inside(c) && !has_link(c) && !is_asked_with_answer(c) && !ends_with_result(c)) {
                    kind[i] = "question in table"; end[i] = i
                }
            }
        } else rows = 0
    }

    # Give every line its guard. A label without a heading covers the rest of its
    # section, so a smaller heading below it does not end it.
    zone = 0; later = 0; depth = 0; part_no = 0; cur = 6
    waiting = -1; waiting_vague = waiting_work = work[0] = 0; waiting_level = 0; page_clock = 0; cue[0] = ""
    due[0] = -1; vague[0] = from_label[0] = 0
    for (i = 1; i <= NR; i++) {
        t = low[i]; k = kind[i]
        if (k ~ /^FOLD/) {
            n = t; n = gsub(/<details/, "", n)
            for (; n > 0; n--) {
                fold[++depth] = k; fold_no[depth] = ++part_no
                if (k == "FOLD, later part") set_due(part_no, i, fold_label(i), 1)
            }
        }
        if (is_heading(t) && k != "code") {
            if (zone && level(t) <= zone) zone = 0
            if (later && level(t) <= later) later = 0
            # A label under the page title does not reach into the next drill.
            if (new_drill(i)) { if (later && !later_heads) later = 0; waiting_level = level(t) }
            cur = level(t)
            # Another drill starts, so its stages have their own clock.
            if (cur < waiting_level || (cur == waiting_level && k !~ /^(later part|ANSWER)/)) { waiting = -1; waiting_vague = waiting_work = 0; waiting_level = 0 }
        }
        else if (zone && label_zone && is_asked(t) && k != "ANSWER") zone = 0
        if (k == "ANSWER" && !zone) { zone = (is_heading(t) || answer_label(t)) ? cur : 6; label_zone = !is_heading(t) }
        # "Open each change at its minute: 10, then 20" outside the stages sets the
        # clock for all of them.
        if (!zone && !later && !depth && k ~ /^(link|UNSAFE)?$/ && !blank(t) && !is_heading(t) && fresh_line(i) && page_rule(words(block(i)))) page_clock = 1
        if ((k == "link" || k == "") && !zone && !depth && !blank(t) && fresh_line(i) && block_has_link(i) && linked_step(i)) {
            kind[i] = k = "linked part"; later = cur; later_heads = 1; later_no = ++part_no
            due[part_no] = waiting; vague[part_no] = 1; from_label[part_no] = 0; cue[part_no] = "after the answers above"
            waiting_vague = 1; waiting_level = cur
            block(i)
            for (n = block_end + 1; n <= NR && (kind[n] == "hidden" || (blank(low[n]) && kind[n] == "")); n++);
            if (n <= NR && !is_heading(low[n]) && kind[n] !~ /^(ANSWER|FOLD|fold ends|later part)/ && !(block_has_link(n) && only_navigates(n))) follows[i] = n
        }
        if (k == "later part") { later_heads = is_heading(t); later = cur; later_no = ++part_no; set_due(later_no, i, t, is_heading(t)) }
        g = zone ? "answer" : later ? "later" : ""
        stage[i] = later ? later_no : 0
        # The newest open stage sets the time, because times never go down.
        timer[i] = stage[i]
        for (n = 1; n <= depth; n++) if (fold[n] == "FOLD, later part" && fold_no[n] > timer[i]) timer[i] = fold_no[n]
        for (n = 1; n <= depth && g != "answer"; n++) {
            if (fold[n] == "FOLD, answer") g = "answer"
            else if (fold[n] == "FOLD, later part") { g = "later"; stage[i] = fold_no[n] }
            else if (fold[n] == "FOLD") g = "fold"
        }
        guard[i] = g; in_fold[i] = depth
        in_title_zone[i] = (zone == 1 && !label_zone)
        if (t ~ /<\/details/ && k != "code") {
            n = t; n = gsub(/<\/details/, "", n); depth = depth > n ? depth - n : 0
            if (zone && label_zone) zone = 0
        }
    }

    setup = 0; above = 0; label = 0
    for (i = 1; i <= NR; i++) {
        t = low[i]
        if (kind[i] == "hidden" || (blank(t) && kind[i] == "")) continue
        if (is_heading(t) && kind[i] != "code") { setup = 0; above = 0; label = 0 }
        hush = guard[i] == "answer" || guard[i] == "fold"
        depth = in_fold[i]
        when = guard[i] == "later" ? ", later part" : ""

        # Setup is what a question may need: code, a table, an image or text.
        if (setup_kind(kind[i]) && !hush && !depth) setup = i
        if (kind[i] == "question in table") {
            if (hush) { kind[i] = "TABLE"; end[i] = 0 }
            else { kind[i] = kind[i] when; before[i] = above }
            continue
        }

        if (kind[i] == "heading" && !bare_label(t)) {
            # A heading can ask the question itself, when no text follows it.
            if (!(t ~ /\?/ || is_asked(t))) continue
            for (j = i + 1; j <= NR && blank(low[j]) && kind[j] == ""; j++);
            # On a page titled "First answers", an answer fold under the heading
            # shows where the answer is. Any other answer section stays closed.
            if (hush && !(guard[i] == "answer" && in_title_zone[i] && !depth && kind[j] == "FOLD, answer")) continue
            if (clean(t) && (j > NR || kind[j] ~ /^(FOLD, |ANSWER)/ || (is_heading(low[j]) && level(low[j]) <= level(t)))) {
                if (hush) guard[i] = ""
                kind[i] = "question" when; end[i] = i
            } else kind[i] = "heading, question with text after it"
            continue
        }
        asked = is_asked(t) || label
        if (bare_label(t) && !hush && (kind[i] == "" || kind[i] == "heading") && (is_heading(t) || blank(low[i + 1]))) { label = i; continue }
        label = 0
        if (hush || (!asked && (depth || !is_item(t)))) {
            if (kind[i] == "" && !hush && !depth) above = i
            continue
        }
        if (kind[i] != "") continue
        # Join the paragraph. Stop at a blank line, a label or the next item.
        text = t
        for (j = i + 1; j <= NR; j++) {
            if (blank(low[j]) || kind[j] != "" || is_asked(low[j]) || is_item(low[j])) break
            # Text after a line that already ended the question may answer it.
            text = text " " low[j]
        }
        if (clean(text) && ends_well(i, j)) {
            end[i] = j - 1
            if (setup || (above && !asked)) kind[i] = "question needs setup" when
            else kind[i] = "question" when
            before[i] = above
        } else if (asked || marks(text)) kind[i] = "UNSAFE"
        else above = i
        i = j - 1
    }

    # What follows a linked part belongs to it, so it can be asked for by line.
    for (i = 1; i <= NR; i++) if (follows[i]) { rest_of[follows[i]] = 1; if (kind[follows[i]] == "") kind[follows[i]] = "later part" }

    if (show == "") {
        for (i = 1; i <= NR; i++) {
            k = kind[i]
            if (k == "" || k == "hidden" || (k == "code" && kind[i - 1] == "code")) continue
            # Inside an answer or a fold, only its edges are named.
            if (guard[i] == "answer" && k == "heading" && plain_name(line[i]) != "") { print i ": ANSWER" plain_name(line[i]); continue }
            if (k !~ /^(ANSWER|FOLD|fold ends)/ && guard[i] ~ /^(answer|fold)$/) continue
            if (k == "heading" && guard[i] == "later") k = "later part, continued"
            print i (end[i] > i ? "-" end[i] : "") ": " k (k ~ /(later|linked) part$/ ? due_text(timer[i]) : "") (guard[i] == "" && k ~ /^(heading|question|UNSAFE)/ ? (plain_name(line[i]) != "" ? plain_name(line[i]) : k == "heading" ? section_name(i) : "") : "")
        }
    } else if (show == "opening") {
        part(1, "", 1, 0)
    } else if (show ~ /^drill:[0-9]+$/) {
        n = substr(show, 7) + 0
        if (n < 1 || n > NR || !is_heading(low[n]) || guard[n] != "" || kind[n] ~ /^(code|UNSAFE)$/)
            refuse("line " n " is not the heading of an opening")
        # "Drill A: Why does a heap work?" over another task gives the method away, so
        # the title stays hidden. With no other task, the title may be the question.
        # "Question 1: ..." says that it is.
        title = clean(low[n]) ? line[n] "\n" : ""
        more = title != "" ? asks_more(n) : 0
        if (more == 2) title = "[the title at line " n " is a question too, and is not shown]\n"
        else if (title != "" && (more || (plain_name(line[n]) != "" && !is_asked(low[n])))) refuse("the title at line " n " may be the question, or may give the method away. Ask the learner to paste the task")
        part(n + 1, title, level(low[n]), 0)
    } else if (show ~ /^lesson:[0-9]+$/) {
        lesson(substr(show, 8) + 0)
    } else if (show ~ /^later:[0-9]+$/) {
        n = substr(show, 7) + 0
        if (n < 1 || n > NR || guard[n] == "answer" || (kind[n] !~ /later part$/ && !rest_of[n])) refuse("no later part starts at line " n)
        check_due(timer[n])
        if (rest_of[n] && kind[n] == "UNSAFE") refuse("line " n " may show an answer. Ask the learner to read this part out")
        if (rest_of[n]) part(n, "", 6, stage[n])
        else if (kind[n] ~ /^question/) question(n, stage[n])
        else if (kind[n] ~ /^FOLD/) {
            for (i = n; i < n + 4 && low[i] !~ /<\/summary/; i++);
            # Text on the label's own line cannot be separated from it.
            if (low[i] !~ /<\/summary> *$/) refuse("the fold at line " n " has no separate text")
            part(i + 1, fold_title(n), 0, stage[n])
        } else if (is_heading(low[n])) part(n + 1, line[n] "\n", level(low[n]), stage[n])
        else part(n, "", 6, stage[n])
    } else if (show ~ /^answer:[0-9]+$/) {
        n = substr(show, 8) + 0
        if (n < 1 || n > NR) refuse("no answer starts at line " n)
        items = 0
        for (i = 1; i <= NR; i++) if (guard[i] != "answer" && is_heading(low[i]) && kind[i] != "code" && plain_name(line[i]) != "") items++
        answer(n)
    } else if (show ~ /^[0-9]+$/ && show + 0 <= NR) question(show + 0, 0)
    else refuse("no question can be shown from line " show)
}
# A lesson that is being taught, down to its first question, and then that question.
# The text is there to be read, so its code and headings are printed. Anything that may
# hold an answer before the question makes it refuse. The part around the question,
# from "own" on, gets the stricter rules.
function lesson(n, i, b, head, first, own, named) {
    if (n < 1 || n > NR || kind[n] !~ /^question( needs setup)?$/ || !end[n] || guard[n] != "" || stage[n]) refuse("no question of a lesson starts at line " n)
    # A question in a fold: the lesson ends where that fold starts.
    for (b = n; b > 1 && in_fold[b] && !(kind[b] ~ /^FOLD/ && in_fold[b] == 1); b--);
    head = first = named = 0
    for (i = 1; i <= NR; i++) {
        if (!is_heading(low[i]) || kind[i] == "code") continue
        if (new_drill(i)) refuse("this page holds a drill, not only a lesson")
        if (i >= b) continue
        if (!first) first = i
        if (!named && i > first && (plain_name(line[i]) != "" || section_name(i) != "")) named = i
        head = i
    }
    # "Question 1" over the question is its name. Any earlier one starts another task.
    for (i = first; i && i < b; i++) if (is_heading(low[i]) && kind[i] != "code" && plain_name(line[i]) != "" && (i < head || i == first)) refuse("a task of its own starts at line " i)
    # A smaller heading over the question does not end the section around it.
    own = head
    for (i = head - 1; i > first; i--) if (is_heading(low[i]) && kind[i] != "code" && level(low[i]) < level(low[own])) own = i
    if (named && named < own) own = named
    for (i = 1; i < b; i++) {
        if (guard[i] != "" || stage[i] || kind[i] ~ /^(ANSWER|FOLD|fold ends)|(later|linked) part/) refuse("a closed part starts before the question, at line " i)
        if (kind[i] ~ /^question/) refuse("an earlier question starts at line " i)
        if (kind[i] != "hidden" && names_answer(low[i], i > own)) refuse("line " i " may show an answer")
        if (kind[i] == "code" && (answer_starts(low[i]) || answer_inside(low[i]))) refuse("the code at line " i " may show an answer")
        if (kind[i] != "code" && low[i] ~ /\]\([^)]*$/) refuse("a link at line " i " does not end there")
        # "Why? Because ..." is normal in a lesson. Beside the question it may be the answer.
        if (i > own && (kind[i] ~ /^(UNSAFE|TABLE|image|link)$/ || (kind[i] != "code" && has_link(low[i])))) refuse("line " i " beside the question may show its answer")
    }
    # Between the label of the fold and the question there may be only the label.
    if (b < n) {
        for (i = b; i < n && low[i] !~ /<\/summary>/; i++);
        if (low[i] !~ /<\/summary> *$/) refuse("the fold at line " b " has no separate text")
        for (i++; i < n; i++) if (kind[i] != "hidden" && !blank(low[i])) refuse("more text stands before the question, at line " i)
    }
    for (i = 1; i < b; i++) {
        if (kind[i] == "hidden") continue
        if (kind[i] == "code") print line[i]
        # A title near the question can give it away. The other titles belong to the lesson.
        else if (is_heading(low[i]) && i >= own && i > first && section_name(i) == "")
            print (plain_name(line[i]) != "" ? substr("######", 1, level(low[i])) plain_name(line[i]) " " : "") "[the title at line " i " is not shown]"
        else print without_targets(line[i])
    }
    print "[the question, line " n "]"
    for (i = n; i <= end[n]; i++) print line[i]
    print "[stopped after line " end[n] "]"
}
# A line that only names an answer or a solution may go on to give it. "Key:" and
# "Result:" are normal in a lesson, so they count only near the question.
function names_answer(t, near) {
    if (t ~ /(^|[^a-z])(answers?|ans|solutions?|hints?|spoilers?|expected[ _-](outputs?|results?|values?))([^a-z]|$)/) return 1
    t = item_text(t)
    return t ~ /^[^a-z0-9]*(the )?explanations?( (of|for|to) [^:]*)?[*_]*:/ ||
        (near && t ~ /^[^a-z0-9]*(the )?(key|results?|outputs?|outcome|verdict|conclusion|because|reason|why)[*_]*:/)
}
# The name of a linked file can give the answer away, and the lesson does not need it.
function without_targets(s) {
    if (s ~ /^ *\[[^]]*\]:/) return "[a link target is not shown]"
    gsub(/\]\([^)]*\)/, "]", s)
    # In "`rows[0][1]`" the second pair is code, not the name of a link.
    if (s !~ /`/) gsub(/\]\[[^]]*\]/, "]", s)
    gsub(/ (href|src|title|alt)=("[^"]*"|'[^']*'|[^ >]*)/, "", s)
    gsub(/https?:[^ >)]*/, "[link]", s)
    return s
}
# The words on a fold's label, without tags, as the page writes them.
function fold_title(n, s) {
    s = ""
    for (; n <= NR; n++) { s = s " " line[n]; if (low[n] ~ /<\/summary/) break }
    gsub(/<[^>]*>/, "", s); gsub(/^ +| +$/, "", s)
    return s "\n"
}
# Is line n inside one named drill? Then its answers belong to that drill alone.
function in_one_drill(n, i, top) {
    top = 7
    for (i = n - 1; i > 0; i--) if (is_heading(low[i]) && kind[i] != "code" && level(low[i]) < top) {
        top = level(low[i])
        if (is_heading(low[n]) && top >= level(low[n])) continue
        if (new_drill(i)) return 1
    }
    return 0
}
# Count the items that an answer at line n may belong to. The parts of one named
# drill are one item. asked: all before line n. since: those directly before it, with
# no answer, other text or new section between them.
# With nothing before it, count what follows.
function count_items(n, i, t, item, top, one, seen_all, seen_since, first, last, bare) {
    asked = since = 0; first = 1; last = n - 1
    for (;;) {
        item = top = bare = 0
        for (i = first; i <= last; i++) {
            t = low[i]
            if (kind[i] == "code" || kind[i] == "hidden") continue
            if (guard[i] == "answer") {
                if (kind[i] ~ /^(ANSWER|FOLD, answer)$/ && last < n && words(kind[i] == "ANSWER" ? t : fold_label(i)) ~ / (answers?|ans|solutions?) |^ a[0-9]* $/) { since = 0; split("", seen_since) }
                continue
            }
            if (is_heading(t)) {
                if (item && level(t) <= top && !opening_heading(t) && !later_heading(t)) item = 0
                if (!item && plain_name(line[i]) != "") { item = i; top = level(t) }
            }
            if (!(kind[i] ~ /question/ && kind[i] !~ /^FOLD/) && !is_asked(t) && !(is_item(t) && block(i) ~ /\?/)) {
                if (!blank(t) && !item && last < n) { since = 0; split("", seen_since) }
                continue
            }
            # "### Question 1" and the question below it are one.
            if (bare && !is_asked(t)) { bare = 0; continue }
            bare = bare_label(t); one = item ? item : i
            if (!(one in seen_all)) { seen_all[one] = 1; asked++ }
            if (last < n && !(one in seen_since)) { seen_since[one] = 1; since++ }
            # "Q: How many? 36" already holds its own answer.
            if (kind[i] == "UNSAFE" && (answer_inside(t) || marks(block(i)) == 1 && !clean(block(i)))) { since = 0; split("", seen_since) }
            if (!is_heading(t)) { block(i); i = block_end }
        }
        if (asked || first > n) return
        first = n + 1; last = NR
    }
}
# "Answer 2", "Answer to question 2" and "2. A late reply" name one item. "Answers
# 1-3" does not.
function names_one(t, s) {
    t = words(t); s = t
    if (gsub(/[0-9]+/, "", s) != 1) return 0
    return t ~ / (q|question|part|item) ?[0-9]+ / || t ~ / (a|answer|ans|solution|hint) ?[0-9]+ / || t ~ /^ [0-9]+ [b-z]/
}
# Print one answer and nothing that belongs to another item, or refuse.
function answer(n, i, t, k, out, own, fold_here, numbered, why, label, many, bullets, labelled, whole) {
    whole = (tolower(release) == "all")
    if (tolower(release) != "yes" && !whole) refuse("an answer opens only with release=yes, after the learner asks for it or for the review")
    own = is_heading(low[n]) ? level(low[n]) : 0; fold_here = (kind[n] ~ /^FOLD/)
    if (kind[n] !~ /^(ANSWER|FOLD, answer)$/ && !(guard[n] == "answer" && ((own && plain_name(line[n]) != "") || kind[n] == "later part"))) refuse("no answer starts at line " n)
    label = fold_here ? fold_label(n) : own ? low[n] : label_head(item_text(low[n]))
    many = (words(label) ~ / (answers|solutions|answer key) /)
    count_items(n)
    if (!whole && !in_one_drill(n) && !names_one(label) && ((many && asked > 1) || (words(label) ~ / (answer|ans|solution|key) |^ a $/ && since > 1)))
        refuse("this answer follows several questions. Ask the learner to read out only theirs")
    out = ""; numbered = bullets = labelled = 0; why = ""
    for (i = n; i <= NR; i++) {
        t = low[i]; k = kind[i]
        if (i > n && k != "code") {
            if (is_heading(t) && !fold_here) {
                if (!own || level(t) <= own) break
                if (!whole && plain_name(line[i]) != "") refuse("this section answers several items. Use the line of one of them")
            }
            if (k == "later part") { why = "what follows is for a later part"; break }
            if (fold_here && in_fold[i] < in_fold[n]) break
            if (!own && !fold_here) {
                if (k == "TABLE") { why = "a table that may belong to it"; break }
                if (k ~ /^(FOLD|fold ends|ANSWER|question)/ || guard[i] != "answer" || is_asked(t)) break
                if ((is_item(t) || (blank(low[i - 1]) && !blank(t))) && block(i) ~ /\?/) break
                if (is_item(t) && is_item(low[n]) && shape(t) == shape(low[n])) break
            }
            if ((is_item(t) && shape(t) == "0n") || t ~ /^[ >\t]*([-*+] +)?[*_]+[0-9]+[*_]*[.):]/) numbered++
            else if (is_item(t) && shape(t) == "0b") bullets++
            if (item_text(t) ~ /^[^a-z0-9]*(q|question|a|ans|answer) ?[0-9]+[^a-z0-9]/) labelled++
        }
        out = out line[i] "\n"
        if (fold_here && k == "fold ends" && in_fold[i] == in_fold[n]) { i++; break }
    }
    if (!whole && !in_one_drill(n) && ((many && plain_name(line[n]) == "" && (items > 1 || numbered > 1 || (bullets > 1 && !asked))) ||
        (labelled > 1 && !(items == 1 && asked == 1)))) refuse("this section may answer several items. Ask the learner to read out only theirs")
    printf "%s", out
    print "[stopped before line " i (i <= NR ? "" : ", the end") (why != "" ? ": " why : "") "]"
}
function question(n, own, i) {
    if (!end[n]) refuse("no question can be shown from line " n)
    for (i = n; i <= end[n]; i++) {
        if (guard[i] == "answer" || guard[i] == "fold") refuse("line " n " is closed")
        if (stage[i] != own) refuse("line " n " belongs to a later part. Use later:" n " when it is due")
    }
    if (kind[n] ~ /needs setup/) refuse("the question at line " n " needs the text, code or table above it")
    if (kind[n] ~ /in table/) print first_cell(line[n])
    else for (i = n; i <= end[n]; i++) print line[i]
    if (before[n]) print "[text above it, near line " before[n] ", is not shown]"
    for (i = end[n] + 1; i <= NR && blank(low[i]) && kind[i] == ""; i++);
    if (kind[i] == "FOLD, later part") print "[a later part follows at line " i due_text(timer[i]) "]"
}
