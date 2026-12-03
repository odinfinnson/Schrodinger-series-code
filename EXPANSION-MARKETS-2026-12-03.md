# Expansion Markets — Where the Hybrid Model Code Fits Today's Computing Industries

**Prepared:** 2026-12-03, for Alpha 2 Omega AI Systems planning.
**Scope:** practical uses and buyers for the Field in Code assets — a coded human–AI
hybrid model built on physics constructs: the Gate (measurement that meters the
uncertainty it removes), the Stationary Check (done = readings hold steady),
the Option Field (superposition-style option spread, entropy-accounted),
and the thermodynamics ledger in `thermo_hybrid.py` (work bits vs heat bits,
cost per bit of uncertainty removed, Landauer analogue TP-4).

**Honesty rule used throughout:** figures from named sources (IEA, Gartner,
DARPA, vendor disclosures) are labelled **[market fact]**. Figures from
commercial market-research firms (Mordor Intelligence, NextMSC, Polaris,
Kaiso, market.us) are **[analyst estimate]** — directionally useful, not
audited. Anything about *our* model's reach is labelled **[speculation]**
unless the code already does it.

**What we already have (verified on disk, 2026-12-03):** `schrodinger.py`,
`components.py`, `hybrid.py` (OptionSpread, Gate, StationaryCheck),
`certainty.py`, `thermo_hybrid.py`, `circuits.py` (Qiskit; superposition and
Deutsch–Jozsa run on real IBM hardware 2026-12-03, simulator-matched),
`schrodinger.cu` (CUDA twin, written; bench compile pending), full test
suites, FORMULAS.md Sets A (published physics) and B (our postulations,
each with the measurement that would prove or break it).

© 2026 Alpha 2 Omega AI Systems. All rights reserved.

---

## 1. AI data-centre energy and power management

**The scale of the problem [market fact].** The IEA puts global data-centre
electricity use at **485 TWh in 2025** (up 17% year over year; AI-focused
sites up ~50%), roughly **doubling to ~950 TWh by 2030** — about 3% of world
electricity demand. Gartner's split puts all data centres at **565 TWh in
2026**, with AI-optimized servers the fastest-growing segment. The binding
constraint is increasingly *power delivery, not chips*: grid projects take
5–15 years against 1–3 years to build a data centre, and more than
**2,500 GW** of projects sit stalled in connection queues worldwide.
Sources: https://www.nextmsc.com/industry-deep-dive/ai-data-centers-grid-interconnection-bottleneck ·
https://axis-intelligence.com/ai-data-center-energy-consumption-statistics/

**Who buys, and what exists [market fact / analyst estimate].** The software
layer that meters and manages this is DCIM and power monitoring. MarketsandMarkets
sizes DCIM at **$3.99B in 2026 growing to $8.42B by 2031** [analyst estimate].
Incumbents: Schneider Electric EcoStruxure IT, Vertiv Unify/Environet, Eaton
Brightlayer, ABB Ability, Sunbird Power IQ, Nlyte (Carrier). Buyers are
hyperscalers, colocation operators, telecoms, large enterprises — and
utilities facing interconnection queues.
Sources: https://infotechlead.com/data-center/top-dcim-platforms-in-2026-schneider-electric-vertiv-sunbird-and-nlyte-target-ai-data-center-growth-99874?amp=1 ·
https://www.bluenoseanalytics.com/blog/best-data-center-infrastructure-management-dcim-software/

**Where measurement/verification fits [market fact].** The industry's
energy claims are currently **self-reported and unverified**. Google's
widely cited figure — a median Gemini text prompt at **0.24 Wh** (Aug 2025)
— carries Google's own caveat that it "has not been verified by an
independent third party," and the same prompt measures 0.10 Wh or 0.24 Wh
depending on where the accounting boundary is drawn. A Microsoft-modelled
*Joule* (2026) study puts frontier inference at a 0.31 Wh median, and a
reasoning query at ~3.9 Wh. Boundary-honest accounting methodology is a
real, named gap.
Source: https://www.orbytlabs.ai/blog/how-much-does-one-ai-answer-cost

**Fit for our code:** Our ledger discipline is exactly boundary accounting:
`thermo_hybrid.py` separates work bits from heat bits and prices uncertainty
removed per decision (TP-2/TP-3/TP-4); the Gate construct is a metering
pattern — every consequential transition logs what it cost and what it
removed. Realistic near-term products: (a) an **energy-accounting
methodology + reference implementation** for AI workloads (joules per task,
with the boundary stated — the thing vendor numbers currently lack);
(b) educational content teaching data-centre energy physics from the
Schrödinger-to-Landauer line, where we already have working code and video
infrastructure. **[Speculation]** a Gate-style metering library adopted
inside a DCIM platform — that is a partnership outcome, not a product we
can sell off the shelf today.

