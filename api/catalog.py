import time
from datetime import datetime, timedelta, timezone
from typing import Literal

Institution = Literal["ALP", "NEK"]
Slot = Literal["offer", "invoice", "loan"]
directory = {
    "ALP": ("Alpine Demo University", "ALP-DEMO-4412", "{id} {name} {term}"),
    "NEK": ("Neckar Demo University", "NEK-DEMO-8821", "{term} {id} {last}, {first}"),
}
samples = [
    "Wrong reference",
    "Corrected invoice",
    "Different recipient",
    "Missing evidence",
    "Second university",
    "Ambiguous amount",
]
routes = [("Cedar", 20, 500, 100, 72), ("Kite", 10, 1500, 200, 24)]


def now(origin):
    return datetime(2027, 3, 1, 4, 30, tzinfo=timezone.utc) + timedelta(
        seconds=time.time() - origin
    )


def generate():
    from pathlib import Path

    from reportlab.pdfgen.canvas import Canvas

    for i in range(6):
        uni = "NEK" if i == 4 else "ALP"
        ref = "27S 03124567 Rao, Aanya" if i in (0, 4) else "03124567 Aanya Rao 27S"
        recipient = directory[uni][1] if i != 2 else "ALP-DEMO-4413"
        shared = f"Student ID: 03124567\nInstitution: {uni}\nTerm: 27S"
        invoice = f"Gebührenbescheid\nMatrikelnummer: 03124567\nName: Aanya Rao\nInstitution: {uni}\nSemester: 27S\nStudiengebühr: EUR 5.900,00\nSemesterbeitrag: EUR 100,00\nGesamtbetrag: EUR 6.000,00\n"
        if i == 5:
            invoice += "Total due: EUR 6,100.00\n"
        for slot, body in dict(
            offer=f"Admission offer\nName: Aanya Rao\n{shared}\nTuition: EUR 5,900.00",
            invoice=invoice
            + f"Due date: 15 March 2027\fEmpfängerkennung: {recipient}\nVerwendungszweck: {ref}",
            loan=f"Loan sanction\n{shared}\nLender: Demo Education Finance\nSanction code: LOAN-DEMO-72",
        ).items():
            path = Path("fixtures") / str(i) / slot
            path.parent.mkdir(exist_ok=True, parents=True)
            pages = [
                "SAMPLE   /   " + directory[uni][0] + "\n" + s for s in body.split("\f")
            ]
            path.with_suffix(".txt").write_bytes("\f".join(pages).encode())
            pdf = Canvas(str(path) + ".pdf", invariant=1)
            for page in pages:
                for j, line in enumerate(page.splitlines()):
                    pdf.setFont("Helvetica-Bold" if j < 2 else "Helvetica", 15)
                    pdf.drawString(52, 770 - j * 34, line)
                pdf.showPage()
            pdf.save()


if __name__ == "__main__":
    generate()
