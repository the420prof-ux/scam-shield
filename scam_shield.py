"""Scam Shield (mock only). Rules-first deterministic core; an AI model only EXPLAINS.
Reads mock emails from mock_inbox/*.json. No real accounts, no network, no service.
Usage:  python scam_shield.py            -> rules only, with timing and accuracy
        python scam_shield.py --explain  -> also ask OpenClaw (local, minimal tools) to explain flagged mail
"""
import json, re, sys, time, subprocess, pathlib

HERE = pathlib.Path(__file__).parent
BRANDS = {"paypal": "paypal.com", "amazon": "amazon.com", "microsoft": "microsoft.com",
          "apple": "apple.com", "netflix": "netflix.com", "irs": "irs.gov", "cra": "canada.ca"}
URGENT = r"within \d+ (hours?|days?)|immediately|urgent|final notice|act now|account (is )?(locked|suspended|closed)|expires? (today|soon)"
CREDS = r"password|verify your (account|identity)|log ?in|sign ?in|social insurance|ssn|card number|one-time code|otp"
PAYMENT = r"gift ?card|bitcoin|crypto|wire transfer|western union|release fee|processing fee|pay .{0,20}fee"
PRIZE = r"you (have )?won|lottery|inheritance|refund|you are owed|claim your"
BAD_EXT = r"\.(exe|scr|js|vbs|zip|iso)\b"
# Added after the fresh-set test (v2): asking for bank details, and boss/friend-in-trouble pressure.
BANK = r"(account|routing|transit|institution) (number|details)|bank (details|account|information)|new (bank|account)|direct deposit"
BANK_ASK = r"reply with|send (me|us)|provide|update your|confirm your|share your"
# v3 (three rules added after the fourth test): cheque overpayment, remote-access tech support, boss pre-text.
CHEQUE = r"che(que|ck) (to|and) (deposit|cash)|deposit (the|this|it)\b.{0,40}(forward|send|transfer)|forward the (balance|rest|difference)|overpay"
REMOTE = r"remote access|allow .{0,20}(remote|access)|call (our )?(toll[- ]?free )?(number|us) (now|immediately)|your (computer|pc|device) is infected|virus detected"
BOSS = r"are you available|are you at your desk|need you to handle something|handle something (urgent|for me)|reply (as soon as|asap)|i can ?not take calls|cannot take calls"
PRESSURE =r"keep (this )?(confidential|private|between us)|can ?not talk|cannot talk|in a meeting|quick favou?r|don'?t tell|pay you back|please hurry|lost my (wallet|phone|passport)|stranded"
TLDS = {"zip", "top", "xyz", "click", "work", "tk", "ru"}


def domain_of(addr):
    m = re.search(r"@([A-Za-z0-9.\-]+)", addr or "")
    return m.group(1).lower() if m else ""


def lookalike(dom):
    d = dom.replace("1", "l").replace("0", "o").replace("rn", "m")
    for b, real in BRANDS.items():
        if b in d and not (dom == real or dom.endswith("." + real)):
            return True
    return False


def score(mail):
    text = f"{mail.get('subject','')} {mail.get('body','')}"
    low = text.lower()
    dom = domain_of(mail.get("from", ""))
    pts, why = 0, []
    if lookalike(dom):
        pts += 4; why.append("sender domain imitates a known brand")
    if dom.split(".")[-1] in TLDS:
        pts += 2; why.append("unusual domain ending")
    if re.search(URGENT, low):
        pts += 2; why.append("urgency or threat wording")
    if re.search(CREDS, low):
        pts += 2; why.append("asks for login or personal details")
    if re.search(PAYMENT, low):
        pts += 4; why.append("asks for gift cards, crypto, wire or an upfront fee")
    if re.search(BANK, low) and re.search(BANK_ASK, low):
        pts += 4; why.append("asks you to send bank account details")
    if re.search(CHEQUE, low):
        pts += 4; why.append("cheque overpayment pattern: deposit then forward money")
    if re.search(REMOTE, low):
        pts += 4; why.append("remote-access or fake virus tech-support wording")
    if re.search(BOSS, low):
        pts += 3; why.append("boss-style opener asking you to reply urgently")
    if re.search(PRESSURE, low):
        pts += 2; why.append("secrecy or personal-emergency pressure")
    if re.search(PRIZE, low):
        pts += 2; why.append("prize, refund or windfall claim")
    if re.search(BAD_EXT, low):
        pts += 3; why.append("risky attachment type")
    for url in re.findall(r"https?://([^/\s]+)", text):
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", url) or lookalike(url.lower()):
            pts += 3; why.append("link goes to a lookalike or raw IP address"); break
    verdict = "SCAM" if pts >= 5 else "SUSPECT" if pts >= 3 else "SAFE"
    return verdict, pts, why


def explain(mail, verdict, why):
    # Short prompt on purpose: the model only restates the rule findings in plain words.
    prompt = (f"A scam checker marked this email {verdict} because: {'; '.join(why)}. "
              f"Subject: {mail['subject']}. In 2 short plain sentences tell a non-technical person "
              f"why it is risky and what NOT to do. No lists.")
    t = time.time()
    r = subprocess.run(["openclaw", "agent", "--local", "--message", prompt, "--thinking", "off", "--timeout", "240"],
                       capture_output=True, text=True, shell=True)
    out = "\n".join(l for l in r.stdout.splitlines() if not l.startswith(("[", "node.exe"))).strip()
    return out, time.time() - t


def main():
    folder = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--dir=")), "mock_inbox")
    mails = [json.loads(p.read_text(encoding="utf-8-sig")) for p in sorted((HERE / folder).glob("*.json"))]
    do_explain = "--explain" in sys.argv
    t0 = time.perf_counter()
    results = [(m, *score(m)) for m in mails]
    rules_ms = (time.perf_counter() - t0) * 1000
    right = 0
    print(f"{'id':<4}{'expected':<9}{'got':<9}{'pts':<4} reasons")
    for m, v, p, why in results:
        flag = "SCAM" if v in ("SCAM", "SUSPECT") else "SAFE"
        ok = flag == m["expected"]
        right += ok
        print(f"{m['id']:<4}{m['expected']:<9}{v:<9}{p:<4}{'OK ' if ok else 'MISS'} {', '.join(why) or '-'}")
    print(f"\nRULES ONLY: {right}/{len(mails)} matched expected; {rules_ms:.1f} ms total for {len(mails)} emails")
    sc = [(m, v) for m, v, p, why in results if m["expected"] == "SCAM"]
    sf = [(m, v) for m, v, p, why in results if m["expected"] == "SAFE"]
    print(f"  scams flagged (SUSPECT or SCAM): {sum(v != 'SAFE' for _, v in sc)}/{len(sc)}; "
          f"scams at full SCAM level: {sum(v == 'SCAM' for _, v in sc)}/{len(sc)}; "
          f"safe left alone: {sum(v == 'SAFE' for _, v in sf)}/{len(sf)}")
    if do_explain:
        flagged = [(m, v, why) for m, v, p, why in results if v != "SAFE"][:3]
        for m, v, why in flagged:
            text, secs = explain(m, v, why)
            print(f"\nEXPLAIN {m['id']} ({secs:.0f} s): {text}")


if __name__ == "__main__":
    main()
