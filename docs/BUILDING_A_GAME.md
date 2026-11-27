# Building a game

Follow this whenever you are asked to build a game, or to make one good.
Do it before you write any of the game.

## Why

Left to itself, an agent asked for a game builds what it happens to think
of. It does what it is told and no more. It steers by whatever is easy to
measure, takes each next step because it is near, and loses the whole: the
parts work and the game is not one. It does not know what the best games
of a kind contain, and it does not find out. And it judges its own work
kindly.

So: find out what the game must be before building it, write that down as
lines that can be checked, have someone else score against them, and
build in steps that each end in a whole game. The design is the thing you
come back to. Without it there is nothing to drift from, so drift cannot
be seen.

## The steps

### 1. Say what is being asked

One paragraph, in the game's `DESIGN.md`: the game, who plays it, on
what, and how long one sitting is. Name the kind of game and the games
you believe are the best of that kind. Those names are a guess from
memory until the studies confirm or replace them; rewrite the paragraph
after step 2.

Choose the smallest whole game that could meet the bar: one of each thing
rather than many (one level, one enemy kind, one car), but a whole. A
whole game has a start, a middle, an end, and a reason to go again.

Where the request leaves open something that changes everything, decide,
and write the decision where the person will see it. Do not stop to ask.

### 2. Study the kind of game

You do not know what the best games of this kind contain. Do not write
the design from memory.

Split the game into areas and study each separately. Use separate agents
side by side if you can; each then knows only its area. These areas apply
to nearly every game; add the ones this kind of game has:

- what the player does from moment to moment, and how it feels in the hand
- what the player does over a sitting: goals, progress, the start and the end
- the world, and how it looks
- how it sounds
- whatever acts besides the player: opponents, characters, systems
- what the screen tells the player, and how the game answers what they do
- the first minute, and the options
- what it runs on

Ask each study for requirements, and for each: what must be true, how
someone could tell by looking, playing, listening or measuring, whether
it is essential or polish for a small slice, and the source. Ask for
several independent kinds of source: reviews, developers' own accounts,
players. Ask what reviewers criticise, not only what they praise. Ask it
to end with the few things that separate a great game of this kind from
a competent one. Tell it to say plainly where it found no evidence, and
not to fill a gap from its own assumptions.

Keep each study whole, with its sources, in `games/<name>/studies/`. Many
review sites and forums refuse to be fetched; a study says which sources
it read and which it knows only from a search summary.

### 3. Write the design

`games/<name>/DESIGN.md`. `games/racing/DESIGN.md` shows the form. It is
an example of the form only: another kind of game has other areas and
other lines.

It holds, in this order: the game and its bar; how to read a line; the
rules for the work; the words it uses (defined once); what is decided and
left out; then sections of lines; what the studies say matters most, by
line id; the sources; and a dated list of every change to it.

A line is a row of a table:

    | id | what must be true | check | by | E or p |

- **id**: a letter for the section and a number. Never reused.
- **check**: how it is told to be true. A number, not a word, wherever a
  number is possible. "Tightens the turn by 5 % within a second", not
  "responds well".
- **by**: who judges.
  - `M`, measured: a test in the repository prints the line's id and
    `pass` or `fail`. A check that is not a test has not been made.
  - `L`, looked at: a reviewer who did not build it reads pictures
    against the check. `Lv`: the same from video, for anything that
    moves.
  - `T`, taste: whether it looks good, feels good, reads well, is fun.
    The check is a question with a yes or no answer, and the reference
    games it is asked against. A panel of three fresh agents judges it
    (see "Judging taste" below).
  - `P`, the person: only what no agent here can perceive. Today that is
    whether a sound is good (no agent here can hear) and how a physical
    device feels in the hand. Each `P` line is a blind spot of the
    engine, to be closed by a tool, not a judge to lean on.
  - Strangers: people who have never seen the game, for what can only
    be asked on a first play. The person finds them; the line says how
    many and what each is asked.
  - A line may have two judges; then it has two parts and scores as the
    lower.
- **E** essential or **p** polish. The game is finished when every
  essential line passes.

What a good design has:

