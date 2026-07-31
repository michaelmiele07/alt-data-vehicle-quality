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
    body=ParagraphStyle("b", fontName="Helvetica", fontSize=9, leading=11.9,
                        textColor=HexColor(INK2), spaceAfter=4),
    foot=ParagraphStyle("f", fontName="Helvetica-Oblique", fontSize=7.5, leading=9.5,
                        textColor=HexColor(MUTED)),
    bull=ParagraphStyle("bl", fontName="Helvetica", fontSize=9, leading=11.7,
                        textColor=HexColor(INK2), spaceAfter=2.5,
                        leftIndent=12, bulletIndent=2),
)

def B(text):
    return Paragraph(text, S["bull"], bulletText="•")

doc = SimpleDocTemplate(f"{OUT}/vehicle_quality_signal_note.pdf", pagesize=letter,
                        leftMargin=0.85*inch, rightMargin=0.85*inch,
                        topMargin=0.7*inch, bottomMargin=0.65*inch)
story = [
    Paragraph("Complaint Velocity: NHTSA Safety Complaints as a Leading Quality Signal for Automakers", S["title"]),
    Paragraph("Alt-data research note &nbsp;·&nbsp; Michael Miele &nbsp;·&nbsp; July 31, 2026 &nbsp;·&nbsp; "
              "NHTSA ODI complaints through July 29, 2026; recalls through July 28, 2026", S["sub"]),
    HRFlowable(width="100%", thickness=0.7, color=HexColor(RULE), spaceAfter=8),

    Paragraph("Data and signal construction", S["h"]),
    Paragraph(
        "I parsed NHTSA's Office of Defects Investigation flat files and reduced 2.23M complaint records to "
        "<b>1.45M unique consumer vehicle complaints</b> (2000 to present). Construction choices:", S["body"]),
    B("Deduplicated the component-level rows that repeat a single complaint, and kept consumer-filed vehicle "
      "complaints only."),
    B("Dropped manufacturer early-warning filings and recall-investigation complaint types (EWR, RC, RP, DP). "
      "Those rise <i>after</i> a recall, so leaving them in would let the signal predict recalls that had already "
      "happened."),
    B("Rolled 19 makes up to their listed parent (Chevrolet, GMC, Buick and Cadillac under GM; Jeep, Ram, Dodge "
      "and Chrysler under Stellantis, and so on)."),
    B("Defined the signal as each parent's monthly <b>share</b> of all consumer complaints, z-scored against its own "
      "trailing 24 months. Using share rather than raw counts removes market-wide reporting drift such as growing "
      "app adoption. A separate file of 5,141 recall campaigns supplies the outcome variable."),

    Paragraph("Current board (Q2 2026) and the Mazda anomaly", S["h"]),
    Paragraph(
        "Mazda (MZDAY) is the standout at <b>z = +2.0</b>, ahead of Volvo Cars (EX90 electrical) and Toyota (MY2025 "
        "Sienna Hybrid). BMW, Stellantis and Ford screen quietest. At model level the Honda Prologue leads all "
        "MY2024-plus vehicles with 214 complaints in H1 2026.", S["body"]),
    Paragraph(
        "The Mazda spike traces to one component. Steering complaints ran about <b>3 per month from 2022 to 2025, "
        "then 20 to 34 per month from January to May 2026</b>, concentrated in the MY2024 CX-90. Mazda recalled "
        "43,752 vehicles for \"sticky steering\" in January 2024 (campaign 24V022) with a re-grease remedy. About 98% "
        "were repaired, yet the complaints kept coming, and NHTSA opened Recall Query <b>RQ26002</b> on January 26, "
        "2026 to test whether that remedy failed. As of late July, Mazda has still filed no 2026 recall on this "
        "issue, so a second and costlier hardware recall (steering racks rather than grease) across the MY2024-26 "
        "CX-90 and CX-70, plus a pending class action, is still on the table. One caveat: the surge starts the month "
        "the investigation made news, so some of it is publicity-driven. It peaked near 31 per month in spring, then "
        "eased to 9 in June and 11 in July, about three times the old baseline and close to the reversion threshold "
        "in my pre-registered check below.", S["body"]),

    Image(f"{OUT}/figure1.png", width=6.55*inch, height=6.55*inch*627/1549),
    Spacer(1, 3),

    Paragraph("How severe are the complaints? Volume, not carnage", S["h"]),
    Paragraph(
        "Not every complaint carries the same cost, so I weighted them with NHTSA's structured fields (crash, fire, "
        "injuries, deaths) instead of reading tone from the free text. The read on Mazda is a useful corrective:", S["body"]),
    B("Of the 152 CX-90 steering complaints in H1 2026, <b>5 involved a crash and 3 reported injuries, with no "
      "deaths</b>. Across all Mazda steering complaints on record, about 9% involved a crash; the 2026 batch runs "
      "lower, near 3%."),
    B("When I rebuild the board on <b>severity-weighted</b> share, Mazda holds near the top (z = 1.85). When I "
      "restrict it to <b>severe complaints only</b>, Mazda falls to z = 0.88 and Hyundai leads at 1.40."),
    B("Reading: the 2026 Mazda signal is a <b>volume and scope story, not an acute-injury one</b>. The exposure is "
      "the cost of recalling a large fleet after a failed remedy, rather than a wave of loss-of-control crashes. "
      "That is the right lens for sizing the financial hit below."),

    Paragraph("How early is the signal? A median of nine days", S["h"]),
    Paragraph(
        "For a leading indicator to be worth anything, it has to show up before the news does. Across 166,561 "
        "complaints tied to 2024-plus incidents, the median gap from the incident date to the record appearing in "
        "the public file is <b>9 days</b> (25th to 75th percentile: 1 to 46 days), and NHTSA publishes the same day "
        "it receives a filing. So a component problem becomes visible in this data weeks to months before it would "
        "surface on an earnings call. The chart below shows the smoothed share signal over time; Mazda climbs from a "
        "2025 trough through the spike line in early 2026 while its peers stay in their normal band.", S["body"]),

    Image(f"{OUT}/figure2.png", width=6.4*inch, height=6.4*inch*471/1108),
    Spacer(1, 3),

    Paragraph("Does the signal lead recalls? A marginal yes, reported honestly", S["h"]),
    Paragraph(
        "Across 2,384 parent-months (2012 to 2025, parents with a stable complaint base), a spike month (z of 2 or "
        "more, n = 217) was followed by a 100k-unit-plus recall within 90 days <b>62.2%</b> of the time, against a "
        "<b>54.0%</b> unconditional base rate. That is a 8.2-point lift with a within-parent permutation p-value of "
        "<b>0.10</b> (2,000 draws): directionally supportive, <b>not significant at 5%</b>, mostly because big "
        "manufacturers recall so often that the base rate is already high. The Mazda case points to the sharper "
        "version, component-level velocity conditioned on an open investigation, which I flag as the next build "
        "rather than claim as a result here.", S["body"]),

    KeepTogether([Paragraph("Is it material? Mazda has no earnings cushion", S["h"]),
    Paragraph(
        "Mazda earned <b>¥35.1B (about $235M) in FY-March-2026, down 69%</b>, against a roughly $4.2B market cap. A "
        "steering-rack recall across the MY2024-26 CX-90 and CX-70 (about 120-180K US vehicles) plausibly costs the "
        "same order of magnitude as that entire year's net income, and CX-90 US sales are already down about 40% "
        "year to date. Escalation of RQ26002 is an asymmetric negative for 7261.T (the US ADRs are too thin to trade). "
        "If complaints revert instead, little is lost, because the thesis is probabilistic and dated.", S["body"])]),

    KeepTogether([Paragraph("Limitations", S["h"]),
    Paragraph(
        "There is no sales denominator (complaints per vehicle sold is the right metric, but registration data is "
        "paywalled); publicity around a recall pulls in complaints; share normalization can be distorted by a mega-"
        "event at another make; several parents trade only as OTC ADRs. <b>Pre-registered check:</b> by the end of "
        "Q1 2027, either RQ26002 escalates to a hardware recall (signal validated) or Mazda steering complaints fall "
        "back below 8 per month (signal was publicity). I will report the outcome either way.", S["body"])]),

    Spacer(1, 2),
    HRFlowable(width="100%", thickness=0.7, color=HexColor(RULE), spaceBefore=2, spaceAfter=4),
    Paragraph("Pipeline (Python): parse the NHTSA flat files, dedupe and filter, map makes to parents, build the "
              "share z-score, add severity weighting and lead-time, validate against recalls, render this note. "
              "Code at github.com/michaelmiele07/alt-data-vehicle-quality. Sources: static.nhtsa.gov ODI downloads; "
              "NHTSA RQ26002 (opened 2026-01-26); recall 24V022; Mazda FY-March-2026 results. Not investment advice.",
              S["foot"]),
]
doc.build(story)
print("built", f"{OUT}/vehicle_quality_signal_note.pdf")
