# Offer review: Missed Call Manager (Advaya AI)

Date: 27 Nov 2026. Method: the Offers lens (problem list → solutions → stack → value equation).
Inputs: `Missed-Call-Manager-Brochure.pdf` (call it **India brochure**: $300 setup + $249/mo, usage on the clinic's card)
and `Advaya AI — Missed Call Manager (US & International Dental Offer).pdf` (call it **US offer**: Plan A $999/mo all-inclusive, Plan B $125 per new-patient booking).
No buyer panel has been run yet, so objections below are reasoned, not measured.

---

## 1. Verdict in one paragraph

The margins are excellent on paper (Plan A ≈ 90% gross, the India plan ≈ 100% gross on your fee). The problems are elsewhere:
the two documents **contradict each other on who pays the provider bills and who owns the accounts**, Plan A calls itself
"Unlimited" but is capped at 400 calls, the guarantee and Plan B's billing trigger are ambiguous enough to cause disputes, and
**the US offer sells a stack that is not ready for US dental clinics**: Make.com will not sign a HIPAA BAA, Vapi's HIPAA mode
costs $2,000/month, the agent books into Google Calendar rather than the practice management software US offices schedule in,
and only about a third of US adults use WhatsApp. Fix those before selling in the US; the India offer is coherent and can be sold now.

---

## 2. Contradictions between the two documents

| # | India brochure says | US offer says | Why it matters |
|---|---|---|---|
| 1 | Provider accounts are created **on the clinic's card**; "you own the accounts"; "no mark-up". | "You never have to manage separate subscriptions or international API billing cards. Advaya AI builds, hosts and monitors your complete stack"; usage "100% included". | Opposite billing models. Fine if they are for different markets, but neither document says so. A prospect who sees both will ask why. |
| 2 | Client owns the accounts, so owns the number and data. | Advaya hosts everything **and** "you retain full ownership of your clinic number, calendar and patient records". | If the Twilio number sits in your Twilio account, the clinic does not own it. Either put each clinic in its own Twilio sub-account registered to the clinic, with a written number-transfer clause, or drop the ownership claim for the number. |
| 3 | "That's all you ever pay us. No commission on calls or messages." | Plan B: $125 per booked new patient (a commission). | Direct contradiction if the same audience reads both. |
| 4 | $300 setup, $249/mo. | $1,499 / $1,500 setup, $999/mo. | 4× the price for the same product. Defensible by market (US clinics have higher patient value and you carry usage + compliance), but the documents must be clearly labelled by market. "US & **International**" overlaps India. |
| 5 | — | Plan A setup **$1,499**, Plan B setup **$1,500**. | A $1 difference looks like a typo. Pick one number. |

## 3. Problems inside the US offer

1. **"Unlimited" with a cap.** Plan A is named *Unlimited Growth Partner* but includes usage "up to 400 missed calls/month". Calling a capped plan unlimited is a consumer-protection risk and invites arguments. Rename it, or keep the cap and state the overage (e.g. "+$X per extra 100 missed calls").
2. **The guarantee is open-ended and partly outside your control.** "If we do not book at least 10 appointments in your first 30 days, Month 2 is free until we do." Bookings depend on how many calls the clinic misses and who those callers are. "Free until we do" has no end date. It also does not say whether reschedules count, while Plan B counts only new patients.
3. **Plan B's billable event is not verifiable.** The system only knows whether a phone number is in the Contacts sheet. An existing patient calling from a new number would be billed as "new". Also undefined: cancelled bookings, no-shows, and whether the $1,250 prepaid pack is refundable ("pause or reload anytime" implies it might be). Expect disputes.
4. **Setup is effectively free in Plan B.** The $1,500 is "waived with a prepaid 10-booking pack", and that pack is just pre-paid booking fees. You do 5 days of setup work for nothing unless bookings follow.
5. **Unsourced statistics.** "Miss 25–35% of calls", "over 80% of voicemail callers call the next clinic", "$1,500 to $10,000+": no sources. In US advertising, claims need substantiation. Cite a source for each or remove it.
6. **"Zero-hallucination guardrails" is an absolute claim** no LLM product can guarantee. Use "strict guardrails: replies only from your approved clinic info".
7. **"Live in 5 business days" is optimistic** for a new US client: Meta business verification and WhatsApp template approval, or US A2P 10DLC registration for SMS, can each take days to weeks.

## 4. US readiness blockers (product, not pricing)

| Blocker | Evidence | What to do |
|---|---|---|
| **HIPAA.** Names, phone numbers, appointment times and reasons are patient health information. Every vendor touching them needs a BAA. | Make.com does not offer a BAA (Make security page lists no HIPAA; multiple 2025–26 reviews confirm). Vapi's HIPAA add-on is **$2,000/month** (vapi.ai/pricing). The calendar is a consumer Gmail account (no BAA). Twilio BAAs are limited to certain plans (check). | Move automation to self-hosted n8n on a host that signs a BAA; pick a voice provider with a cheaper HIPAA tier or amortise Vapi HIPAA over several clinics; use Google Workspace with a BAA. Until then, do not market to US clinics as "safe". |
| **WhatsApp reach.** | Pew Research (2025): about a third of US adults use WhatsApp. | Add SMS for US clinics (the system started as SMS), which needs A2P 10DLC registration. |
| **Scheduling system.** US practices schedule in practice-management software (Dentrix, Open Dental, Eaglesoft etc.), not Google Calendar. | Booking into a separate Google Calendar means staff re-enter it, and "zero double-bookings" is no longer true across the two systems. | Integrate with the PMS (or a sync tool), or position the AI as "holds the slot and alerts staff to confirm". |
| **TCPA.** AI-voice outbound calls count as "artificial voice" calls in the US and need prior consent. | FCC ruling, Feb 2024 (verify with counsel). | The "Call me now" tap is the consent: log it per call. Not legal advice. |

## 5. Margins

Usage estimates use the costs researched on 25 Nov 2026 (Twilio, Vapi, Make, Azure, Meta) and the post-trim credit use measured on 26 Nov 2026 (≈21 credits per missed call, ≈28 per reply). US calling is cheaper than India calling (Twilio US outbound $0.014/min vs $0.0496/min to Indian mobiles).

**Plan A ($999/mo), at the 400 missed-call cap, 40% callbacks of 2 min**

| Item | ≈ per month |
|---|---|
| Vapi voice (≈320 min × $0.085) | $27 |
| Twilio calls (inbound + US outbound) + number | $9 |
| Twilio WhatsApp fees (≈1,700 messages) + Meta templates | $10 |
| Make.com (≈28k credits) | $29–45 |
| Azure OpenAI | $2 |
| **Usage total** | **≈ $80–95** |
| **Gross margin before your time** | **≈ $905–920 (≈ 90%)** |
| If the clinic needs Vapi HIPAA ($2,000/mo, one account) | negative until ≥3 clinics share it |
| If SMS replaces WhatsApp (≈1,700 segments + 10DLC fees) | add ≈ $15–30 |

**Plan B ($125 per new-patient booking)**

- Same usage at 100 missed calls a week ≈ $80–90/mo. One booking a month covers it; 8 bookings equal Plan A's revenue ($1,000).
- Margin per booking is high (≈ $115+ once volume is normal), but **revenue depends on the clinic's patient mix**, which you do not control, and your setup labour is unpaid.
- **Adverse selection:** clinics expecting more than 8 new patients a month will pick Plan A; Plan B attracts the low-volume clinics.

**India plan ($249/mo + client pays ≈ $95 usage)**

- Your fee is ≈ 100% gross margin (usage is on the client's card). No usage risk to you.
- The client's all-in cost (≈ $344 / ₹31,900 a month) is above one receptionist's salary in Mumbai or Bangalore (≈ ₹18–20k). Sell it on recovered patients and after-hours cover, not as a staff replacement. The WhatsApp-only version (≈ $299 all-in) is easier to justify.

**Price-per-value check (US):** Plan A pays for itself if it recovers about 2 new patients a month **if** a new patient is worth ≈ $500+ to the clinic. That patient value is an assumption to confirm with real clinics, not a sourced figure.

---

## 6. Problem list (buyer's words, US dental owner)

Before buying
1. "Do my patients even use WhatsApp?"
2. "Is this HIPAA compliant? Will you sign a BAA?"
3. "I don't know how many calls we actually miss."
4. "$999 a month, and what if it books nothing?"
5. "Will it work with Dentrix / Open Dental / our scheduler?"
6. "Do I have to change my phone number or system?"
7. "Who owns the number and data if I leave?"
8. "Am I locked into a contract?"

During
9. "Setup will eat my front desk's time."
10. "The AI might say something wrong to a patient."
11. "A robot voice calling patients will annoy them."
12. "It can't answer insurance questions."
13. "It might double-book a hygienist slot that's only in our PMS."

After
14. "How do I prove it paid for itself?"
15. "AI bookings might no-show."
16. "Billing fights over what counts as a new patient." (Plan B)
17. "What happens when it breaks at 7pm on Friday?"
18. "Texting and calling patients could get us in TCPA trouble."

## 7. Solutions scored (value to buyer 1–5 / cost to deliver 1–5)

| Problem | Solution | Value | Cost | Keep? |
|---|---|---|---|---|
| 3, 4 | **Free missed-call audit**: forward the clinic's line through your Twilio number for 7–14 days and report missed calls by hour (you already have the forwarding flow) | 5 | 1 | ✅ bonus |
| 14 | **Monthly recovered-revenue report** built from the Events sheet (bookings, callbacks, after-hours share) | 5 | 1 | ✅ bonus |
| 1 | SMS for US, WhatsApp elsewhere | 5 | 2 | ✅ core (US) |
| 2 | HIPAA-ready stack + signed BAA | 5 | 4 | ✅ required before US launch |
| 5, 13 | PMS integration, or "hold slot + staff confirms" mode | 5 | 4 | ✅ (start with hold + confirm) |
| 7 | Number in the clinic's own sub-account + written transfer clause | 4 | 1 | ✅ |
| 8 | Month-to-month after month 3 | 4 | 1 | ✅ |
| 9 | 30-minute onboarding call, you do the rest | 4 | 2 | ✅ (already in setup) |
| 10, 11 | Guardrails + escalation emails + human-sounding voice | 4 | 1 | ✅ (already built) |
| 15 | WhatsApp/SMS reminder 24h before the visit | 4 | 1 | ✅ bonus (cheap to add) |
| 16 | Define billable event: booking that **attends**, new to the PMS | 4 | 2 | ✅ (if Plan B kept) |
| 17 | Error alerts already email staff; add a stated response time | 3 | 2 | ✅ |
| 12 | Insurance FAQ from the clinic's list, hand-off for specifics | 3 | 1 | ✅ |
| 18 | Log the "Call me now" consent per call | 3 | 1 | ✅ |

## 8. The recommended stack

**Name:** *The 10-Patient Recovery Launch* (offer), product stays *Missed Call Manager*.

**Core (outcome first):** every missed call gets a text reply in seconds and is booked, answered or called back, day and night, with your front desk confirming slots in your own scheduling system.

**Bonuses (each kills one objection):**
1. **Missed-call audit before you sign** (kills "I don't know how many we miss", "what if it books nothing"). Costs you a Twilio number and ≈ $5 of minutes.
2. **Monthly recovered-revenue report** (kills "how do I prove it paid off"). Built from data you already log.
3. **24-hour appointment reminders** (kills "AI bookings no-show"). A few cents per message.

**Guarantee (controllable, capped):** "If the system does not reply to at least 95% of missed calls within 60 seconds in your first month, your second month is free." You control this metric, so the claim rate is near zero. If you also want a results guarantee: "At least 10 bookings in the first 60 days **when the audit shows 100+ missed calls a month**, or one month free (once)." Cost if triggered: one month of revenue (≈ $999) plus ≈ $90 usage.

**Urgency:** the 30-day case-study cohort only if it is real: state the actual number of spots and the end date.

**Pricing simplification:** keep Plan A (rename it, keep the cap with a stated overage). Either drop Plan B, or fix it: bill per new patient **who attends**, define "new" as "not in your PMS", make the prepaid pack refundable within 90 days, and charge a reduced setup (e.g. $500) instead of waiving it.

## 9. Value equation (US offer, 1–10)

| Element | Before | After | What moves it |
|---|---|---|---|
| Dream outcome | 8 | 8 | Already strong: booked patients from missed calls |
| Perceived likelihood | 4 | 7 | Missed-call audit, monthly report, HIPAA/BAA, SMS for US, sourced claims |
| Time to result | 6 | 7 | Realistic go-live (5 days for the build, registrations stated separately) |
| Effort and sacrifice | 6 | 7 | PMS confirm flow, month-to-month, number ownership in writing |

Likelihood is the weakest element today: a US buyer who asks "is it HIPAA compliant?" or "do my patients use WhatsApp?" gets no good answer.

## 10. Re-test

Not run: there is no buyer panel yet (`founder/panel/` is empty). Next steps:
`/founder-consumer --quick` on US dental owners with this stack, then `/founder-cfo` to model Plan A with HIPAA costs and the guarantee claim rate.