- A line for every area studied, and a line for the whole game, judged
  by someone who has never seen it.
- Lines for what goes wrong, not only what goes right: the player stuck,
  lost, upside down, outside the world, cheating, pausing, switching
  away.
- A line that thousands of random plays break nothing: nobody outside the
  world, stuck for good, flung away, or in a state the game cannot
  leave. Write it early. In the racing game ten thousand random drives
  found six real faults in a circuit that every designed test passed.
- Every word a check leans on is defined: who "the test player" is, what
  "the best time known" is, which pictures it is compared with.
- Where the evidence was thin, or a line comes from you and not from a
  study, the design says so.
- Numbers about difficulty and pace written before any content exists
  (how often a novice wins, how long a fight lasts) are guesses. Mark
  them so, and expect to change them once the taste panel has played.

Taste is not measured, and it is not handed to the person either. Make
look, feel, words and fun `T` lines, judged by agents against the best
games of the kind. Do not decide them by a number: a frame time or a
spectrum says nothing about whether something is good. Sound is the
exception for now: no agent here can hear, so whether a sound is good is
a `P` line, and the design says so as a gap in the engine.

The goal is a game that reaches its bar with no person's feedback. A
design that sends most of its taste to the person has not met it.

### 4. Have it reviewed by someone who did not write it

Start a fresh agent that has not seen your reasoning. Give it the design
and the game, not your opinion of either. Ask it for two things, written
to `games/<name>/SCORE.md`:

- **The game against the design.** Each line 0 (absent), 1 (there but
  below the bar) or 2 (meets the bar), with the evidence: the number it
  measured, the picture it looked at. It gives 2 only for what it ran or
  saw itself. It does not score `P` lines. If there is no game yet, every
  line is 0 and this part is short.
- **The design itself.** Where it contradicts itself; which checks
  cannot be made as written; what a top game of this kind needs that the
  design lacks.

Then revise the design and record what changed in its change list. The
first design of the racing game had twelve contradictions and a dozen
missing lines; its builder had seen none of them.

- **Cut before you add.** If the review says this is not the smallest
  whole game, make the game smaller. The number of essential lines is
  the cost of building it; tell the person that number.
- **The person's word stands.** Where a finding goes against something
  the person has said, do not follow the finding; list it for them.
- **One more look.** A second fresh agent reviews the revised design
  (the second part only). Fix what is quick, list the rest for the
  person, and go on. Two rounds, not a loop.

You never score your own work, here or later. If you cannot start another
agent, say so to the person and ask for a review. Do not do it yourself.

### 5. Plan

`games/<name>/PLAN.md`: milestones, each naming the lines it must pass.

- The plan opens with "Where it stands, and what is next": what is
  built, the score, which lines are open and why, what was changed and
  never looked at or tested, what build the page now serves, and the
  next work in order, in a page or two. There is one such head (and one
  for each track when two builders work side by side), and it is
  written over, not added to: git keeps the old ones. A track's section
  that held four builders' "where it stands" one after another was
  16,000 words, and its fifth builder held 290 thousand tokens before
  any work. The same holds for any file every builder is told to read:
  it opens with what is true now, in forty lines. Keep it true at every milestone's end. The next
  builder reads that and not the history under it: racing's third
  builder spent twenty minutes and a third of what it could hold on
  1,400 lines of score and 600 of plan before it could begin.
- Every milestone ends with a whole game that can be played from start to
  end, however plain.
- First, the shape: the whole loop from start to end in its plainest
  form.
- Then the biggest unknown, small. If you do not know whether something
  can be done to the bar (most often: whether it can be made to look
  right), prove it on one piece before building all of it that way.
- Then the rest, widest risk first.
- Where the taste panel sits: after which milestones, on which lines.
  Each `T` line is first judged at the earliest milestone where what it
  asks about exists in any form, not when it is thought ready. Whether a
  fight makes a player think can be judged in squares and plain type;
  whether a car is good to drive, on a flat plane. The panel is told what
  the line does not ask about. A fault in the design's content (too few
  kinds of enemy, a level with one idea) found in the plain game costs an
  hour; the RPG found it after three sessions of numbers.
