import { voiceLanguages, type VoiceLanguage } from "./client";
import React, { useEffect, useRef, useState } from "react";
import { type Case, request, difference } from "./client";
import type { WebSession } from "@omnidim-ai/client";
import { Callback } from "./Callback";
export function Guide({ c, close }: { c?: Case; close: () => void }) {
  const [lang, L] = useState<VoiceLanguage>("en"),
    [ok, O] = useState(false),
    [reviewed, review] = useState(false),
    [problem, explain] = useState(""),
    [state, S] = useState(""),
    [mute, M] = useState(false),
    [caption, C] = useState("");
  const current = useRef<WebSession | null>(null),
    seq = useRef(0),
    timer = useRef(0),
    dialog = useRef<HTMLDialogElement>(null);
  function stop(message = "") {
    seq.current++;
    clearTimeout(timer.current);
    const old = current.current;
    current.current = null;
    old?.stop();
    C("");
    M(false);
    O(false);
    S(message);
  }
  useEffect(() => {
    const d = dialog.current!;
    d.showModal();
    const end = () => stop();
    window.addEventListener("pagehide", end);
    return () => {
      window.removeEventListener("pagehide", end);
      stop();
      d.close();
    };
  }, []);
  async function start() {
    if (!c || !ok || !reviewed || !available) return;
    explain("");
    const id = ++seq.current;
    const fail = (message?: string) => {
      if (seq.current === id) {
        stop("Text guide");
        explain(
          message ||
            (hi
              ? "आवाज़ कनेक्ट नहीं हुई। इंटरनेट जाँचें और फिर कोशिश करें।"
              : "Voice disconnected. Check your connection and try again."),
        );
      }
    };
    O(false);
    S("Connecting");
    try {
      if (!(await request<{ voice: boolean }>("/health")).voice) return fail();
      if (id !== seq.current) return;
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach((t) => t.stop());
      if (seq.current !== id) return;
      timer.current = window.setTimeout(
        () =>
          fail(
            hi
              ? "कनेक्शन में समय लगा। फिर कोशिश करें।"
              : "Voice took too long to connect. Try again.",
          ),
        5000,
      );
      const [{ WebSession }, { ws_url }] = await Promise.all([
        import("@omnidim-ai/client"),
        request<{ ws_url: string }>(
          "/voice-session",
          "POST",
          {
            language: lang,
            retentionReviewed: true,
            voiceConsent: true,
            inputRevision: c.inputRevision,
          },
          c,
        ),
      ]);
      if (id !== seq.current) return;
      const call = new WebSession();
      current.current = call;
      call.on("error", () => fail());
      call.on("status", (s) => {
        if (id !== seq.current) return;
        if (s === "active") {
          clearTimeout(timer.current);
          timer.current = window.setTimeout(() => stop(), 90000);
          S("Active");
        } else if (typeof s === "object") fail();
      });
      call.on("transcript", (t) => {
        if (seq.current === id)
          C((t.role === "user" ? "You" : "Tara") + " · " + t.text);
      });
      await call.start({ wsUrl: ws_url });
      if (id !== seq.current) call.stop();
    } catch (error) {
      const status = (error as { status?: number }).status;
      if (
        error instanceof DOMException &&
        ["NotAllowedError", "NotFoundError", "NotReadableError"].includes(
          error.name,
        )
      ) {
        fail(
          hi
            ? "माइक्रोफ़ोन उपलब्ध नहीं है। ब्राउज़र की अनुमति जाँचें।"
            : "Microphone unavailable. Check your browser’s microphone permission and audio input.",
        );
      } else if (status === 429) {
        fail(
          hi
            ? "दस मिनट में तीन बार कोशिश हो चुकी है। थोड़ी देर बाद फिर कोशिश करें।"
            : "Three starts in ten minutes. Wait before trying again.",
        );
      } else if (status === 412 || status === 409) {
        fail(
          hi
            ? "जानकारी बदल गई है। केस फिर से खोलें।"
            : "The case changed. Reopen it from History.",
        );
      } else fail();
    }
  }
  const f = c?.findings[0],
    live = ["Connecting", "Active"].includes(state);
  const [available, availability] = useState<boolean | null>(null);
  const [phone, showPhone] = useState(false);
  const [canCall, enableCall] = useState(false);
  useEffect(() => {
    request<{ voice: boolean; callback: boolean }>("/health")
      .then((v) => {
        availability(v.voice);
        enableCall(v.callback);
      })
      .catch(() => availability(false));
  }, []);
  const hi = lang === "hi";
  const delta =
    c?.quotes.length === 2 ? c.quotes[1].subtotal - c.quotes[0].subtotal : null;
  const hindiCost =
    delta === null
      ? "तुलना के लिए दो विकल्प चाहिए।"
      : (delta === 0
          ? "दोनों का खर्च बराबर है।"
          : (delta > 0 ? "सीडर" : "काइट") +
            " का खर्च कर से पहले ₹" +
            (Math.abs(delta) / 100).toLocaleString("en-IN") +
            " कम है।") + " काइट का अधिकतम समय 48 घंटे कम है।";
  const docs: Record<string, string> = {
    loan: "ऋण स्वीकृति पत्र",
    offer: "प्रवेश पत्र",
    invoice: "शुल्क सूचना",
  };
  const hindi: Record<string, string> = {
    C01: "दस्तावेज़ अधूरा या अस्पष्ट है। साफ़ प्रति लगाएँ।",
    C02: "छात्र या विश्वविद्यालय की जानकारी जाँचें।",
    C03: "राशि और मुद्रा जाँचें।",
    C04: "प्राप्तकर्ता अलग है। विश्वविद्यालय से पुष्टि करें।",
    C05:
      (c?.institutionId === "NEK"
        ? "पहले सत्र लिखना होगा।"
        : "पहले छात्र संख्या लिखनी होगी।") + " विश्वविद्यालय से सही शुल्क सूचना लें।",
    C06: "अंतिम तारीख बीत गई है। नई सूचना लें।",
  };
  return (
    <dialog ref={dialog} onCancel={close} aria-labelledby="tara-title">
      <button className="right" onClick={close}>
        Close ×
      </button>
      <h2 id="tara-title">Ask Tara</h2>
      <label>
        Opening language
        <select
          disabled={live || phone}
          value={lang}
          onChange={(e) => {
            L(e.target.value as typeof lang);
            O(false);
            explain("");
          }}
        >
          {Object.entries(voiceLanguages).map(([code, name]) => (
            <option key={code} value={code}>
              {code === "hi" ? "\u0939\u093f\u0928\u094d\u0926\u0940" : name}
            </option>
          ))}
        </select>
      </label>
      <small>
        {hi
          ? "आप कॉल के दौरान कई बार भाषा बदल सकते हैं।"
          : "Speak another supported language to switch at any time. Text help is in English or Hindi."}
      </small>
      {c?.analysisId &&
        c.state !== "SUBMITTED" &&
        canCall &&
        !live &&
        !phone && (
          <button
            className="phoneOption"
            onClick={() => {
              showPhone(true);
              O(false);
              review(false);
              explain("");
            }}
          >
            {hi ? "☎ मेरे फ़ोन पर कॉल करें" : "☎ Call my phone"}
          </button>
        )}
      {phone && c ? (
        <Callback c={c} lang={lang} exit={() => showPhone(false)} />
      ) : (
        <>
          <h3 aria-live="polite">{state || "Text guide"}</h3>
          {problem && (
            <p role="alert" lang={hi ? "hi" : "en"} className="bad">
              {problem}
            </p>
          )}
          <p className="speech" lang={hi ? "hi" : "en"}>
            {lang === "hi"
              ? f
                ? hindi[f.code]
                : c?.analysisId
                  ? "जाँच पूरी हुई। उपलब्ध विकल्प देखें।"
                  : "पहले दस्तावेज़ जाँचें।"
              : f
                ? f.code +
                  " · " +
                  (f.code === "C05"
                    ? c?.institutionId === "ALP"
                      ? "The student number goes first. "
                      : "The term goes first. "
                    : "") +
                  f.reason
                : c?.analysisId
                  ? "Checks clear. Review the available routes."
                  : "Add your sample documents and run a check."}
          </p>
          {lang === "hi" && c?.quotes.length === 2 && (
            <p lang="hi">{hindiCost}</p>
          )}
          {caption && <p aria-live="polite">{caption}</p>}
          {c?.analysisId &&
            c.state !== "SUBMITTED" &&
            (available === false ? (
              <p lang={hi ? "hi" : "en"}>
                {hi
                  ? "आवाज़ अभी उपलब्ध नहीं है। आप नीचे सवाल चुन सकते हैं।"
                  : "Voice is offline. Choose a question below for text guidance."}
              </p>
            ) : live ? (
              <div className="row">
                <button
                  disabled={state !== "Active"}
                  onClick={() => {
                    current.current?.mute(!mute);
                    M(!mute);
                  }}
                >
                  {mute ? "Unmute" : "Mute"}
                </button>
                <button onClick={() => stop()}>End</button>
              </div>
            ) : (
              <>
                <label lang={hi ? "hi" : "en"}>
                  <input
                    type="checkbox"
                    checked={reviewed}
                    onChange={(e) => {
                      review(e.target.checked);
                      O(false);
                    }}
                  />{" "}
                  {hi
                    ? "मैंने इस डेमो के लिए OmniDimension की रिकॉर्डिंग और डेटा रखने की सेटिंग जाँच ली हैं।"
                    : "I’ve reviewed OmniDimension’s recording and retention settings for this demo."}
                </label>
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
                    disabled={!reviewed}
                    checked={ok}
                    onChange={(e) => O(e.target.checked)}
                  />{" "}
                  {hi
                    ? "मैं माइक्रोफ़ोन की आवाज़ OmniDimension के साथ साझा करने के लिए सहमत हूँ। आवाज़ रिकॉर्ड या रखी जा सकती है। केवल काल्पनिक जानकारी दें।"
                    : "I agree to share microphone audio with OmniDimension. It may record or retain audio. Speak only about fictional data."}
                </label>
                <button
                  className="primary"
                  disabled={!reviewed || !ok || !available}
                  onClick={start}
                >
                  Start microphone
                </button>
              </>
            ))}
          {hi ? (
            <div lang="hi">
              <details>
                <summary>जाँच क्यों रुकी?</summary>
                {f ? hindi[f.code] : "फिलहाल कोई रुकावट दर्ज नहीं है।"}
              </details>
              <details>
                <summary>कौन सा दस्तावेज़ चाहिए?</summary>
                {f
                  ? docs[f.slot]
                  : c?.analysisId
                    ? "सभी ज़रूरी दस्तावेज़ मिल गए हैं।"
                    : "प्रवेश पत्र और शुल्क सूचना चाहिए। ऋण के लिए स्वीकृति पत्र भी लगाएँ।"}
              </details>
              <details>
                <summary>किस विकल्प में कम खर्च होगा?</summary>
                {hindiCost}
              </details>
            </div>
          ) : (
            <>
              <details>
                <summary>Why is this blocked?</summary>
                {f ? f.slot + " · " + f.reason : "No current block recorded."}
              </details>
              <details>
                <summary>Which document do I need?</summary>
                {f?.slot ||
                  (!c?.analysisId
                    ? "Offer and fee notice, plus a sanction letter for loans."
                    : "No missing document.")}
              </details>
              <details>
                <summary>Why does this route cost more?</summary>
                {c ? difference(c) : "No quotes available."}
              </details>
            </>
          )}
        </>
      )}
    </dialog>
  );
}
