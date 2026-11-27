"""Reel specs for the Nov 2026 trend reels. See ../2026-11-trend-reels.md for the full scripts.

Beat fields:
  kind      hook | lockin | body | rehook | payoff | cta
  headline  big text at top (the hook beat is shown silent, text-only, per hook research)
  tag       label on the card's window bar
  rows      list of (icon, label, value, style); style: plain | blue | warn | ok
  vo        voiceover text (empty for the silent hook)
  hold      seconds the beat stays on screen when vo is empty
  gap       silence after the beat's voiceover
  footer    (left, right) small labels under the card
"""

REELS = {
    "101_ai_receptionist_trust": {
        "topic": "VOICE AI / FIELD TEST",
        "beats": [
            dict(kind="hook", headline="POV: your AI receptionist just told a caller “I'm a real person.”",
                 tag="LIVE CALL", rows=[("!", "AI RECEPTIONIST SAID", "“Yes, I'm a real person.”", "warn")],
                 vo="", hold=1.7, footer=("FRONT DESK", "ILLUSTRATIVE CALL")),
            dict(kind="lockin", headline="Everyone sells “never miss a call.”",
                 tag="AI RECEPTIONIST", rows=[("✓", "CALLS ANSWERED", "100%", "plain"),
                                             ("?", "CALLERS WHO TRUSTED IT", "Unknown", "warn")],
                 vo="Everyone's selling the AI receptionist that never misses a call. Nobody's telling you what makes callers hang up on it. Stay for the three-call test at the end.",
                 footer=("FRONT DESK", "ILLUSTRATIVE CALL")),
            dict(kind="body", headline="Say it's AI in line one.",
                 tag="CALLER SURVEY 2026", rows=[("≡", "WANT THE AI TO SAY IT'S AI", "80% of callers", "blue"),
                                                 ("✓", "RECEPTIONISTS THAT DISCLOSED", "~20% fewer hang-ups", "ok")],
                 vo="In a 2026 survey of US consumers, eighty percent said they want an AI receptionist to say it's AI at the start of the call. And receptionists that disclosed it saw about twenty percent fewer hang-ups.",
                 footer=("SOURCE: UPFIRST 2026", "VOICE AI REPORT")),
            dict(kind="rehook", headline="But honesty won't save the call that matters most.",
                 tag="", rows=[], vo="But honesty won't save the call that matters most.", gap=0.35),
            dict(kind="body", headline="Draw the line by stakes.",
                 tag="COMFORTABLE WITH AI FOR…", rows=[("✓", "HOURS & PRICES", "70%", "ok"),
                                                       ("→", "BOOKINGS", "45%", "blue"),
                                                       ("!", "PAYMENTS", "16%", "warn"),
                                                       ("!", "COMPLAINTS", "15%", "warn")],
                 vo="Seventy percent are fine with AI answering hours and prices. Forty-five percent for bookings. For a payment or a complaint, it drops to about fifteen percent. So let your AI take the easy calls. Not the angry ones.",
                 footer=("SOURCE: UPFIRST 2026", "CONSUMER SURVEY")),
            dict(kind="rehook", headline="Run this before it answers a single customer.",
                 tag="", rows=[], vo="So here's what to test before it answers a single customer.", gap=0.35),
            dict(kind="payoff", headline="The 3-call test",
                 tag="TEST ENVIRONMENT", rows=[("01", "LINE-ONE TEST", "Says it's AI in sentence one", "blue"),
                                              ("02", "ANGRY-CALLER TEST", "Hands off to a human, with context", "blue"),
                                              ("03", "PAYMENT TEST", "Refuses cards, routes to a person", "ok")],
                 vo="One. Call it. Does it say it's AI in the first sentence? Two. Say, I want a refund, this is ridiculous. Does it hand you to a human, with your details? Three. Try to give it a card number. It should refuse, and route you to a person.",
                 footer=("PRE-LAUNCH CHECKS", "ILLUSTRATIVE WORKFLOW")),
            dict(kind="cta", headline="Send this to the owner about to switch one on.",
                 tag="ADVAYA AI", rows=[("♥", "FOLLOW", "@advaya__ai", "blue"),
                                        ("✓", "PRACTICAL AI AUTOMATION", "AI you can trust with customers", "ok")],
                 vo="Send this to the owner about to switch one on. And follow Advaya AI for automation you can actually trust with customers.",
                 footer=("@ADVAYA__AI", "HIT THE FOLLOW BUTTON"), gap=0.8),
        ],
    },
    "102_mcdonalds_81_to_95": {
        "topic": "AI AGENTS / CASE STUDY",
        "beats": [
            dict(kind="hook", headline="McDonald's AI got 81% of orders right. Then they changed one thing.",
                 tag="DRIVE-THRU AI", rows=[("≡", "ORDER ACCURACY", "81%", "warn")],
                 vo="", hold=1.7, footer=("DRIVE-THRU", "INDUSTRY AUDIT")),
            dict(kind="lockin", headline="Three years. ~100 stores. Shut down.",
                 tag="DRIVE-THRU AI", rows=[("→", "2021–2024", "~100 US drive-thrus", "plain"),
                                            ("!", "STATUS", "Shut down. Now coming back.", "warn")],
                 vo="McDonald's pulled its AI drive-thru after three years. Now it's bringing it back. The reason it failed is the same reason your AI agent will. Stay to the end for the test.",
                 footer=("SOURCE: CIO, SEP 2026", "CASE STUDY")),
            dict(kind="body", headline="It wasn't the accuracy.",
                 tag="ORDER AUDIT", rows=[("!", "AI ALONE", "81% accurate", "warn"),
                                          ("✓", "AI + HANDOFF TO STAFF", "95% accurate", "ok")],
                 vo="Everyone blamed accents and noise. But an industry audit found AI voice ordering was eighty-one percent accurate on its own. When it got stuck and handed the order to an employee, ninety-five. Staff were standing right there. Nothing called them.",
                 footer=("SOURCE: QSR DRIVE-THRU REPORT", "VIA CIO")),
            dict(kind="rehook", headline="And the errors weren't random.",
                 tag="", rows=[], vo="And the errors weren't random. That's the scary part.", gap=0.35),
            dict(kind="body", headline="Same customers. Same mistakes.",
                 tag="ERRORS BY ORDER TYPE", rows=[("✓", "STANDARD ORDERS", "Mostly fine", "ok"),
                                                   ("!", "CUSTOM REQUESTS", "Most of the errors", "warn")],
                 vo="Most wrong orders came from custom requests. The customer who wants it slightly different. The system is right for almost everyone, and keeps getting it wrong for the same small group. Often, your regulars.",
                 footer=("PATTERN", "ILLUSTRATIVE")),
            dict(kind="rehook", headline="Don't ask how accurate it is. Ask this.",
                 tag="", rows=[], vo="So don't ask how accurate your AI is. Ask this instead.", gap=0.35),
            dict(kind="payoff", headline="The “I don't know” test",
                 tag="TEST ENVIRONMENT", rows=[("01", "CONFUSION TEST", "Asks again instead of guessing", "blue"),
                                              ("02", "CUSTOM-ORDER TEST", "Odd request survives word for word", "blue"),
                                              ("03", "HANDOFF TEST", "Human sees the whole conversation", "ok")],
                 vo="One. Mumble, or ask for something off the menu. Does it ask again, or guess and carry on? Two. Make an unusual request, and check the final record. Did it survive word for word? Three. When it gives up, can the human see the whole conversation, or does the customer start over?",
                 footer=("PRE-LAUNCH CHECKS", "ILLUSTRATIVE WORKFLOW")),
            dict(kind="cta", headline="The best AI knows when to stop.",
                 tag="ADVAYA AI", rows=[("♥", "FOLLOW", "@advaya__ai", "blue"),
                                        ("✓", "PRACTICAL AI AUTOMATION", "We test what breaks first", "ok")],
                 vo="Send this to whoever's choosing your AI agent. And follow Advaya AI. We test what breaks, before your customers find it.",
                 footer=("@ADVAYA__AI", "HIT THE FOLLOW BUTTON"), gap=0.8),
        ],
    },
    "103_400k_emails": {
        "topic": "AI AGENTS / GUARDRAILS",
        "beats": [
            dict(kind="hook", headline="His automation sent 400,000 emails in 3 days.",
                 tag="EMAIL AUTOMATION", rows=[("!", "EMAILS SENT", "400,000", "warn")],
                 vo="", hold=1.7, footer=("MARKETING OPS", "REPORTED CASE")),
            dict(kind="lockin", headline="“I don't have 400,000 customers.”",
                 tag="EMAIL AUTOMATION", rows=[("→", "SENT IN 3 DAYS", "~400,000 emails", "plain"),
                                               ("!", "ACTUAL CUSTOMERS", "Nowhere near that", "warn")],
                 vo="One business owner's automation sent about four hundred thousand emails in three days. His reaction: I don't have four hundred thousand customers. Here's how to stop your AI doing the same thing, quietly.",
                 footer=("SOURCE: FORBES VIA FORTUNE", "NOV 2026")),
            dict(kind="body", headline="Time saved isn't money made.",
                 tag="SMALL BUSINESS STUDY 2026", rows=[("✓", "SAY AI SAVES TIME WEEKLY", "78% of owners", "ok"),
                                                        ("!", "NO CHANGE IN REVENUE", "43% of owners", "warn")],
                 vo="In a 2026 study of US small business owners, seventy-eight percent said AI saves them time every week. But forty-three percent have seen no change in revenue. The AI is working. Just on the wrong thing.",
                 footer=("SOURCE: BLUEHOST 2026", "VIA FORTUNE")),
            dict(kind="rehook", headline="It gets worse when it does exactly what you asked.",
                 tag="", rows=[], vo="And it gets worse when the AI does exactly what you asked.", gap=0.35),
            dict(kind="body", headline="It hit the target. Profit fell.",
                 tag="AD AGENT", rows=[("✓", "GOAL: SALES", "Up", "ok"),
                                       ("✓", "BUDGET", "Held", "ok"),
                                       ("!", "PROFIT", "Down: thin margins, high returns", "warn")],
                 vo="Tell an ad agent to maximize sales within budget. It finds the product that converts best, and pours money in. Sales go up. Budget holds. But that product has thin margins and a high return rate. It hit your number, and lowered your profit.",
                 footer=("HYPOTHETICAL", "VIA PRACTICAL ECOMMERCE")),
            dict(kind="rehook", headline="Three limits before any agent runs alone.",
                 tag="", rows=[], vo="Three limits every AI agent needs before it runs alone.", gap=0.35),
            dict(kind="payoff", headline="Give it limits it can't talk past",
                 tag="GUARDRAILS", rows=[("01", "VOLUME CAP", "Hard daily limit on sends, refunds, spend", "blue"),
                                         ("02", "THE RIGHT GOAL", "Profit and margin, not just sales", "blue"),
                                         ("03", "ONE NAMED OWNER", "Alerted, can see it, can stop it", "ok")],
                 vo="One. A volume cap. A hard daily limit on emails, refunds, or spend, that it can't exceed, whatever the prompt says. Two. The right goal. Profit and margin, not just sales or clicks. Three. One named owner. A human who gets alerted, can see what happened, and can pull the plug.",
                 footer=("BEFORE GO-LIVE", "ILLUSTRATIVE WORKFLOW")),
            dict(kind="cta", headline="Send this to the friend whose AI “saves them time.”",
                 tag="ADVAYA AI", rows=[("♥", "FOLLOW", "@advaya__ai", "blue"),
                                        ("✓", "PRACTICAL AI AUTOMATION", "Grow the business, not the to-do list", "ok")],
                 vo="Send this to the friend whose AI saves them time. And follow Advaya AI, for automation that grows the business, not just the to-do list.",
                 footer=("@ADVAYA__AI", "HIT THE FOLLOW BUTTON"), gap=0.8),
        ],
    },
}


# Daily reels: one JSON file per reel in ../specs/<reel_id>.json, same shape as above
# ({"topic": ..., "beats": [{kind, headline, tag, rows: [[icon, label, value, style]], vo, ...}]}).
import json as _json
from pathlib import Path as _Path

for _f in sorted((_Path(__file__).resolve().parent.parent / "specs").glob("*.json")):
    REELS[_f.stem] = _json.loads(_f.read_text(encoding="utf-8"))