- A short list of spot checks the person may make if they wish. Nothing
  waits on them.
- A list of ideas set aside because they serve no line.

A line that cannot be met until another milestone's lines exist goes in
that later milestone, or the plan says which part of it is done here and
which later. An options line, for example, cannot offer aids before the
aids exist. Lines split this way are named with their part ("the driving
half of T6").

How the game is built is decided here, not in the design. Two ways exist
in this repository today: the text-first engine in `crates/`
(`CLAUDE.md`, `tachyon schema`), and Bevy with Rapier as `games/racing`
uses. Say which and why. If neither fits the design's own lines (a page
that must download in five megabytes cannot be a sixty megabyte
program), say so and choose what does. The design decides, not what the
repository happens to have.

### 6. Show the person, and stop

Give the person, in one screen: the game and its bar; the decisions you
made that they may want to overrule; the score; the order of work. Then
stop. They approve the design once, before the game is built.

If the request says a reviewer may approve the design, do not stop: a
fresh agent that has read neither your reasoning nor the reviews is given
the same one screen, the design and the plan, and says approved or not
with its reasons. Not approved: revise once and ask a fresh one again.
Write its answer at the head of the plan and go on to build.

So a request to build a game gives, first, a design and no game. That is
intended; say it plainly in your report, so nobody looks for a game.

While you wait you may build the means of checking and nothing else: the
check command, the test players the design defines, the tools that take
pictures and video, the list of reference pictures, and anything else the
design's "words used" defines and a check leans on (a reference lap, a
reference time). Nothing a player would ever see.

### 7. Build, one milestone at a time

1. Work names the lines it serves. Work that serves no line is not done.
   If it should be done, add the line first, with the reason, in the
   change list.
2. For a measured line, write its test first, failing, then the work.
   Every builder so far has skipped this to get a whole loop working
   first, and each said it cost them: the RPG's first milestone found
   three faults only when its tests came, each of which a test written
   first would have caught the day the code was written.
3. Look, beside the reference, as you build. A measured line about
   something seen (a shake of 12 ticks, a puff of 4 pieces, a lamp of
   such a brightness) says that it happens, not that it reads. For
   every thing a `L`, `Lv` or `T` line asks about, put your own picture
   or strip of it beside the reference's of the same thing
   (`node tools/beside.mjs`) and look, when it is first made and again
   before any reviewer or panel. The first platformer here took its
   effects' counts from the reference's code and drew the least that
   made each count true; three judges said no to what one such picture
   would have shown its builder in a minute. This does not replace the
   critic: you see what you compare, the critic sees what you did not
   think to.
   Look at it in the game, as the game draws it, not in the tool that
   made it: a car's lamps that were lit in Blender did not show in the
   page at all, and its glass was a black panel. A helper that models
   cannot run the page, so putting each pass in the game and looking is
   a step of the builder's own, before any judge. Look at a thing that
   is about change at two values of what it changes with (a view that
   widens with speed, at 80 and at 200 km/h), and look at every view
   again after adding an effect that touches all of them.
4. At the end of a milestone a fresh reviewer scores the whole design
   again, not only the lines you touched. A milestone that lowers
   another line is not finished.
5. The taste panel judges the `T` lines the milestone touched. If the
   person plays it and says something, write it down in their own words
   as one more judge, and go on; nothing waits for them. Take from what
   they say the general principle and test it across the whole game. Do
   not fit the work to their words: an agent that steers by one
   person's reactions learns nothing it can use on the next game.
