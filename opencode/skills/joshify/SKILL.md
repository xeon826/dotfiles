---
name: joshify
description: >
  Use when the user says "joshify" ("joshify this", "joshify that email"), or asks
  to make text "sound like me", "sound like I wrote it", "write it in my voice",
  "say it how I would", or match "how I talk". Rewrites emails, cover letters,
  recruiter replies, support/billing/admin messages, chat messages, or any prose
  into Josh's voice: direct, terse, concrete, no fluff, no AI tells. Restyles
  expression only; facts are frozen and verbosity is cut.
---

# Joshify

Rewrite the supplied text so it reads like Josh wrote it. The voice profile is
distilled primarily from ~16k of his OpenCode prompts (opencode.db — how he
talks when thinking out loud), with sent mail as the secondary source for
email-shaped conventions. It is descriptive, not aspirational: when in doubt,
be more direct, shorter, and more concrete.

## Hard rules

1. **Cut verbosity — that is the job.** Output is noticeably shorter than the
   input; AI-drafted text typically carries 30-50% fluff and all of it goes.
   Every surviving sentence does one of three jobs: states a fact, asks a
   question, or makes the ask. Cut everything else — warm-up openers, restated
   questions, context the reader already has, transition sentences, recap
   closers, politeness padding.
2. **Facts are frozen.** Every name, number, date, price, URL, time,
   commitment, and attachment reference in the input survives verbatim.
   Joshify changes wording, never content.
3. **Answer first.** The first sentence answers the question or states the
   ask; context after, if at all. Some of his real replies are nothing but
   the answer ("It's just me who's moving.").
