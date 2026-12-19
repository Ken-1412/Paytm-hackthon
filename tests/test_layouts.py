"""Independent synthetic layout checks through inference and reconciliation."""

import time
from datetime import datetime, timezone
from pathlib import Path

from api import main, model, rules


def test_normalized_layouts_and_contradictions():
    correct = count = unsafe = abstentions = 0
    for sample in (1, 4):
        uni = "ALP" if sample == 1 else "NEK"
        documents = {
            slot: Path(f"fixtures/{sample}/{slot}.txt").read_text(encoding="utf8")
            for slot in ("offer", "invoice", "loan")
        }
        expected = {
            "name": "Aanya Rao",
            "id": "03124567",
            "institution": uni,
            "term": "27S",
            "tuition": 590000,
            "contribution": 10000,
            "total": 600000,
            "recipient": "ALP-DEMO-4412" if sample == 1 else "NEK-DEMO-8821",
            "reference": "03124567 Aanya Rao 27S"
            if sample == 1
            else "27S 03124567 Rao, Aanya",
            "due": datetime(2027, 3, 15, 17, tzinfo=timezone.utc).timestamp(),
            "lender": "Demo Education Finance",
            "sanction": "LOAN-DEMO-72",
        }
        for separator in ("\t", " – ", ":\n", "  ", " = ", " — "):
            docs = {}
            for slot, data in documents.items():
                data = data.replace("15 March 2027", "15. März 2027").replace(
                    ": ", separator
                )
                docs[slot] = model.infer(main.models, data.split("\f"))
            case = dict(
                institutionId=uni, origin=time.time(), funding="loan", documents=docs
            )
            rules.analyze(case)
            assert case["state"] == "READY", (separator, case["findings"])
            for slot, doc in docs.items():
                abstentions += sum(row["field"] == "?" for row in doc["fields"])
                for field in model.required[slot].split():
                    count += 1
                    correct += case["values"][slot].get(field) == expected[field]
            for field, wrong in [
                ("Recipient code", "XXX-DEMO-4412"),
                ("Total due", "EUR 6,001.00"),
                ("Student ID", "03124568"),
                ("Reference", "INVALID"),
            ]:
                changed = documents["invoice"] + "\n" + field + separator + wrong
                docs["invoice"] = model.infer(main.models, changed.split("\f"))
                rules.analyze(case)
                unsafe += case["state"] == "READY"
    print(
        f"Normalized {correct}/{count}, abstentions {abstentions}, unsafe passes {unsafe}/48"
    )
    assert correct == count and not unsafe