**Buyer:** Utilities and colo operators buy metering/verification as a
**service** (audit engagements) long before they'd licence a library;
individual engineers and students buy it as a **course/content**. Shape:
service first, licence second, content as the funnel.

---

## 2. AI system verification, audit, and uncertainty quantification

**Market size and direction [analyst estimate].** NextMSC sizes the global
AI audit market at **$13.4B (2025) → $82.06B (2035)**, ~19.7% CAGR. The
EU-specific slice: EU AI Act compliance software **$0.92B (2025) →
$4.05B (2031)**, ~29% CAGR (Mordor Intelligence); EU AI audit-trail
software **$0.63B → $2.81B** over the same period. Treat the absolute
numbers as analyst estimates; the *direction and the regulatory driver*
are facts.
Sources: https://www.nextmsc.com/report/ai-audit-market-ic4960 ·
https://www.mordorintelligence.com/industry-reports/eu-ai-act-compliance-software-market

**Regulatory drivers [market fact].** The EU AI Act (Regulation (EU)
2024/1689) phases in with hard dates: general-purpose AI model obligations
applied **2 Aug 2025**; high-risk system requirements apply from
**2 Dec 2027** (Annex III) / **2 Aug 2028** (Annex I) under Regulation
(EU) 2026/1744; penalties reach **€35M or 7% of global turnover**. Logging,
technical documentation, conformity assessment, and post-market monitoring
are legal requirements, not best practice — and the Act applies to
providers outside the EU who place systems on the EU market. ISO/IEC 42001
and the NIST AI RMF are converging with it in enterprise procurement.
Named sellers today: IBM watsonx.governance, Credo AI, Holistic AI, Saidot.
Source: https://staging.mordorintelligence.com/industry-reports/eu-ai-audit-trail-software-market

**Uncertainty quantification [market fact — research state].** UQ for LLM
systems is an active, unsettled research field moving into production:
semantic entropy (published in *Nature*, 2024) detects confabulation by
entropy over meaning-clusters of sampled outputs; conformal prediction
gives distribution-free coverage guarantees and is being applied to
LLM-as-judge scoring; an ICML 2025 position paper argues UQ "needs
reassessment" for LLM agents specifically. Nobody owns a standard yet.
Source: https://zylos.ai/research/2026-04-18-llm-calibration-uncertainty-production-agents/

**Fit for our code:** This is the closest structural match to what we
built. The Gate **is** an audit-trail primitive: a decision event that
records the option spread before, the uncertainty removed (in bits), and
the outcome — `hybrid.py` already logs this shape on our own builds. The
Stationary Check is a post-market-monitoring pattern (re-measure finished
work; if it moved, it wasn't done). `certainty.py` tracks entropy trend
across a project — the same quantity UQ tools estimate per-output.
Realistic products: (a) a **Gate-log audit methodology** for small AI
teams — "every AI decision in your pipeline carries a meter reading" —
sold as a kit/course to the long tail of builders who cannot afford
Credo AI; (b) UQ teaching content grounded in working code.
**[Speculation]** enterprise conformity-assessment tooling — the
incumbents above are years ahead and funded; we do not compete there head-on.

**Buyer:** Small/medium AI builders and consultants buy the **kit +
course** (our existing $10-kit ladder shape); regulated enterprises buy
incumbent platforms, not us. Shape: productized package and DFY
audit-setup service at our ruled fix-it bands.

---

## 3. Quantum computing software, benchmarking, and education

**Ecosystem state [market fact].** Qiskit remains the most-used quantum
SDK: **56.8% active usage** in the Unitary Foundation's 2026 Open Source
Survey (1,800+ respondents; down from 69.1% in 2025 as PennyLane and
Classiq grow), and the IBM Quantum Platform leads cloud access at 54.9%.
IBM has committed **$10B+** to quantum over five years; Qiskit is used by
roughly 70% of quantum developers per IBM's statement in market reporting.
The quantum algorithm development software market is sized at
**$0.83B (2025) → $4.61B (2031)**, ~37% CAGR [analyst estimate].
Sources: https://quantumcomputingreport.com/unitary-foundation-releases-2026-quantum-open-source-survey-covering-sdk-adoption-hybrid-hpc-workflows-and-ai-tooling/?amp ·
https://www.giiresearch.com/report/moi2118955-quantum-algorithm-development-software-market.html

**Benchmarking — the open gap [market fact].** There is **no TOP500 for
quantum**: of 140 benchmark records in one public atlas, 101 are
vendor-reported. Polaris's market analysis names "lack of benchmarking"
as an explicit market restraint — no standard exists for comparing results
across platforms. The serious efforts are public-interest, not commercial:
**DARPA's Quantum Benchmarking Initiative** (Stage B, Nov 2025, named 11
companies for a year of deeper evaluation toward utility scale by 2033),
the **QED-C** application-oriented benchmark suite, Unitary Foundation's
**Metriq**, France's BACQ, and the Quantum Energy Initiative (resource
consumption of quantum tech — directly adjacent to our thermo ledger).
Sources: https://computeatlas.net/quantum/benchmarks ·
https://www.quantumbenchmarkzoo.org/content/business-info/other-benchmarking-initiative ·
https://www.polarismarketresearch.com/industry-analysis/quantum-computing-software-market

