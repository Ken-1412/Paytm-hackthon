import io
import json
import logging
import sys

logging.disable(logging.CRITICAL)


def read(data):
    if data.startswith(b"%PDF-"):
        from pypdf import PdfReader

        pdf = PdfReader(io.BytesIO(data))
        if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 5:
            raise ValueError()
        pages = []
        remaining = 50000
        for page in pdf.pages:
            text = page.extract_text()
            remaining -= len(text)
            if remaining < 0 or not text.strip():
                raise ValueError()
            pages.append(text)
        return pages
    return data.decode("utf-8-sig").split("\f")


if __name__ == "__main__":
    pages = read(sys.stdin.buffer.read())
    if (
        len(pages) > 5
        or sum(map(len, pages)) > 50000
        or not all(p.strip() for p in pages)
    ):
        sys.exit(1)
    print(json.dumps(pages))
