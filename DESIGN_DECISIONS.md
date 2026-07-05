# Design Decisions

This document records the judgment calls behind the tool. It exists because the
*reasoning* is the point — the code is just the expression of it. Each decision
below is something I can defend in my own words.

## D1 — Scope limited to AR
AR has mature, well-understood analytical procedures (aging, recoverability,
concentration) and is heavily confirmed and sampled in practice. A narrow,
correct tool is more defensible and more finishable than a broad, shallow one.
**Tradeoff accepted:** less impressive surface area, in exchange for depth I can
fully stand behind.

## D2 — "Indicators, not conclusions"
Every flag is framed as a risk indicator requiring a human procedure, never as an
audit conclusion. This mirrors how analytical procedures actually work (TSA 315 /
520): they *direct attention*, they don't *decide*. It also avoids the worst
failure mode of automated audit tools — false confidence.

## D3 — Confidence tiers (High / Medium / Low)
Not all flags are equally meaningful, so treating them identically would be
misleading.
- **High** = objective, factual conditions (concentration is a fact; a
  post-period date is a fact; a related-party marker is a fact).
- **Medium** = indicators often innocent (round amounts and credit balances have
  legitimate causes).
- **Low** = pattern-based candidates needing confirmation (possible duplicates —
  repeat customers legitimately reorder identical amounts).
Confidence lets a reviewer prioritise instead of drowning in equal-weight flags.

## D4 — Round-dollar rule is *relative*, not absolute
First draft flagged any multiple of 50,000 and lit up most of the population —
useless. Legitimate invoices are often round (negotiated contracts, standard
pricing). Final rule: exact multiple of 10,000 **and** at/above the median
invoice amount. Round numbers are only suspicious *relative to a population that
is mostly not round*. This is the decision I'm most ready to discuss because it
shows I noticed a false-positive problem and fixed the logic, not just the code.

## D5 — Duplicate rule is deliberately low-confidence
Same-customer/same-amount within a short window is a common *innocent* pattern
(repeat orders). Requiring different invoice numbers reduces noise, but I still
label it "candidate for review," because concluding "duplicate/fraud" from a
pattern alone would overstep what the data supports.

## D6 — Data-anomaly check runs first
An invoice dated after period-end signals the listing itself may be unreliable
(TSA 500: reliability of information used as audit evidence). If the underlying
data is suspect, downstream flags mean less — so integrity is checked first and
called out prominently.

## D7 — Thresholds are parameters, not constants
90 days, 10%, 10,000, 3 days are engagement-level judgments tied to materiality
and context, not universal law. Hard-coding them would misrepresent how audit
works. They are exposed as adjustable inputs with defensible defaults.
- **90 days:** common past-due horizon where recoverability risk rises materially.
- **10%:** a conventional attention threshold for single-customer concentration.
- **10,000:** a round denomination meaningful at THB invoice scale; paired with
  the median test so it stays relative.
- **3 days:** tight enough that near-simultaneous identical invoices are worth a
  look, without sweeping in ordinary repeat orders.

## D8 — Standards mapping and its honest limits
Each flag cites the Thai standard (TSA/TFRS) with the international equivalent.
I verified the numbers against FAP/TFAC sources rather than relying on memory.
**Limit I acknowledge:** standards are periodically revised; the mapping reflects
the versions current at build time and should be re-checked before any real use.

## D9 — AI-assisted build, human-owned design
Implementation was done with Claude Code. I wrote the spec first, made every
logic and threshold decision, built module-by-module, committed each stage, and
validated against a known-answer test dataset. The AI accelerated the typing; the
audit reasoning, the false-positive fixes, and the scoping were mine.

## What I'd do next (known gaps)
- A data-cleaning / validation layer for messy real-world listings.
- Extend to AP and inventory with the same indicator-not-conclusion pattern.
- Sampling module (e.g. monetary-unit sampling) to select items for testing.
- Configurable materiality input driving the thresholds automatically.
