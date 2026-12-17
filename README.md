# Scam Shield

Rules decide, a small local AI explains. Built for the DEV OpenClaw Challenge: Round 2.

Scam Shield labels each email in a folder `SAFE`, `SUSPECT` or `SCAM` with plain Python rules (about 2 ms for 20 emails).
Flagged mail can then be passed to OpenClaw (`openclaw agent --local`, local `llama3.2:3b` through Ollama) for a two-sentence plain-language explanation.

**All emails in this repo are fictional test data. No real mailbox, credentials or personal data.**

## Run

```text
python scam_shield.py --dir=fourth_inbox            # rules only, accuracy + timing
python scam_shield.py --dir=mock_inbox --explain     # also explain up to 3 flagged emails with OpenClaw
```

Needs Python 3. The `--explain` step also needs OpenClaw (Node 24.16+ or 26.1+) and Ollama with `llama3.2:3b`:

```text
npm install -g openclaw
openclaw onboard --non-interactive --accept-risk --mode local --auth-choice ollama --skip-daemon --skip-channels --skip-skills --skip-search --skip-hooks --skip-ui --skip-health
openclaw config set tools.profile minimal
```

No gateway, service or channel is started.

## Test sets and honest results

| Folder | Emails | Matched | Notes |
|---|---|---|---|
| mock_inbox | 12 | 12 | used to build the rules |
| fresh_inbox | 20 | 20 | rules adjusted after a first miss |
| third_inbox | 20 | 19 | was 16/20 before the v3 rules |
| fourth_inbox | 20 | 15 (75%) | written after the rules were frozen, run once |

The first three sets were used to build the rules, so their scores are optimistic. Expect roughly 75 to 80 percent on new emails.
The fourth set missed a rental-deposit scam, a fake call-back-number renewal scam and a fake court summons, and flagged two genuine emails.
Keyword rules catch loud scams and miss quiet ones. The test emails were written by the author, so this is not an independent benchmark.

## Limits

- English only, keyword based.
- Each OpenClaw call took about 60 to 120 seconds on a GTX 1650 laptop.
- The OpenClaw workspace-only file setting was not verified as a sandbox.
- Letting OpenClaw run the whole workflow (list inbox, run the rules tool, write a report) failed with both llama3.2:3b and qwen2.5:7b; the exec allowlist refused their commands. Only read-and-explain is claimed.

## Disclosure

Model: llama3.2:3b via Ollama (local). Third-party: OpenClaw (MIT), Ollama, Python standard library. No paid service.
Code, test emails and write-up were drafted with Claude (Anthropic).

## License

MIT. See LICENSE.

## Publish checklist (before anything goes public)

- [ ] Author approves publishing the repo and the exact files in it
- [x] License chosen: MIT
- [ ] Re-scan for personal data
- [ ] Upload the demo video to a host the author controls and paste its URL into the DEV post
- [ ] Author confirms track, eligibility (18+) and posts the DEV article themselves or gives an explicit yes