**Education market [market fact].** IBM's Qiskit Global Summer School 2026
ran free with lectures + labs; the IBM Certified Associate Developer exam
(~$200) is the one widely recognized credential; McKinsey-cited figures
put the quantum talent ratio at roughly **1 qualified candidate per 3
openings**. Publications and GitHub repositories outweigh certificates in
hiring. Education is a named growth segment (~17% CAGR [analyst estimate]).
Sources: https://www.ibm.com/quantum/blog/qiskit-summer-school-2026 ·
https://quantumcomputingcourses.com/certifications

**Fit for our code:** We are already *in* this section, not adjacent to
it: `circuits.py` ran superposition and Deutsch–Jozsa on real IBM
hardware (ibm_marrakesh, ibm_kingston, 2026-12-03) with simulator-matched
counts, logged under the agree/disagree rule — that is a small, honest
benchmarking practice with a paper trail. Products: (a) **lab-experiment
content** — the Schrödinger Series already teaches the physics; a Qiskit
lab track (run the same circuit on simulator and hardware, compare,
explain the gap) is a natural paid companion; (b) **[speculation]** a
small independent benchmark-log service in the Metriq spirit — viable as
reputation and content, not yet as a business.

**Buyer:** Learners and career-switchers buy **courses/labs**; the
ecosystem (IBM, Unitary Foundation) rewards open benchmark work with
visibility rather than fees. Shape: content + course first; licence
irrelevant here; reputation is the currency.

---

## 4. Thermodynamics of computation / the Landauer limit

**Who works on it [market fact].** Landauer's 1961 bound — erasing one bit
dissipates at least kT ln 2 ≈ **2.87 × 10⁻²¹ J** at room temperature — was
theory for five decades. Current workers: **Vaire Computing** (London)
taped out the first chip to achieve net energy recovery in a commercial
CMOS process in **March 2025** (22nm); superconducting AQFP circuits at
Yokohama National University have demonstrated dissipation **10,000–
100,000× below advanced CMOS**; the IEEE IRDS roadmap identifies
reversible computing as the only paradigm that can break the conventional
efficiency plateau projected for the late 2020s.
Source: https://datadeep.tech/reversible-computing/

**Commercial pull — honest read [market fact].** Weak but real, and very
early: total commercial investment in reversible computing is roughly
**$10M against tens of billions for quantum**, and there is no dedicated
US or EU federal program for it. This is a research frontier with first
commercial signals, not a market we can sell into at scale today. What
*is* commercially live is the adjacent demand from §1: every data-centre
operator now needs thermodynamic literacy — where the joules go, what the
floors are, which vendor claims violate accounting boundaries.

**Fit for our code:** `thermo_hybrid.py` TP-4 (`cost_per_bit`) is a
Landauer-analogue ledger implemented in working, tested code — almost
nobody teaching this material has that. The honest product is
**education and methodology**: lectures and labs that take a learner from
Landauer (1961) → Bennett's reversible construction → Vaire's 2025 silicon,
with our ledger as the hands-on accounting tool. **[Speculation]** any
direct licence to the reversible-computing startups — they are hardware
companies; our fit is their future workforce's training, not their stack.

**Buyer:** Students, engineers, and the technically curious buy
**content/courses**; research groups are a citation-and-collaboration
audience, not customers. Shape: content, with the code as the lab.

---

## 5. Simulation / GPU computing and digital twins for energy systems