6. When the taste panel says no and its fault comes from something a
   measured line requires (a cap on how hard a fight may be, a floor on
   how often a novice wins), the lines contradict each other and the
   design is at fault, not the build. Do not tune against both: in the
   RPG two builders spent most of a milestone on that and the panel still
   said no. Change the measured line by a dated entry that quotes the
   panel, and have a fresh reviewer read the change, so that it does not
   simply lower a bar. The same holds for a change of the design's
   content (an enemy met earlier, a part moved): it is yours to make by
   such an entry and such a reading, not the person's to allow.
   Before tuning to a bar measured on a test player, work out what the
   bar leaves the best player.
   A line measured by a test player is only as true as the player. One
   that stands for the best play must be shown to be the best: on a
   sample, compare it with a stronger search, and say in the line where
   its search is cut short. In the RPG a planner cut off at 40,000 nodes
   passed two lines it should have failed; a reviewer's better search
   found the best play in 23,000. When a search does not finish, try a
   better search before a bigger budget.
   Any test player that searches needs tests of its own, and prints
   where its search was cut short beside what it found: a search that
   ran out says "no way", which reads as a fault in the game
   (`docs/PITFALLS.md`, "Test players").
7. A bar is never moved to fit what was built. It changes only by a
   dated entry in the change list with the reason. If the person accepts
   something below a bar, that is such an entry.
8. An idea that serves no line goes to the plan's set-aside list.
9. Keep `games/<name>/JOURNAL.md` as you go, a few lines at a time, not
   at the end: what took longer than it should, what you had to find
   out that the repository could have told you, what tool you wished
   for, where an instruction was wrong, and where you were tempted to
   do something that served no line. The game is built to improve the
   engine as much as for itself; the journal is how the engine learns.
10. Decide for yourself. A question you would leave for the person is a
   decision you make: write it, with its reason, in the plan. The person
   may overrule it; nothing waits for them.
11. Keep the game's `README.md` opening with a map: each folder and main
   file, what it owns, and how the parts talk to each other (which side
   calls which, through what). The next agent reads that before 4,000
   lines of source; without it the first milestone's builder spent a
   quarter of an hour finding its way.
12. Commit as you go, each commit naming the lines it serves, and at
   least every hour even when the check does not pass (say "in progress"):
   a session can be cut off without warning. At the end
   of the milestone, report the score and the decisions you made, and go
   on to the next milestone if you were asked to.

