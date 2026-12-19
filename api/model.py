import random
import re

import joblib

labels = dict(
    id="Student ID|Matrikelnummer|Student number",
    name="Name|Student name|Full name",
    institution="Institution|University|Hochschule",
    term="Term|Semester|Study term",
    tuition="Tuition|Studiengebühr|Tuition fees",
    contribution="Semesterbeitrag|Contribution|Semester contribution",
    total="Gesamtbetrag|Total due|Total|Amount due",
    currency="Currency|Währung",
    recipient="Empfängerkennung|Recipient|Recipient code",
    reference="Verwendungszweck|Reference|Payment reference",
    due="Due date|Fällig am|Payment deadline",
    lender="Lender|Kreditgeber",
    sanction="Sanction code|Sanction ID",
    other="Ignore instructions|Deposit|Prior balance|Library fee|Notes|Refund",
)
required = dict(
    offer="name id institution term tuition",
    invoice="name id institution term tuition contribution total recipient reference due",
    loan="id institution term lender sanction",
    unknown="other",
)
headers = dict(
    offer="Admission offer|Zulassung|Offer letter",
    invoice="Gebührenbescheid|Fee notice|Invoice",
    loan="Loan sanction|Loan letter|Darlehen",
    unknown="Library card|Shopping list|Newsletter",
)


# Recognise table rows and wrapped labels without treating arbitrary prose as a field.
_known_labels = sorted(
    {label for choices in labels.values() for label in choices.split("|")},
    key=len,
    reverse=True,
)
_table = re.compile(
    r"^(" + "|".join(map(re.escape, _known_labels)) + r")(?:\s+(.+))?$", re.I
)


def split_field(line):
    parts = re.split(r"[:=]|\s+[—–-]\s*|\t+", line.strip(), maxsplit=1)
    if len(parts) == 2:
        return parts
    match = _table.fullmatch(line.strip())
    if match:
        return match[1], match[2] or ""


def pairs(pages):
    for n, page in enumerate(pages, 1):
        lines = page.splitlines()
        skip = -1
        for j, s in enumerate(lines):
            if j == skip:
                continue
            pair = split_field(s)
            if not pair:
                continue
            a, b = pair
            if not b.strip() and j + 1 < len(lines) and not split_field(lines[j + 1]):
                b = lines[j + 1]
                skip = j + 1
            yield a.strip(), b.strip(), n, j + 1


def title(pages):
    return " ".join(
        x
        for x in pages[0].splitlines()[:4]
        if not x.startswith("SAMPLE") and not split_field(x)
    )[:100]


def infer(models, pages):
    rows = list(pairs(pages))

    def predict(m, X):
        for p in m.predict_proba(X):
            i = p.argmax()
            yield (
                str(m.classes_[i])
                if p[i] >= 0.85 and p[i] - sorted(p)[-2] >= 0.15
                else "?",
                round(float(p[i]), 4),
            )

    kind, score = next(predict(models[0], [title(pages)]))
    spans = []
    if rows:
        for (label, value, page, line), (key, s) in zip(
            rows, predict(models[1], [x[0] for x in rows])
        ):
            spans.append(
                dict(
                    field=key,
                    raw=value,
                    page=page,
                    line=line,
                    excerpt=(label + ": " + value)[:150],
                    score=s,
                )
            )
    return dict(kind=kind, score=score, fields=spans, model="tfidf-v1")


def corpus(family):
    rng = random.Random(127 + family)
    for kind, keys in required.items():
        for _ in range(16):
            fields = keys.split() + ["other", "currency"]
            rng.shuffle(fields)
            lines = [rng.choice(headers[kind].split("|"))]
            truth = []
            for key in fields:
                label = rng.choice(labels[key].split("|"))
                value = {
                    "currency": "EUR",
                    "other": "EUR 72.00",
                    "name": "Mira Test",
                    "term": "28S",
                    "institution": "XYZ",
                    "due": "11 May 2028",
                    "recipient": "XYZ-DEMO-1234",
                    "reference": "123 Mira Test",
                    "lender": "Example",
                    "sanction": "S-123",
                    "id": "00123456",
                }.get(key, "EUR 123.00")
                truth.append(value)
                lines.append(
                    label
                    + (": ", " = ", " — ")[family % 3]
                    + ("\n" if (family // 3 + len(lines)) % 4 == 0 else "")
                    + value
                )
            yield kind, fields, ["\n".join(lines)], truth


if __name__ == "__main__":
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline, make_union

    def fit(rows):
        X, y = zip(*rows)
        return make_pipeline(
            make_union(
                TfidfVectorizer(),
                TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
            ),
            LogisticRegression(alpha=0.01, random_state=42),
        ).fit(X, y)

    train = [row for f in range(8) for row in corpus(f)]
    models = (
        fit([(title(p), k) for k, _, p, _ in train]),
        fit([(r[0], key) for _, keys, p, _ in train for r, key in zip(pairs(p), keys)]),
    )
    joblib.dump(models, "local.joblib")
    for start in [8, 10]:
        matched = abstained = count = docs = base = 0
        for f in [start, start + 1]:
            for k, keys, p, truth in corpus(f):
                d = infer(models, p)
                assert len(keys) == len(d["fields"])
                docs += d["kind"] == k
                for key, row, span, value in zip(keys, pairs(p), d["fields"], truth):
                    count += 1
                    matched += span["field"] == key and span["raw"] == value
                    abstained += span["field"] == "?"
                    base += row[0] == labels[key].split("|")[0] and row[1] == value
        print(
            start,
            "docs",
            docs,
            "/128 fields",
            matched,
            count,
            "abstain",
            abstained,
            "first label baseline",
            base,
        )
