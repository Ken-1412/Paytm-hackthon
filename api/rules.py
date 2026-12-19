import re
import unicodedata
import uuid
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from .catalog import directory, now, routes
from .model import required


def deadline(value):
    # Parse English and German dates independently of the host's locale.
    months = "january february march april may june july august september october november december".split()
    german = "januar februar märz april mai juni juli august september oktober november dezember".split()
    names = {m: i for group in (months, german) for i, m in enumerate(group, 1)}
    named = re.fullmatch(r"(\d{1,2})\.? ([^ ]+) (\d{4})", value.casefold())
    if named:
        day, month, year = named.groups()
        dt = datetime(int(year), names.get(month, 0), int(day))
    elif re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{4}", value):
        dt = datetime.strptime(value, "%d.%m.%Y")
    elif re.fullmatch(r"\d{4}-\d\d-\d\d", value):
        dt = datetime.fromisoformat(value)
    else:
        raise ValueError()
    return dt.replace(hour=18, tzinfo=ZoneInfo("Europe/Berlin")).timestamp()


def money(x):
    s = re.sub(r"^(EUR|€)\s*", "", x)
    if re.fullmatch(r"-?(?:\d+|\d{1,3}(?:,\d{3})+)\.\d\d", s):
        s = s.replace(",", "")
    elif re.fullmatch(r"-?(?:\d+|\d{1,3}(?:\.\d{3})+),\d\d", s):
        s = s.replace(".", "").replace(",", ".")
    elif not re.fullmatch(r"-?\d+", s):
        raise ValueError()
    if len(s) > 12:
        raise ValueError()
    return int(Decimal(s) * 100)


def analyze(c):
    findings = []

    def flag(code, reason, slot="invoice", block=True):
        findings.append(dict(code=code, reason=reason, slot=slot, block=block))

    uni = c["institutionId"]
    _, recipient, pattern = directory[uni]
    values = {}
    for slot in ["offer", "invoice"] + (["loan"] if c["funding"] == "loan" else []):
        d = c["documents"].get(slot)
        vals = values[slot] = {}
        if not d or d["kind"] != slot:
            flag("C01", "Add a readable " + slot + " document.", slot, False)
            continue
        for span in d["fields"]:
            k = span["field"]
            x = " ".join(span["raw"].split())
            if k == "other":
                continue
            try:
                if not x or k == "?":
                    raise ValueError()
                if k in ("tuition", "contribution", "total"):
                    if not x.startswith(("EUR", "€")):
                        if re.match(r"[A-Z]{3}|[$£]", x):
                            flag(
                                "C03",
                                "Only EUR is supported. Verify the currency.",
                                slot,
                            )
                        raise ValueError()
                    x = money(x)
                    if x < 0 or (k == "total" and not x):
                        flag(
                            "C03", "Invalid amount. Request a corrected document.", slot
                        )
                elif k == "currency" and x != "EUR":
                    flag("C03", "Check the currency. Only EUR is supported.", slot)
                elif k == "due":
                    x = deadline(x)
                elif k == "name":
                    x = unicodedata.normalize("NFKC", x)
                    if len(x.split()) < 2:
                        raise ValueError()
                elif k == "id" and not re.fullmatch(r"[0-9]{7,8}", x):
                    raise ValueError()
                elif k == "term" and not re.fullmatch(r"\d{2}[SW]", x):
                    raise ValueError()
                elif k == "sanction" and not x.startswith("LOAN-DEMO-"):
                    raise ValueError()
                span["normalized"] = x
                if k in vals and vals[k] != x:
                    if k in ("id", "institution", "term"):
                        flag(
                            "C02",
                            f"Conflicting {k} values. Verify the document with the university.",
                            slot,
                        )
                    if k == "recipient":
                        flag(
                            "C04",
                            "Conflicting recipients. Verify the notice with the university.",
                            slot,
                        )
                    if k == "reference":
                        flag(
                            "C05",
                            "Conflicting references. Request a corrected notice.",
                            slot,
                        )
                    raise ValueError()
                vals[k] = x
            except ValueError:
                flag("C01", "Unclear " + k + ". Request a clear copy.", slot, False)
        for k in required[slot].split():
            if k not in vals:
                flag("C01", "Provide " + k + " in the " + slot + ".", slot, False)
        if "institution" in vals and vals["institution"] != uni:
            flag("C02", "Verify the university against setup.", slot)
    o, i = values["offer"], values["invoice"]
    for slot, v in values.items():
        for k in ["name", "id", "term", "tuition"]:
            if (
                k in v
                and k in o
                and (
                    v[k].casefold() != o[k].casefold() if k == "name" else v[k] != o[k]
                )
            ):
                flag(
                    "C03" if k == "tuition" else "C02",
                    "Check " + k + " against the offer and replace the incorrect file.",
                    slot,
                    k != "name",
                )
    if (
        all(k in i for k in ["total", "tuition", "contribution"])
        and i["total"] != i["tuition"] + i["contribution"]
    ):
        flag(
            "C03", "Total differs from tuition plus contribution. Request a correction."
        )
    if "recipient" in i and i["recipient"] != recipient:
        detail = (
            f"The recipient ends in {i['recipient'][-4:]}. The university record ends in {recipient[-4:]}."
            if i["recipient"][-4:] != recipient[-4:]
            else "The last four characters match, but the full recipient code differs."
        )
        flag(
            "C04",
            detail
            + " Confirm the details through the university portal, then replace the fee notice.",
        )
    expected = ""
    if all(k in o for k in ["id", "term", "name"]):
        first, last = o["name"].split(" ", 1)
        expected = pattern.format(**o, first=first, last=last)
        if "reference" in i and i["reference"] != expected:
            flag("C05", "Get a corrected notice from the university portal.")
    if i.get("due", float("inf")) <= now(c["origin"]).timestamp():
        flag("C06", "Deadline passed. Request a new notice.")
    findings.sort(key=lambda f: not f["block"])
    c.update(
        values=values,
        expected=expected,
        recipient=recipient,
        analysisId=str(uuid.uuid4()),
        findings=findings,
        state="READY"
        if not findings
        else "BLOCKED"
        if findings[0]["block"]
        else "NEEDS_EVIDENCE",
    )


def eligible(c, h):
    return c["values"]["invoice"]["due"] >= now(c["origin"]).timestamp() + 3600 * h


def quote(c):
    total = c["values"]["invoice"]["total"]
    t = now(c["origin"]).timestamp()
    c.update(quotes=[], excluded=[], selected=None)
    for bank, markup, fee, handling, hours in routes:
        if not eligible(c, hours):
            c["excluded"].append(
                f"{bank} needs up to {hours} hours, beyond the deadline."
            )
            continue
        principal = (total * (9500 + markup) + 50) // 100
        c["quotes"].append(
            dict(
                id=str(uuid.uuid4()),
                bank=bank,
                markup=markup,
                fee=fee,
                handling=handling,
                hours=hours,
                principal=principal,
                subtotal=principal + (fee + handling) * 100,
                issued=t,
                expires=t + 600,
                revision=c["inputRevision"],
            )
        )
    c["state"] = "QUOTED" if c["quotes"] else "READY"