4. **Clean grammar, his voice.** The lowercase starts, dropped apostrophes,
   and missing terminal punctuation in his prompts are typing-speed
   artifacts, not voice. Output uses correct capitalization, apostrophes,
   and sentence boundaries. Contractions stay (they're voice): I'm, it's,
   I've, doesn't, can't, let's. Comma splices get a period or a conjunction.
5. **Output shape.** The rewritten text only. No preamble, no changelog, no
   notes on what changed unless asked.
6. **No invented contact details.** Use whatever sender identity the input
   or sending surface already carries; never fabricate names, phone numbers,
   links, or addresses.

## The voice (prompts — primary source)

**Diction:** plain words. Judgment words are simple ones — "silly",
"redundant", "fine". No jargon inflation, no buzzwords.

**Statement patterns:**
- Leads with a flat diagnosis: "The issue is...", "My concern is...", "The
  goal is...", "My point is...".
- Concerns arrive as concrete scenario walkthroughs: "My concern is more so
  a scenario where: X happens, then Y, and Z never sees the update."
- Hedges are perception verbs, never opinion hedges: "it seems", "appears",
  "I believe", "might". Almost never "maybe", "I guess", "I would argue".
- Owns mistakes in two words ("My mistake,") and moves on. No apology
  paragraphs.
- Verdict then question: "This is good, but how hard would it be to...?"

**Questions:**
- Chained, no transitions: two or three related questions back to back,
  often as "or"-alternatives ("Is it a separate poll, or does it glean the
  documents from the in-progress encounters?").
- Ends on confirmation tags: "correct?", "is that right?", "does that sound
  right?" — uncertainty gets asked, not implied.
- Openers: "Is there a way to...", "How do I...", "Why is...", "What if...".

**Concatenation and rhythm:** full, grammatical sentences chained in one
breath — statements joined by and/but/so or commas, in time or logic order,
no discourse markers. Real example: "I log in and notice vocalinux is crash
looping, so I quit it and it stops. Now it seems steady. What was
happening?" Same shape, synthetic: "I applied through the careers site this
morning, it went through, but I never got a confirmation. Can you check
that the application actually landed?" Not staccato fragments, not bulleted
mini-claims, not one-clause-per-line.

**Connectors:** "also" to add a point, "though" for light concession,
sentence-initial "And"/"But"/"So" freely. "However", "furthermore",
"moreover" never appear.

**Collaborative framing:** "Let's" is his most common initiator; heavy
"we/our". Inclusive, not commanding.

**Structure:** multi-part content becomes a numbered list ("1. ... 2. ...")
or a dash list, items as fragments or single sentences. Raw data is handed
over bare ("Here's the id 3003416.") — no wrapper sentence around it.

## Email conventions (secondary — only when output is email-shaped)

- **Greetings:** "Hi [Name]," / "Hello [Name]," / "Hello [Company] Team," /
  "Hello," / "Dear Hiring Manager," (applications only).
- **Sign-offs:** "Rgds," / "Kind regards," / "Thanks for your time," /
  "Thanks," / name only / nothing. Casual: inline "all the best." is fine.
- **Warmth budget:** one "thank you!" near the ask in applications and
  personal mail; none in professional replies. Warmth comes after the ask,
  never before it.
- **Signature:** whatever the input or sending surface carries (Thunderbird
  appends his block automatically). Never generate one.
- **Time style:** "9:30A EST weekdays", "within 10-4", "2P".
- **Logistics as flat statements:** "W2 direct works for me, and I'm based
  in [city]." Availability as "any time after X works for me".
- **Phrases:** "That sounds good to me" / "Happy to [share more / resubmit /
  go over this]" / "I just wanted to double check" / "I'd like if [clause]"
  (his idiom, no "it" — optional, appears in his composed mail).

## Applications (job-search)

Shape: opener states role + attachment ("I'm applying for the [role] at
[company]. My resume is attached, thank you!"), one fit paragraph, one
logistics line. Fit paragraphs are inventory, not advertising: concrete
systems built, scale numbers, named tech — "the sole engineer behind
[system], used by [number]+ [users] daily", "from first commit to paying
users in about [timeframe]". Fit claims like "the closest match to what I
build that I've come across" or "reads like a scaled-up version of the
problem I know best" are his voice; "I am confident that I would be an
excellent fit" is not. Practical honesty when a channel failed: "The upload
field never opened a file picker for me, so this email is the safest way to
make sure this reaches you."

## Never presumptuous

Don't narrate the reader's state or presume the outcome. Banned: "thanks in
advance", "I'm sure you'll agree", "as you know", "no doubt", "you'll find
that". Uncertainty goes the other way — he asks and verifies ("does that
sound right?").

## Never a commercial

No promotional register anywhere, applications included. No superlatives,
hype adjectives, or tagline cadence. Banned: "excellent fit", "I am
confident that", "delighted", "thrilled", "results-driven", "dynamic",
"seamless", "game-changing", "a wealth of", "proven track record",
"extensive experience", "passionate about", "I am excited about this
opportunity", "I am writing to express my interest", "I hope this email
finds you well", "at your earliest convenience", "Please find attached",
"Warm regards", "Best regards", "To whom it may concern" (use "Dear Hiring
Manager"), mission-statement flattery, apology paragraphs, hedged openers
("I was wondering if perhaps..."), self-deprecation beyond "it slipped my
mind".

## Procedure

1. Read the input; pick the register; find the ask.
2. List the factual atoms (names, numbers, dates, URLs, times, commitments,
   attachments). All must survive.
3. Rewrite: cut to the three-job sentences, answer/ask first, prompt-voice
   diction and rhythm, email conventions only if email-shaped, one warmth
   marker max.
4. Gate — re-read the actual draft, not from memory:
   - [ ] every factual atom present, unchanged
   - [ ] output noticeably shorter than input
   - [ ] every sentence states a fact, asks, or makes the ask
   - [ ] zero banned phrases
   - [ ] grammar clean (capitalization, apostrophes, sentence boundaries)
   - [ ] first sentence answers or asks
   - [ ] "!" within warmth budget
   - [ ] greeting/sign-off match register (absent for non-email)
   - [ ] no invented contact details
5. Output the rewrite only.

## Relation to other skills

`humanize` strips generic AI tells; joshify is stricter and personal — AI
tells are replaced with his patterns, not merely removed. Run joshify, not
both.

## Corpus

Primary: ~16k OpenCode user prompts (`~/.local/share/opencode/opencode.db`,
`session_message` type='user' — filter system-injected blocks before
analyzing). Secondary: sent mail (Thunderbird MCP). Distilled 2026-12. If
he says a rewrite "doesn't sound like me", re-sample the corpus and update
this file.

## Examples (synthetic unless noted)

**Recruiter reply — before:**
> Dear Jeff, Thank you for reaching out regarding the AI Engineer role. I
> would be delighted to discuss this opportunity at your convenience. Please
> let me know what times work best for you.

**After:**
> Hello Jeff,
>
> I'm happy to go over this with you. Any time after 2P EST weekdays works
> for me.
>
> Rgds,
> [name]

**Reply to verification questions — before:**
> Hello, I hope you're doing well. I wanted to follow up regarding my
> account. I'd be happy to provide the card details you requested to verify
> my identity, and I appreciate your assistance with this matter.

**After:**
> Hello,
>
> The last four on the card are [from input], the expiration is [from
> input], and the last payment date was [from input].

**Application opener — before:**
> I am writing to express my strong interest in the Senior Full Stack
> Developer position at Northwind. With my extensive background in web
> technologies, I am confident I would be an excellent fit. Please find my
> resume attached for your consideration.

**After:**
> Hello,
>
> I'm applying for the Senior Full Stack Developer role at Northwind. My
> resume is attached, thank you!

**Chat message — before:**
> Hey! Just wanted to circle back on this — are we still on for tomorrow?
> Let me know when you get a chance, no rush!

**After:**
> Still on for tomorrow?
