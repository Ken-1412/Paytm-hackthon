import { voiceLanguages, type VoiceLanguage } from "./client";
import { useRef, useState } from "react";
import { request, type Case } from "./client";

export function Callback({
  c,
  lang,
  exit,
}: {
  c: Case;
  lang: VoiceLanguage;
  exit: () => void;
}) {
  const hi = lang === "hi";
  const [value, change] = useState("");
  const [step, move] = useState<
    "enter" | "review" | "sending" | "done" | "error"
  >("enter");
  const [agreed, agree] = useState(false);
  const [reviewed, review] = useState(false);
  const [phrase, setPhrase] = useState("");
  const [problem, report] = useState("");
  const sent = useRef(false);
  const raw = value.replace(/[\s()-]/g, "");
  const number = /^\d{10}$/.test(raw) ? "+91" + raw : raw;
  const valid = /^\+[1-9]\d{7,14}$/.test(number);
  const masked = "•••• " + number.slice(-4);
  async function dial() {
    if (sent.current || !agreed || !reviewed || step !== "review" || !valid)
      return;
    sent.current = true;
    move("sending");
    try {
      const result = await request<{ status: string; phrase: string }>(
        "/callback",
        "POST",
        {
          inputRevision: c.inputRevision,
          number,
          language: lang,
          requestId: crypto.randomUUID(),
          retentionReviewed: true,
          ownNumberConsent: true,
        },
        c,
      );
      if (result.status !== "dispatched" || !result.phrase) throw Error();
      setPhrase(result.phrase);
      move("done");
    } catch (e) {
      const status = (e as { status?: number }).status;
      report(
        status === 422
          ? hi
            ? "कृपया सही मोबाइल नंबर डालें।"
            : "Check the number and country code."
          : status === 429
            ? hi
              ? "एक मिनट रुकें। दस मिनट में तीन कॉल की सीमा है।"
              : "Wait a minute between calls. Limit of three requests in ten minutes."
            : status === 412
              ? hi
                ? "केस बदल गया है। इसे फिर से खोलें।"
                : "Case changed. Reopen it from History."
              : hi
                ? "कॉल की पुष्टि नहीं हुई। दोबारा कोशिश से पहले फ़ोन जाँचें।"
                : "Dispatch unconfirmed. Check your phone before requesting another call.",
      );
      move("error");
    } finally {
      change("");
      agree(false);
      review(false);
    }
  }
  return (
    <section className="callback" lang={hi ? "hi" : "en"}>
      <b>
        {hi ? "तारा की कॉल" : "Tara callback"} ·{" "}
        {hi ? "हिन्दी" : voiceLanguages[lang]}
      </b>
      {step === "enter" && (
        <>
          <p>
            {c.quotes.length === 2
              ? hi
                ? "तारा समय और लागत की तुलना समझाएगी।"
                : "Tara will explain the cost and timing of both routes."
              : c.findings.length
                ? hi
                  ? "तारा बताएगी कि जाँच क्यों रुकी और क्या सुधारना है।"
                  : "Tara will explain what stopped your check and how to fix it."
                : hi
                  ? "तारा जाँच के अगले चरण बताएगी।"
                  : "Tara will walk you through the next step."}
          </p>
          <label>
            {hi ? "आपका मोबाइल नंबर" : "Your mobile number"}
            <input
              type="tel"
              autoComplete="off"
              inputMode="tel"
              maxLength={24}
              placeholder="+91  ••••• •••••"
              value={value}
              onChange={(e) => change(e.target.value)}
              aria-describedby="number-help"
            />
          </label>
          <small id="number-help">
            {hi
              ? "भारत के लिए 10 अंक या देश कोड के साथ + से शुरू करें।"
              : "10 digits for India, or start with + and your country code."}
          </small>
          <button
            className="primary"
            disabled={!valid}
            onClick={() => move("review")}
          >
            {hi ? "नंबर जाँचें" : "Review callback"}
          </button>
        </>
      )}
      {step === "review" && (
        <>
          <h3>{masked}</h3>
          <button
            onClick={() => {
              agree(false);
              review(false);
              move("enter");
            }}
          >
            {hi ? "नंबर बदलें" : "Edit number"}
          </button>
          <small>
            {hi
              ? "कॉल में क्रेडिट लग सकते हैं। OmniDimension नंबर और ऑडियो सहेज सकता है। Passport नंबर नहीं सहेजता।"
              : "Calls may use credits. OmniDimension receives your number and may retain it and the recording. Passport does not save the number."}
          </small>
          <a
            href="https://omnidim.io/"
            target="_blank"
            rel="noopener noreferrer"
          >
            {hi ? "OmniDimension खोलें" : "Open OmniDimension dashboard"}
          </a>
          <label>
            <input
              type="checkbox"
              checked={reviewed}
              onChange={(e) => review(e.target.checked)}
            />
            {hi
              ? "मैंने रिकॉर्डिंग और डेटा रखने की सेटिंग जाँची है।"
              : "I reviewed recording and retention settings."}
          </label>
          <label>
            <input
              type="checkbox"
              checked={agreed}
              onChange={(e) => agree(e.target.checked)}
            />
            {hi
              ? "यह मेरा नंबर है। मैं अभी तारा की एक एआई कॉल चाहता हूँ।"
              : "This is my number. I request one AI call from Tara now."}
          </label>
          <button
            className="primary"
            disabled={!agreed || !reviewed}
            onClick={dial}
          >
            {hi ? "अभी कॉल करें" : "Call me now"} · {masked}
          </button>
        </>
      )}
      {step === "sending" && (
        <p role="status">
          {hi ? "कॉल का अनुरोध भेज रहे हैं…" : "Requesting one call…"}
        </p>
      )}
      {step === "done" && (
        <div role="status">
          <p>
            {hi
              ? "अनुरोध भेजा गया। तारा की शुरुआत में ये शब्द सुनें।"
              : "Call requested. Listen for these words in Tara’s greeting."}
          </p>
          <strong className="phrase" lang="en">
            {phrase}
          </strong>
          <small>
            {hi
              ? "यह केवल पहचान का संकेत है। कोई पिन या ओटीपी न बताएँ।"
              : "This is a greeting cue only. Never share a PIN or OTP. Hang up on your phone to end the call."}
          </small>
        </div>
      )}
      {step === "error" && (
        <p className="bad" role="alert">
          {problem}
        </p>
      )}
      {step !== "sending" && (
        <button onClick={exit}>{hi ? "गाइड पर लौटें" : "Back to guide"}</button>
      )}
    </section>
  );
}