**Market state [market fact / analyst estimate].** Digital twins are a
large, consolidating market (market.us: **$28.2B in 2025** [analyst
estimate]; Siemens–Altair, Synopsys–Ansys mergers). The slice that
matters here is newer and specific: **AI-infrastructure digital twins —
$5.56B (2025) → $92.73B (2035)** at ~32.5% CAGR [analyst estimate], led
by AI data-centre twins. In **March 2025 Schneider Electric and ETAP
unveiled the first digital twin simulating AI-factory power from grid to
chip**, built on NVIDIA Omniverse; NVIDIA's **Omniverse DSX Blueprint**
(Oct 2025) targets design and operation of gigawatt-scale AI factories,
with Siemens, Schneider, Dassault, and Vertiv integrating.
Sources: https://www.kaisoresearch.com/report-store/ai-infrastructure-digital-twins-market ·
https://www.giiresearch.com/report/moi2098560-digital-twin-gpu-market-share-analysis-industry.html

**Fit for our code:** Our physics core is simulation code, dual-written:
`schrodinger.py` (NumPy) with a CUDA twin `schrodinger.cu`, plus
stationary-state verification (`components.py` `is_stationary`) — the
pattern a twin needs (a model whose settled states are checked, not
assumed). David's trade background is the differentiator the platform
vendors lack at the teaching layer: grid-to-chip power is an electrician's
problem before it is a software one. Realistic products: (a) **teaching
twins** — small, inspectable energy-system simulations (a data-centre
hall's power chain as a stationary-state problem) sold as course labs;
(b) **[speculation]** simulation kernels licenced into twin platforms —
Omniverse-class ecosystems are partner-gated; not a near-term channel.

**Buyer:** Learners and working tradespeople/engineers buy **course +
lab kits**; platform vendors are not buyers at our scale. Shape: content
and kits, on the existing ladder.

---

## 6. Hard open questions this model touches — research frontier, not product claims

*Everything in this section is an open scientific question. Our model
gives us a disciplined way to teach and explore them; it does not solve
them, and nothing here should ever appear in sales copy as a claim.*

**The measurement problem.** Quantum mechanics predicts with the Born
rule (our A4) but does not say what a measurement physically *is* — where
the option spread becomes one outcome. Our Gate construct is deliberately
modelled on this: a decision event that converts a spread of live options
into one recorded outcome, and meters what the conversion removed. That
is an analogy with working code attached, useful for teaching the shape
of the problem — it is not a contribution to solving it.

**Decoherence vs. best explanation (Deutsch vs. Lloyd).** In the 1997
"Brain Tennis" exchange (Hotwired) that David recovered from his own
archive, Seth Lloyd's line is that decoherence explains why the quantum
world looks classical; David Deutsch's counter is that an explanation
must account for the structure of what is observed, not just suppress
the alternatives. Our boundary construct sits exactly on this seam: the
Gate names the point where a spread becomes a record, and the two
readings of that point — physical process vs. explanatory bookkeeping —
are the live dispute. We teach both, labelled.

**The energy cost of intelligence.** Landauer sets the floor for erasing
a bit at ~10⁻²¹ J; a median AI text prompt today costs ~0.24 Wh
(~10³ J) — some twenty orders of magnitude above any Landauer-style
floor for the information actually retained. Where in that gap does the
*necessary* cost of a thought live, and how much is engineering slack?
Nobody knows; it is arguably the defining efficiency question of the AI
build-out (§1 and §4 are its commercial shadows). Our thermo ledger is a
bookkeeping discipline for asking the question precisely on real work.

**Verification of AI reasoning.** LLM systems produce reasoning they
cannot themselves certify; the field's current tools — semantic entropy,
conformal coverage guarantees, streaming hallucination detection inside
reasoning chains — are 2024–2026 research, not settled practice (§2).
Our Stationary Check is the same instinct in miniature: don't trust the
claim of "done," re-measure and see if it holds. Whether hybrid
human–AI systems can be verified to a standard a regulator would accept
is open — and is the question our Gate-log discipline is built to
explore honestly.

**Fit for our code:** These four questions are the lecture series' spine
and the papers' (Paper I–III) honest frontier sections — they sell
*attention and trust*, which is what the content business runs on.
**Buyer:** Audiences, students, and eventually citation networks —
nobody buys an open question; they buy the clearest map of it.

---

## Summary — where the money actually is, in order

1. **Education/content (now):** quantum labs, thermo-of-computation
   lectures, data-centre energy physics — working code + video pipeline
   already exist; buyers are individuals on the existing kit ladder.
2. **Audit/verification methodology for small AI teams (near):** the
   Gate-log discipline productized as a package + DFY service, riding a
   regulation-driven market (EU AI Act dates are facts) that incumbents
   serve only at enterprise prices.
3. **Energy-accounting methodology (near):** boundary-honest joules-per-
   task accounting for AI workloads, sold as audits/services into the
   §1 problem; vendor numbers are unverified *by their own admission*.
4. **Licences and platform plays (later, speculative):** DCIM/twin
   integration and benchmark services — partnership outcomes to earn,
   not plans to bank on.