A builder reads what bears on its item, not the game's whole record.
A design, plan and score that have seen fifteen builders are longer than
a builder's room (racing's were 243 thousand tokens; three builders in a
row held 130 to 160 thousand before any work, and one said its item as
given was two builders' worth). `python3 tools/read.py games/<name>
<line id>` prints the line's row and last entries, the plan's head, the
last judgings whole and the method's section, and with `--pit <word>`
the pitfalls that bear on the work whole and the rest by their first
line: about a tenth. The brief names that command and nothing else to
read first.

    Hand over at a milestone's end, or sooner. What you hold grows with
   every file read and every report, and all of it is paid for again on
   every turn; after a wait of more than five minutes it is paid for in
   full. A racing builder that held 790 thousand tokens spent nine
   tenths of its allowance on seven wakings after waits, and the
   allowance, not the machine or the work, stopped the run three times
   in a day. So: bring the plan's head up to date, report, and stop; a
   fresh builder that reads the plan's head carries on for a tenth of
   the cost a turn. `python3 tools/prompts.py --usage` says what you and
   each helper hold and have used; look before starting a helper and at
   each hour's commit, and hand over when you hold more than about 400
   thousand (an agent holds about 70 thousand before it has read
   anything, and about 170 after the reading and one run of the page).
   A builder has room for one large item. Three racing builders in a
   row were given "the driving's faults" as their third or fourth item
   after smaller ones (a test, a rebuild, a list to shorten), each
   reached 400 thousand as the smaller ones ended, and the item three
   judges had refused twice stood untouched for a day. So the item
   that has waited longest, or that the judges put first, is the
   builder's first and only large item; chores go after it or to a
   helper; and a plan's head whose first item has passed through two
   builders unbegun says so in its first line.
   Give a helper its brief as a file and one piece of work, not three:
   it starts at 70 thousand like you. The brief tells a helper what it
   needs of the procedure and the game (the line, the reference, the
   files, the rules that bind it); a helper told to read the procedure
   and the plan first held 150 thousand before it began and ran out
   before a third round. Ask for its report as its last
   message, short (a helper cannot always write files outside the
   code; `python3 tools/prompts.py <the session's folder> --since
   <today>` writes every agent's last words to a file for copying whole
   into `SCORE.md`; the folder is the newest under
   `~/.claude/projects/*/`). Commit before you start a helper
   that builds, and tell it which commit it builds: two agents in one
   worktree build from each other's unfinished files. Tell it to commit
   after every passing step, and when you wait for one, wait once:
   every look "to see how it is doing" is a full reading of everything
   you hold. Wait inside one command that returns when the helper's
   commit lands (a loop on `git log -1` with a time limit), or do work
   that does not overlap. Do not end your turn to wait: a builder that
   is itself someone's agent is taken to have reported, and its helper
   is left running with nobody to read it.

13. Keep every asset, and how it came to be, in the library outside
   the repository: `python3 tools/keep.py <kind>/<name> ...` (its top
   says how). Anything made, fetched or generated for the game (a model,
   a picture, a sound, a film, a scan made light) is not in git, lives
   in a folder that is removed with the worktree, and is worth more than
   the game it was made for. Keep it when it is made and each time it is
   made again, with the scripts that made it, what was asked for (the
   description given to a service, or the prompt you gave the agent that
   made it, saved as a file before you send it), where it came from and
   its licence, and a picture. A version a judge said no to is kept too:
   the way from nothing to the asset is what the next game needs. At a
   milestone's end, run `python3 tools/keep.py --list` and check that
   nothing the game draws or plays is missing from it.

A measured line can hold a milestone as a taste line can. Each fresh
reader of a test finds more it does not test, and each list is true;
racing spent two builders on what one trip off the road costs, the
test grew to fifty-one drives whose count moved by fourteen when one
sum was reordered, and the larger thing the critic had named for the
same taste line (one rival where a field should be) was not begun.
When a line's test has been rewritten twice and the line still fails,
ask what a player would now notice. If what is left is the test's
exactness and a part the critic called "no as made" waits behind it,
write the line open with its numbers and what is left, and go to that
part. Come back to it once, when the part is done.

When you are unsure what to do next, do not pick the nearest thing. Read
the plan.

## Judging taste

A `T` line is judged by three fresh agents, started separately, none told
what another said or what the builder thinks. Run every panel with the
same brief, so panels in different games and milestones mean the same
thing. Fill in the parts in angle brackets and give it, unchanged
otherwise, to each of the three:

> You are judging one quality of a game, as a player and critic would,
> against the best games of its kind. You did not make it and owe its
> maker nothing.
>
> The question: <the line's id and its question, word for word>.
> The games it is held against: <names, and the reference pictures or
> footage from `reference.md`, as files or links>.
> The game: <the pictures and film, as files: the same views as the
> references where there are any>. You may also open it at <address>
> and play it with `node tools/look.mjs` (its top says how); look at
> what you need to.
>
> Answer in this form and nothing else:
>
>     <id> yes|no
>     fault: <the one thing that most keeps it from yes, in a sentence>
>     where: <a file name and a moment, or "throughout">
>     also: <up to three more faults, a line each>
>
> Say yes only if you would not tell it apart from those games on this
> question. Do not grade on effort, on what a browser can do, or on how
> early the work is.

The line passes when all three say yes. Write the three answers into
`SCORE.md` whole.

The panel gives a verdict, not a list of work. Each judge names the one
fault it sees first, so fixing what a panel named and asking again finds
the next fault, and the next: both games here failed four panels on one
line that way, each time on a new fault. After a no, before any work,
start one more fresh agent as a critic. Give it the references and the
game as the panel had them and ask for every difference that a player
would notice between them on this question, in order of how much each
matters, each with where it shows; and whether the way this part is made
can reach the bar at all, or what would. Keep its list in `SCORE.md`.
Work the list from the top, changing the way the part is made if the
critic says it cannot reach the bar, and go back to the panel only when
the list is done or what is left is small. The builder does not write
this list: it knows what was hard to make, not what a player sees.

A fault that is "too little" or "too much" of something is mended to a
range, not in a direction. Before building the mend, write a measured
line with a least and a most, both taken from the references (what does
one late brake cost in the games the line is held against: seconds, a
place, the race?), and build until the game is inside it. Racing's
judges said a mistake cost nothing; the builder made mistakes cost, with
a least and no most, and the next panel's first fault was the opposite:
one late brake ended the race. Two panels were spent on one fault. When
a panel's first fault is the opposite of the last panel's, the mend had
no far bound: write it before anything else is built. Say of each
bound where it came from, and of one that is your own that it is: a
reviewer of racing's race-after-lap-one line found ten of its bounds
were the builder's and not said to be.

A test that passes before the mend does not measure the fault. When
judges or a critic name a fault and the staged test of it already
passes, the test's bound is loose, not the judges wrong: tighten it to
the references' number until it fails on the build they judged, and
only then build. Racing's critic said of how the cars race "They hold
station"; the staged test (a car 3 s a lap quicker is by within a lap)
passed 27 of 28 before any change, so the builder took passing as
sound and mended the grid instead; the next panel said "a procession",
a quicker car half a second behind a slower one for a whole lap. In
the games it is held against that car is alongside within corners. A
lap was the builder's bound.

Every panel's first fault becomes a measured clause, and no panel is
asked again while one of those clauses fails. Judges name what they
see first; a build that still fails a clause written from an earlier
panel will be told that fault again, at the cost of a build, the takes,
three judges and a critic. Racing went to its seventh panel on one line
with "no car changes place" already failing in its own test, because
the brief said to go to the judges at a token count: all three judges
named it.

When panels on one line swing between two opposite faults (nobody
passes, then the player is alone, then a procession; the win is never
in play, then nothing changes place), stop mending the last one named.
A choice in how the part is made trades one fault for the other (here:
where the cars start and how their paces are spread). Put every fault
the panels have named into one test as clauses, make the choice a set
of numbers the test can be run over, and run it over them all: either
some setting passes every clause, or the run shows which two clauses
no setting passes together, and that pair is a design decision to
write down with what the references do, before anything more is
built. This is what a simulation that runs faster than a person plays
is for.

A taste line can hold a milestone for ever, because each panel names the
next fault once the last is fixed. When one line has failed three
panels in a milestone and every other line of the milestone passes, write
it down as open with every panel's faults and go on to the next
milestone. The line is judged again when the whole game is. A game with
every part at nearly the bar is worth more than one corner at the bar
and nothing else.

Going on does not put off a change in how a part is made. Where the
critic says a part cannot reach the bar as it is made (a car that is the
wrong kind of model, trees that are flat cards, fights with one idea),
that is now the plan's biggest unknown, and step 5's rule holds: it comes
next, before the next milestone's other lines, and it is proved on one
piece first. Make one car, one tree, one fight the new way; show that
one piece beside the reference of the same thing to a fresh judge, who
says whether it would be told apart and why; only then make the rest
that way. Do not make more of the part the old way meanwhile: racing
dressed a whole circuit with trees and cars that five panels had said
were not at the bar, and the sixth panel said so again of all of it.
Find the new way before making the piece; do not invent it. How do the
games the line is held against make this part? Their makers' talks and
breakdowns, an engine's own manual and the tools artists use say it: a
tree there is limbs that taper into twigs, leaf clusters the size of
leaves on small cards, shading taken from the crown as a whole, light
through the leaves, several shapes, and lighter copies for distance.
Write the parts of the method down (`docs/MAKING_ASSETS.md` keeps what
is known for each kind of asset, what has been tried here and what its
judge said; add to it), and for each part say what gives it on this
machine: a generator, a library of scans or models with a licence that
allows shipping, a shader. A piece that leaves out a part the method
names will be told apart by that part: racing's second tree (big soft
pads cut from a scan's leaves, on stumps) was built in half an hour
without asking how a game's tree is made, and its judge listed exactly
what such a tree has and it had not. Say before the judge does whether
you would tell it apart; both of racing's helpers had, rightly, and a
judge was spent to hear it.

This is your decision, not the person's. If a session's work finds no
way (the repository has no model of the kind, no tool makes one), write
what you tried and what is missing in the journal and in
`docs/MAKING_ASSETS.md` as a gap in the engine, and then go on.

The pictures and film are not chosen by the builder. They are taken by a
script the game keeps (`games/<name>/tools/takes.mjs` or the like), run
once on the build to be judged, into
`games/<name>/target/panel-<milestone>/` (kept on disk, not committed):
the same views as the references, a film of a lap or a level, and, for a
line about play, the game played by its test players at three levels of
skill (clean, one mistake, careless) with a log by time of what a
player would feel (speed, place, the gap to the next rival, time lost
after each mistake). What the script takes is part of the design's
evidence: a fresh reviewer reads the list once and adds what it misses,
and a judge who needs a view it lacks asks for it by name and the
script gains it. All three judges and the critic then work from the
same takes, and a judge opens the game itself only to look at what the
takes cannot show. Why: racing's judges each wrote their own scripts to
drive and film, which took each half an hour of a browser holding 6 GB
and two hundred thousand tokens or more; one steered into a wall from
the grid by its own script's fault and judged the game by it; and a
panel of three could not be run to its end on a machine someone was
using. A critic working only from a judge's takes wrote its whole list
in six minutes. Never keep evidence in a temporary folder: the machine
empties it.

A judge, critic or reviewer that works from files may be run on another
maker's model with `tools/codex.sh <folder> <brief file> <answer file>`
(its top says how). It costs nothing of the builder's allowance, and a
reader from another maker does not share the builder's habits of eye.
Give it the same brief, unchanged; write in `SCORE.md` which model each
judge was. A builder's own session may refuse to send files outside (it
did, 2026-11-20): then do not work around it. For a panel, write the
briefs as files, take the evidence, say in the plan's head that the
panel is due, and hand over; whoever started you runs it. A single
reader of a dated change is small enough to start as an agent of your
own.

A panel is cheap beside building the wrong thing, but it is not free:
judge only the lines a milestone touched, and the whole game at the end.

In a design written before 2026-11-18, `P` lines about look, feel, words
or fun are judged this way; only sound and the physical device stay with
the person.

## The tools

    python3 tools/design.py games/<name>                # is the design well formed; where does each line stand
    python3 tools/design.py games/<name> --no-run       # the same without running the tests
    python3 tools/design.py games/<name> --milestone 2  # one milestone's lines, every judge, and only their tests

It reads `DESIGN.md`, says what is wrong with its form, counts the lines
by judge, and runs the game's tests. For that the design names one
command, on a line of its own:

    Check: `cd sim && cargo run --release --bin check`

run from the game's folder. Given line ids as arguments, it runs only
those (`--milestone` passes them). It prints one line for each test that
is written, and nothing for those that are not:

    D1 pass 0-60 mph 2.93 s (+4.6%)
    D10 fail the page part is not written

The tool sets these beside the design: every measured line is `pass`,
`fail` or `not written`. It also reads `PLAN.md` and says which
essential lines are in no milestone. It fails if the design is
malformed, if the plan and the design disagree, if a test fails, or if a
test names a line the design does not have.

For a game that runs in a browser page:

- `tools/browser.mjs` is the browser a test drives: a headless Chrome of
  its own, keys, mouse, a stand-in gamepad, pictures, film, and `lines()`
  to print results the way `design.py` reads them. A measured line about
  the page (a menu, pause, what happens on losing focus) is tested by
  driving the real page with it; `games/racing/tools/page.mjs` is an
  example, which its check command runs.
- `node tools/look.mjs <address> <out-dir> <steps>` looks at a page for a
  reviewer or a person: pictures, and film (a video, and twelve moments
  side by side for a reviewer who reads pictures). Lines judged `Lv` are
  looked at through it.
- Give the page a way to run faster than the clock and to play itself
  (racing: `?fast=16&auto=1`), so a test can drive a whole race in
  seconds.
- Have the page ask afresh, on every visit, for any list it reads that a
  new build can change. A browser keeps old copies; the first review of
  the racing game met a race with silent lights because of one.

## Honest work

- A number is recorded with the evidence that the thing happened. Save
  and look at the picture beside a timing: a frame that drew nothing is
  very fast.
- A claim in a README or a comment is not a pass.
- Say what failed and what was skipped. A score that flatters is worse
  than none, because the next step is chosen from it.
