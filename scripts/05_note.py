"""Render the 1-1.5 page research note PDF."""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                HRFlowable, KeepTogether)

OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")
INK, INK2, MUTED, RULE = "#0b0b0b", "#3d3c39", "#6b6a66", "#c3c2b7"

S = dict(
    title=ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=15, leading=18,
                         textColor=HexColor(INK), spaceAfter=2),
    sub=ParagraphStyle("s", fontName="Helvetica", fontSize=8.5, leading=11,
                       textColor=HexColor(MUTED), spaceAfter=8),
    h=ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10, leading=13,
                     textColor=HexColor(INK), spaceBefore=9, spaceAfter=3),
    body=ParagraphStyle("b", fontName="Helvetica", fontSize=9, leading=12.3,
                        textColor=HexColor(INK2), spaceAfter=5),
    foot=ParagraphStyle("f", fontName="Helvetica-Oblique", fontSize=7.5, leading=9.5,
                        textColor=HexColor(MUTED)),
)

doc = SimpleDocTemplate(f"{OUT}/vehicle_quality_signal_note.pdf", pagesize=letter,
                        leftMargin=0.85*inch, rightMargin=0.85*inch,
                        topMargin=0.7*inch, bottomMargin=0.65*inch)
story = [
    Paragraph("Complaint Velocity: NHTSA Safety Complaints as a Leading Quality Signal for Automakers", S["title"]),
    Paragraph("Alt-data research note &nbsp;·&nbsp; Michael Miele &nbsp;·&nbsp; July 17, 2026 &nbsp;·&nbsp; "
              "NHTSA ODI complaints through July 16, 2026; recalls through July 14, 2026", S["sub"]),
    HRFlowable(width="100%", thickness=0.7, color=HexColor(RULE), spaceAfter=8),

    Paragraph("Data and signal construction", S["h"]),
    Paragraph(
        "I parsed NHTSA's Office of Defects Investigation flat files: 2.23M complaint records reduced to "
        "<b>1.45M unique consumer vehicle complaints</b> (2000–present) after deduplicating component-level rows and "
        "excluding manufacturer early-warning filings and recall-investigation complaints (types EWR/RC/RP/DP), which "
        "spike mechanically <i>after</i> recalls and would contaminate a leading-indicator claim. Makes were mapped to "
        "19 listed parents (TESLA→TSLA, CHEVROLET/GMC/BUICK/CADILLAC→GM, JEEP/RAM/DODGE/CHRYSLER→STLA, …). The signal "
        "is each parent's monthly <b>share</b> of all consumer complaints — share, not raw count, to normalize out "
        "market-wide reporting drift such as NHTSA mobile-app adoption — z-scored against the parent's trailing "
        "24-month baseline. A parallel file of 5,141 recall campaigns (2010–present, deduplicated by campaign number) "
        "provides the outcome variable.", S["body"]),

    Paragraph("Current board (Q2 2026) and the Mazda anomaly", S["h"]),
    Paragraph(
        "Mazda (MZDAY) is the standout at <b>z = +2.0</b>, followed by Volvo Cars (EX90 electrical complaints) and "
        "Toyota (MY2025 Sienna Hybrid). BMW, Stellantis, and Ford screen quietest. At model level, the Honda Prologue "
        "leads all MY2024+ vehicles with 214 complaints in H1 2026. The Mazda spike decomposes cleanly: <b>steering "
        "complaints ran ~3/month in 2022–2025, then 20–34/month in Jan–May 2026</b>, concentrated in the MY2024 CX-90. "
        "Mazda recalled 43,752 vehicles for \"sticky steering\" in Jan 2024 (24V022) with a re-grease remedy; with 98% "
        "of vehicles repaired, complaints kept coming, and NHTSA opened Recall Query <b>RQ26002</b> on Jan 26, 2026 to "
        "probe whether the remedy failed. Mazda has filed <b>no recall campaign at all in 2026</b>, so the exposure — "
        "a second, costlier hardware recall (steering racks, not grease) across MY2024–26 CX-90/CX-70 plus a pending "
        "class action — remains open. Honest caveat: the surge begins the month the investigation made news, so part "
        "of it is publicity-driven reporting; it has decayed from May's 31 to 11 in June (~13/month July pace), which "
        "is still 3–5× baseline. The monitorable question is whether it settles back to baseline (remedy adequate) or "
        "plateaus elevated (re-recall risk).", S["body"]),

    Image(f"{OUT}/figure1.png", width=6.8*inch, height=6.8*inch*627/1549),
    Spacer(1, 4),

    Paragraph("Does the signal lead recalls? A marginal yes — reported honestly", S["h"]),
    Paragraph(
        "Across 2,384 parent-months (2012–2025, parents with a stable complaint base), a spike month (z ≥ 2, n = 217) "
        "was followed by a ≥100k-unit recall within 90 days <b>62.2%</b> of the time versus a <b>54.0%</b> "
        "unconditional base rate — a +8.2pp lift with a within-parent permutation p-value of <b>0.10</b> (2,000 "
        "draws). That is directionally supportive but <b>not significant at the 5% level</b>, largely because big "
        "manufacturers recall so often that the base rate is already high. The Mazda case suggests the sharper tool is "
        "component-level velocity conditioned on an open investigation, which I flag as the next iteration rather "
        "than claim as a result.", S["body"]),

    KeepTogether([Paragraph("Is it material? Yes — Mazda has no earnings cushion", S["h"]),
    Paragraph(
        "Mazda earned <b>¥35.1B (≈$235M) in FY-March-2026, down 69%</b>, against a ~$4.2B market cap. A steering-rack "
        "recall across MY2024–26 CX-90/CX-70 (~120–180K US vehicles) plausibly costs the same order of magnitude as "
        "that entire year's net income, and CX-90 US sales are already down ~40% YTD — so escalation of RQ26002 is an "
        "asymmetric negative for 7261.T (the US ADRs are too thin to be the trade). If complaints revert instead, "
        "little is lost: the thesis is probabilistic and dated.", S["body"])]),

    KeepTogether([Paragraph("Limitations", S["h"]),
    Paragraph(
        "No sales denominator (complaints-per-vehicle-sold is the right metric; registration data is paywalled); "
        "publicity bias around recall news; share normalization can be distorted by mega-events at other makes; "
        "several parents trade only as OTC ADRs. <b>Pre-registered check:</b> by end of Q1 2027, either RQ26002 "
        "escalates to a hardware recall (signal validated) or Mazda steering complaints revert to &lt;8/month "
        "(signal was publicity). I will report the outcome either way.", S["body"])]),

    Spacer(1, 2),
    HRFlowable(width="100%", thickness=0.7, color=HexColor(RULE), spaceBefore=2, spaceAfter=4),
    Paragraph("Pipeline: NHTSA ODI flat files (FLAT_CMPL, FLAT_RCL_POST_2010) → dedup/filter → parent-ticker map → "
              "share z-score → permutation validation → this note. Code: alt-data-vehicle-quality (Python, ~250 LOC). "
              "Sources: static.nhtsa.gov ODI downloads; NHTSA RQ26002 (opened 2026-01-26); recall 24V022. "
              "Not investment advice.", S["foot"]),
]
doc.build(story)
print("built", f"{OUT}/vehicle_quality_signal_note.pdf")
