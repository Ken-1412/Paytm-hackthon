from typing import Literal

import os
import secrets
import phonenumbers

import httpx
from dotenv import load_dotenv

load_dotenv()


def enabled():
    return bool(
        os.getenv("VOICE_ENABLED") == "true"
        and os.getenv("OMNIDIM_API_KEY")
        and os.getenv("OMNIDIM_AGENT_ID", "").isdigit()
    )


Language = Literal[
    "en",
    "hi",
    "bn",
    "gu",
    "kn",
    "ml",
    "mr",
    "pa",
    "ta",
    "te",
    "ur",
    "or",
    "de",
    "fr",
    "es",
    "it",
    "pt",
    "ar",
    "ja",
    "ko",
    "ru",
    "nl",
    "tr",
    "pl",
    "vi",
    "id",
    "th",
]
LANGUAGES: dict[Language, str] = {
    "en": "English (India)",
    "hi": "Hindi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "pa": "Punjabi",
    "ta": "Tamil",
    "te": "Telugu",
    "ur": "Urdu",
    "or": "Odia",
    "de": "German",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
    "pt": "Portuguese",
    "ar": "Arabic",
    "ja": "Japanese",
    "ko": "Korean",
    "ru": "Russian",
    "nl": "Dutch",
    "tr": "Turkish",
    "pl": "Polish",
    "vi": "Vietnamese",
    "id": "Indonesian",
    "th": "Thai",
}


def call_languages(opening: Language):
    return [
        LANGUAGES[opening],
        *(name for code, name in LANGUAGES.items() if code != opening),
    ]


def context(c, lang):
    f = next(iter(c["findings"]), {})
    reason = {
        "C01": "Missing or unclear " + f.get("slot", "") + " evidence",
        "C02": "Student or university details differ",
        "C03": "Amounts or currency disagree",
        "C04": "Recipient differs from directory",
        "C05": (
            "This university requires the student number first. Obtain a corrected fee notice."
            if c["institutionId"] == "ALP"
            else "This university requires the term first. Obtain a corrected fee notice."
        ),
        "C06": "Deadline passed",
    }.get(f.get("code"), "Document checks clear")
    comparison = ""
    if len(c["quotes"]) == 2:
        a, b = c["quotes"]
        delta = b["subtotal"] - a["subtotal"]
        cheaper = "Cedar" if delta > 0 else "Kite"
        comparison = (
            f"{cheaper} costs {abs(delta) / 100:.2f} INR less before tax."
            if delta
            else "Both estimates cost the same before tax."
        )
        comparison += (
            f" Kite's maximum credit time is {a['hours'] - b['hours']} hours shorter."
        )
    return dict(
        reason=reason,
        next_step="Verify with the university and replace the document"
        if f
        else "Review route availability",
        quote_comparison=comparison,
        __languages=call_languages(lang),
    )


def create(c, lang):
    variables = context(c, lang)
    r = httpx.post(
        "https://omnidim.io/api/v1/sessions/create",
        headers={"Authorization": "Bearer " + os.environ["OMNIDIM_API_KEY"]},
        json=dict(
            agent_id=int(os.environ["OMNIDIM_AGENT_ID"]),
            type="voice",
            custom_variables=variables,
        ),
        timeout=4,
    )
    r.raise_for_status()
    url = r.json()["ws_url"]
    if not url.startswith("wss://"):
        raise ValueError()
    return url


def callback_enabled():
    return enabled() and os.getenv("OMNIDIM_CALLBACK_AGENT_ID", "").isdigit()


def mobile(number):
    try:
        parsed = phonenumbers.parse(number, None)
    except phonenumbers.NumberParseException:
        return False
    return (
        phonenumbers.is_valid_number(parsed)
        and phonenumbers.number_type(parsed)
        in (
            phonenumbers.PhoneNumberType.MOBILE,
            phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE,
        )
        and phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        == number
    )


def dispatch(c, lang, number):
    variables = context(c, lang)
    languages = variables.pop("__languages")
    phrase = (
        secrets.choice(
            ("Silver", "Golden", "Quiet", "Sunny", "Blue", "Green", "Coral", "Amber")
        )
        + " "
        + secrets.choice(
            ("River", "Bridge", "Campus", "Garden", "Tower", "Hill", "Train", "Lake")
        )
    )
    variables["call_phrase"] = phrase
    response = httpx.post(
        "https://omnidim.io/api/v1/calls/dispatch",
        headers={"Authorization": "Bearer " + os.environ["OMNIDIM_API_KEY"]},
        json={
            "agent_id": int(os.environ["OMNIDIM_CALLBACK_AGENT_ID"]),
            "to_number": number,
            "call_context": variables,
            "__languages": languages,
        },
        timeout=8,
    )
    response.raise_for_status()
    data = response.json()
    if data.get("success") is not True or data.get("status") != "dispatched":
        raise ValueError("Dispatch not confirmed")
    return phrase
