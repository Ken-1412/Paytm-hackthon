from datetime import datetime, timezone
from io import BytesIO

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from .catalog import directory

pdfmetrics.registerFont(
    TTFont("Local", "node_modules/dejavu-fonts-ttf/ttf/DejaVuSans.ttf")
)


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%d %b %Y %H:%M UTC")


def export(c):
    buf = BytesIO()
    pdf = Canvas(buf, invariant=1)
    q = c["selected"]
    i = c["values"]["invoice"]

    def page(title, lines):
        pdf.setFillColorRGB(0.14, 0.2, 0.35)
        pdf.rect(0, 755, 600, 90, fill=1, stroke=0)
        pdf.setFillColorRGB(1, 0.83, 0.18)
        pdf.setFont("Local", 12)
        pdf.drawString(38, 813, "PASSPORT     /     DEMO ONLY — NO FUNDS SENT")
        pdf.setFillColorRGB(1, 1, 1)
        pdf.setFont("Local", 20)
        pdf.drawString(38, 778, title)
        pdf.setFillColorRGB(0.14, 0.2, 0.35)
        gap = min(32, 660 / len(lines))
        for j, line in enumerate(lines):
            pdf.setFont(
                "Local",
                min(
                    12,
                    gap * 0.72,
                    510 / max(0.01, pdfmetrics.stringWidth(line, "Local", 1)),
                ),
            )
            pdf.drawString(38, 718 - gap * j, line)
        pdf.setFont("Local", 10)
        pdf.drawString(38, 30, "SAMPLE    /    DEMO ONLY — NO FUNDS SENT")
        pdf.showPage()

    page(
        "Submitted for simulated review",
        [
            "Case   " + c["id"],
            "Review   " + c["packetId"],
            directory[c["institutionId"]][0],
            i["name"]
            + "   /   "
            + i["term"]
            + "   /   "
            + c["payerRole"]
            + "   /   "
            + c["funding"]
            + " funded",
            "Recipient   ****" + i["recipient"][-4:],
            "Reference   " + i["reference"],
            f"Tuition €{i['tuition'] / 100:.2f} + semester contribution €{i['contribution'] / 100:.2f}",
            f"Credit €{i['total'] / 100:.2f}   /   Due {utc(i['due'])}",
            q["bank"] + " Demo Bank   /   Mock authorised dealer",
            f"₹95 + ₹{q['markup'] / 100:.2f} markup per euro   /   Principal ₹{q['principal'] / 100:.2f}",
            f"Service ₹{q['fee']} + handling ₹{q['handling']}",
            f"Subtotal ₹{q['subtotal'] / 100:.2f} before tax, TCS and unmodelled charges",
            f"Maximum credit time {q['hours']} h. Campus posting can take longer.",
            "Issued   " + utc(q["issued"]),
            "Expires   " + utc(q["expires"]),
        ],
    )
    evidence = []
    for slot, d in c["documents"].items():
        for n in sorted({a["page"] for a in d["fields"]}):
            lines = [
                a["excerpt"]
                if a["field"] != "recipient"
                else "Empfängerkennung ****" + i["recipient"][-4:]
                for a in d["fields"]
                if a["page"] == n and a["field"] != "other"
            ]
            evidence.append(
                f"{slot} v{d['revision']} • page {n} • SHA-256 prefix {d['hash'][:16]}"
            )
            evidence.extend(
                "   /   ".join(lines[j : j + 3]) for j in range(0, len(lines), 3)
            )
    page(
        "Evidence and decisions",
        [
            "Directory v1   /   rules v1   /   tfidf-v1   /   C01–C07 clear at submission",
            *evidence,
            "Earlier findings resolved   "
            + (
                ", ".join(
                    sorted({f["code"] for h in c["history"] for f in h["findings"]})
                )
                or "none"
            ),
            "Latest events · demo clock (UTC)",
            *[
                e["at"][:19]
                + "   r"
                + str(e["revision"])
                + "   "
                + e["event"]
                + " "
                + e["codes"]
                for e in c["events"][-18:]
            ],
            "Outstanding partner decisions include identity, eligibility, compliance and final charges.",
        ],
    )
    pdf.save()
    return buf.getvalue()
