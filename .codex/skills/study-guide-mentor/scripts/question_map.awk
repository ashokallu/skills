# Find questions in a study page without printing their answers.
#
#   awk -f question_map.awk page.md                  labels and line numbers only
#   awk -v show=29 -f question_map.awk page.md       the question that starts at 29
#   awk -v show=opening -f question_map.awk page.md  a drill page's opening
#   awk -v show=drill:18 -f question_map.awk page.md the opening under heading 18
#   awk -v show=later:24 -f question_map.awk page.md the change at line 24, when due
#
# The map names an item only by a plain name, such as "Drill A" or "Question 2".
# First it gives every line a guard: "answer", "later", "fold" or none. Every way
# of printing then goes through the same guard. It prints a whole part or none of
# it, and exits with 1 when it refuses. It cannot recognise an answer or a new
# stage that has no label.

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
function later_heading(t) {
    if (later_label(t)) return 1
    return t !~ /\?/ && (t ~ /(^|[^a-z])(changes?|twist|curveball|follow-?ups?|escalation|complication|new requirement)([^a-z]|$)/ ||
        t ~ /(minute|after|part|stage) ([2-9]|[1-9][0-9])/)
}
# "At minute 5" may start a new stage, or belong to the problem. "Ten minutes."
# is only a length.
function maybe_later(t) {
    t = item_text(t); sub(/^[^a-z0-9]+/, "", t)
    return t ~ /^((at|after|from|by) )?minute ([0-9]|one|two|three|four|five|six|seven|eight|nine|ten)/ ||
        t ~ /^(at|after|from|by) ([0-9]+|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|thirty) min/ ||
        t ~ /^([0-9]+|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|thirty) min(ute)?s? (in|later)[^a-z]/
}
function opening_heading(t) {
    return t ~ /^#+ *[^a-z0-9]*((the|your) )?(opening|prompt|scenario|problem|setup|situation|context|task|brief|requirements|constraints|facts|rules|instructions|clock)( prompt)?[^a-z0-9]*$/
}
function marks(t) { return gsub(/\?/, "", t) }
# Exactly one question mark, with no words after it.
function clean(t) { return marks(t) == 1 && t ~ /\?[^a-z0-9]*$/ }
function blank(t) { return t !~ /[a-z0-9]/ }
function level(t) { match(t, /^#+/); return RLENGTH }
function is_heading(t) { return t ~ /^#+ / }
function is_item(t) { return t ~ /^[ >\t]*([0-9]+[.)]|[-*+]) / }
function is_asked(t) { return t ~ /^[^a-z0-9]*(q[0-9]*[:.)]|question([^a-z]|$))/ }
# "### Question 1" or "**Question.**" with nothing after the label.
function bare_label(t) { return t ~ /^[^a-z0-9]*(q|question)[^a-z0-9]*[0-9]*[^a-z0-9]*$/ }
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
function refuse(why) { print "UNSAFE: " why; exit 1 }

# Does this paragraph or item only send the reader to another place?
function only_navigates(i, s) {
    s = low[i]
    for (i++; i <= NR && !blank(low[i]) && !is_item(low[i]); i++) s = s " " low[i]
    if (s ~ /\?/) return 0
    s = item_text(s)
    return s ~ /^[^a-z]*(compare|check your|reveal|show|back to|next|previous|answers?|solutions?|scoring|sources?|related|further reading)([^a-z]|$)/ ||
        s ~ /(^|, |and |then )[^a-z]*(open|compare|check|go to|turn to|continue with)[^.?!]*\[/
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
function part(i, title, top, own, first, t, k, out, body, fresh, asked_before, why, last) {
    fresh = 1; out = title; why = ""; body = 0; asked_before = 0; last = ""; first = i
    for (; i <= NR; i++) {
        t = low[i]; k = kind[i]
        if (k == "hidden") { fresh = 1; continue }
        if (blank(t) && k == "") { out = out line[i] "\n"; fresh = 1; continue }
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
            fresh = 1; continue
        }
        if (is_item(t) || is_letter_item(t)) fresh = 1
        if (fresh && block_has_link(i)) {
            if (only_navigates(i)) { kind[i] = "a link to another place"; break }
            refuse("the part is not complete at line " i ": it needs a link")
        }
        if (k == "link") why = "it needs a link"
        else if (k == "UNSAFE") why = "it may show an answer"
        else if (setup_kind(k) && k != "code") why = "it needs a " tolower(k)
        else if (k == "code") { if (answer_starts(t) || answer_inside(t)) why = "its code may show an answer" }
        else if (t ~ /\?[^a-z0-9]*[a-z0-9]/) why = "text follows a question"
        else if (fresh && maybe_later(t) && i > first) why = "it may hold a later stage"
        else if (asked_before && !is_item(t) && !is_letter_item(t)) why = "text follows a question"
        if (why != "") refuse("the part is not complete at line " i ": " why)
        out = out line[i] "\n"; fresh = 0; last = t
        if (k != "code") { body = 1; asked_before = (t ~ /\?[^a-z0-9]*$/) }
    }
    if (!body) refuse("no text to show")
    # "in three situations:" announces something that is not here.
    if (last ~ /[:,][^a-z0-9]*$/) refuse("the part ends before what it announces, at line " i)
    if (kind[i] ~ /^FOLD(, question)?$/) refuse("an unlabelled fold at line " i " may belong to it")
    # Under a heading that asks a question, plain text may be the answer. It is
    # setup only when an answer fold or an answer label comes after it.
    if (title != "" && kind[i] !~ /^(ANSWER|FOLD, answer)$/) refuse("the text under this heading may be its answer")
    printf "%s", out
    print "[stopped before line " i (i <= NR ? ": " kind[i] : ", the end") "]"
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
    for (i = 0; i <= NR + 1; i++) { low[i] = kind[i] = guard[i] = ""; end[i] = before[i] = stage[i] = 0 }

    # Comments, front matter and code first. Their text is never a question.
    if (line[1] ~ /^---+ *$/) {
        for (i = 2; i <= NR && line[i] !~ /^(---+|\.\.\.) *$/; i++);
        if (i <= NR) for (; i > 0; i--) kind[i] = "hidden"
    }
    fence = ""; comment = 0; html = 0
    for (i = 1; i <= NR; i++) {
        if (kind[i] != "") continue
        if (fence != "") {
            kind[i] = "code"; low[i] = tolower(line[i])
            s = line[i]; gsub(/[ >\t]/, "", s)
            if (index(s, fence) == 1 && s ~ /^(`+|~+)$/) fence = ""
            continue
        }
        s = line[i]; line[i] = visible(s)
        if (line[i] != s) { sub(/^ +/, "", line[i]); if (line[i] !~ /[^ \t]/) { kind[i] = "hidden"; line[i] = ""; continue } }
        t = low[i] = plain_heading(tolower(line[i]))
        if (t ~ /^[ >\t]*([-*+] +|[0-9]+[.)] +)?(```|~~~)/) {
            kind[i] = "code"
            match(t, /```+|~~~+/); fence = substr(t, RSTART, RLENGTH)
        } else if (t ~ /^(    |\t)/ && !blank(t) && !is_item(t) && t !~ /<\/?[a-z]/ && (kind[i - 1] == "code" || blank(low[i - 1]))) kind[i] = "code"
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
            kind[i] = (wrapped && !answer_label(t)) ? "UNSAFE" : "ANSWER"
        }
        else if (answer_inside(t)) kind[i] = "UNSAFE"
        else if (is_image(t)) kind[i] = "image"
        else if (is_heading(t) ? later_heading(t) : later_label(t)) kind[i] = "later part"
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
                    !answer_inside(c) && !has_link(c) && !is_asked_with_answer(c)) {
                    kind[i] = "question in table"; end[i] = i
                }
            }
        } else rows = 0
    }

    # Give every line its guard. A label without a heading covers the rest of its
    # section, so a smaller heading below it does not end it.
    zone = 0; later = 0; depth = 0; part_no = 0; cur = 6
    for (i = 1; i <= NR; i++) {
        t = low[i]; k = kind[i]
        if (k ~ /^FOLD/) { n = t; n = gsub(/<details/, "", n); for (; n > 0; n--) fold[++depth] = k; fold_no[depth] = ++part_no }
        if (is_heading(t) && k != "code") {
            if (zone && level(t) <= zone) zone = 0
            if (later && level(t) <= later) later = 0
            cur = level(t)
        }
        else if (zone && label_zone && is_asked(t) && k != "ANSWER") zone = 0
        if (k == "ANSWER" && !zone) { zone = (is_heading(t) || answer_label(t)) ? cur : 6; label_zone = !is_heading(t) }
        if (k == "later part") { later = cur; later_no = ++part_no }
        g = zone ? "answer" : later ? "later" : ""
        stage[i] = later ? later_no : 0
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

    if (show == "") {
        for (i = 1; i <= NR; i++) {
            k = kind[i]
            if (k == "" || k == "hidden" || (k == "code" && kind[i - 1] == "code")) continue
            # Inside an answer or a fold, only its edges are named.
            if (k !~ /^(ANSWER|FOLD|fold ends)/ && guard[i] ~ /^(answer|fold)$/) continue
            if (k == "heading" && guard[i] == "later") k = "later part, continued"
            print i (end[i] > i ? "-" end[i] : "") ": " k (guard[i] == "" && k ~ /^(heading|question|UNSAFE)/ ? plain_name(line[i]) : "")
        }
    } else if (show == "opening") {
        part(1, "", 1, 0)
    } else if (show ~ /^drill:[0-9]+$/) {
        n = substr(show, 7) + 0
        if (n < 1 || n > NR || !is_heading(low[n]) || guard[n] != "" || kind[n] ~ /^(code|UNSAFE)$/)
            refuse("line " n " is not the heading of an opening")
        part(n + 1, clean(low[n]) ? line[n] "\n" : "", level(low[n]), 0)
    } else if (show ~ /^later:[0-9]+$/) {
        n = substr(show, 7) + 0
        if (n < 1 || n > NR || guard[n] == "answer" || kind[n] !~ /later part$/) refuse("no later part starts at line " n)
        if (kind[n] ~ /^question/) question(n, stage[n])
        else if (kind[n] ~ /^FOLD/) {
            for (i = n; i < n + 4 && low[i] !~ /<\/summary/; i++);
            # Text on the label's own line cannot be separated from it.
            if (low[i] !~ /<\/summary> *$/) refuse("the fold at line " n " has no separate text")
            part(i + 1, "", 0, stage[n])
        } else if (is_heading(low[n])) part(n + 1, "", level(low[n]), stage[n])
        else part(n, "", 6, stage[n])
    } else if (show ~ /^[0-9]+$/ && show + 0 <= NR) question(show + 0, 0)
    else refuse("no question can be shown from line " show)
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
    if (kind[i] == "FOLD, later part") print "[a later part follows at line " i "]"
}
