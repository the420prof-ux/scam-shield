---
title: "Scam Shield: rules decide, OpenClaw explains (and what 75% really means)"
published: false
description: "A local scam-email checker: plain rules give the verdict, OpenClaw with a 3B local model explains. Honest accuracy on four test sets."
tags: openclawchallenge, openclaw, python, security
# DRAFT ONLY. Do NOT publish. Publishing needs the author's own yes on this exact post.
# Structure below follows the official Round 2 submission template (read from the challenge page, Dec 16 2026).
# TODO before publishing (see PUBLISH-CHECKLIST in repo-package/README.md):
#   - [VERIFY] public repo URL (Setup section)   - [VERIFY] hosted demo video link (Demo section)
#   - [VERIFY] the author confirms track choice    - [VERIFY] the author confirms he is 18+ and eligible under the official rules
---

*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

Scam Shield checks an inbox and labels each email `SAFE`, `SUSPECT` or `SCAM`, then explains flagged mail in plain words.
It is meant for anyone who gets scam emails and wants a second opinion that runs on their own computer: no cloud, no mailbox login.
In this entry it runs on a **mock inbox** of fictional emails.

## How it works

- **Rules give the verdict.** A plain Python rules engine scores each email (lookalike sender domain, odd domain ending, urgency, login or password requests, gift cards, crypto or fees, bank-detail requests, cheque-overpayment, remote-access "tech support", boss-style pressure, risky attachments, lookalike links). About 2 ms for 20 emails.
- **OpenClaw explains.** OpenClaw (`openclaw agent --local`, local model `llama3.2:3b` through Ollama) is called for flagged mail, with a short prompt built from the rule findings, to explain in two plain sentences why it is risky and what not to do.
- **OpenClaw reading the mock inbox as a tool:** with only the `read` and `ls` tools allowed, the agent read mock email files from its workspace. I proved the tool really ran with a made-up code word in a file that the model could not guess (it returned it in a fresh session; in a reused session it refused because of earlier scam-checking context).
- **Tried and failed (full workflow):** I also tried letting OpenClaw run the whole workflow (list the inbox, run the rules tool per email, write a report) with command execution locked to an allowlist of that one tool. `llama3.2:3b` and then `qwen2.5:7b` both failed: the commands were refused by the allowlist and no report was written. The lock worked (every off-list command was denied), but I could not get either local model to use the allowed command correctly, so the entry does not claim this.
- **Honest scope:** the rules decide the label. OpenClaw's part is the tool-based reading and the plain-language explanation. I would rather say that than overstate it; the challenge asks that OpenClaw does a meaningful part of the work, and judges can decide if this is enough.

### Honest accuracy

I wrote four sets of fictional emails. Sets 1 to 3 were used to build and tune the rules, so those scores are optimistic. Set 4 was written after the rules were frozen and run once.

| Set | Emails | Matched | Notes |
|---|---|---|---|
| 1 | 12 | 12 | used to build the rules |
| 2 | 20 | 20 | after rules were added for a first miss |
| 3 | 20 | 19 | 16/20 before the v3 rules |
| **4** | **20** | **15 (75%)** | never seen by the rules |

On set 4: 7 of 10 scams flagged (5 at full `SCAM`), 8 of 10 real emails left alone.
Missed: a rental-deposit scam, a fake call-back-number renewal scam, a fake court summons demanding prepaid cards.
False alarms: a genuine "are you available tomorrow at 2 pm?" from a manager, and a bank page saying it would *never* ask you to forward part of a deposit.
Keyword rules catch loud scams and miss quiet ones; some of my own new rules caused false alarms on real mail.

## Demo

<!-- {% embed HOSTED_VIDEO_URL %}  [VERIFY] the author uploads the video himself (YouTube or Vimeo, unlisted is fine); paste the URL here. -->
The 44 s demo is a rendered replay of **real captured output** with mock data (not a live screen recording): the fourth-set run, the explain step with real timings, and the scorecard. File: `demo/scam-shield-demo.mp4` in the repo.

## Track

**All I Want for Clawmas** (chosen by the author). It takes one recurring headache off a person's plate: scam emails in a personal inbox, checked locally with a plain-language explanation.

## Setup

Public repository: [VERIFY: URL once the author approves publishing].

```text
npm install -g openclaw        # install scripts were blocked by npm 11 and not needed for this demo
openclaw onboard --non-interactive --accept-risk --mode local --auth-choice ollama \
  --skip-daemon --skip-channels --skip-skills --skip-search --skip-hooks --skip-ui --skip-health
openclaw config set tools.profile minimal
python scam_shield.py --dir=fourth_inbox          # rules only, with accuracy and timing
python scam_shield.py --dir=mock_inbox --explain   # also ask OpenClaw to explain up to 3 flagged emails
```

Needs: Node 24.16+ or 26.1+, Python 3, Ollama with `llama3.2:3b`. No service, no gateway and no channels are started.

Findings worth knowing: each OpenClaw call took about 60 to 120 seconds on a GTX 1650 laptop (mostly start-up); onboarding defaulted to a `full` tool profile, so I set `minimal`; I could not verify that the workspace-only file setting blocks files outside the workspace, so this is not presented as sandboxed.

## Agent Session

Not included. [Optional per template.]

<!-- Disclosure: models = llama3.2:3b (used) and qwen2.5:7b (tried for the full workflow, failed), both via Ollama (local, free). Third-party code: OpenClaw 2026.12.13 (MIT), Ollama, Python standard library only. No paid service. All emails are fictional; no private data, credentials or keys. Pre-existing work: none; scam_shield.py and the test sets were written for this challenge. AI assistance: the code, test emails and this post were drafted with Claude (Anthropic). -->

## Limits

- Test sets are 12 to 20 emails that I wrote myself: not real mail and not independent.
- Rules are English-only and keyword-based.
- On this hardware the AI explanation is slow (about a minute each).
- A real improvement needs a stronger model or real labelled email data, not more patching.


