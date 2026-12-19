import type { components } from "./schema";
export type Inputs = components["schemas"];
export type Setup = Inputs["Setup"];
export type Quote = {
  id: string;
  bank: string;
  markup: number;
  fee: number;
  handling: number;
  hours: number;
  principal: number;
  subtotal: number;
  issued: number;
  expires: number;
};
export type Case = Setup & {
  id: string;
  state: string;
  rowVersion: number;
  inputRevision: number;
  analysisId: string;
  documents: Record<
    string,
    {
      fields: {
        field: string;
        excerpt: string;
        page: number;
        line: number;
        score: number;
      }[];
      revision: number;
      kind: string;
    }
  >;
  findings: { code: string; slot: string; reason: string; block: boolean }[];
  events: { event: string; revision: number; codes: string; at: string }[];
  quotes: Quote[];
  selected: Quote | null;
  excluded: string[];
  clock: number;
  recipient: string;
  expected: string;
  values: {
    invoice?: {
      reference: string;
      name: string;
      total: number;
      tuition: number;
      contribution: number;
      recipient: string;
      id: string;
      due: number;
    };
    offer?: { id: string };
  };
  packetId: string;
};
export const root = "/api/v1";
// Send only a change signal. The receiving tab must fetch its own authorised view.
export const updates =
  typeof BroadcastChannel === "undefined"
    ? null
    : new BroadcastChannel("passport-case-v1");
type Body =
  | Inputs["Eligibility"]
  | Inputs["Create"]
  | Setup
  | Inputs["Submit"]
  | Inputs["Revision"]
  | Inputs["Voice"]
  | Inputs["Callback"]
  | Inputs["Select"]
  | Inputs["Quotes"]
  | FormData;
export async function request<T = Case>(
  path: string,
  method = "GET",
  body?: Body,
  c?: Case,
): Promise<T> {
  const headers: Record<string, string> = {};
  if (c) headers["If-Match"] = '"' + c.rowVersion + '"';
  if (path.endsWith("submissions"))
    headers["Idempotency-Key"] = c!.id + "-" + c!.selected!.id;
  const data = body instanceof FormData ? body : JSON.stringify(body);
  if (typeof data === "string") headers["Content-Type"] = "application/json";
  const r = await fetch(root + (c ? "/cases/" + c.id : "") + path, {
    method,
    body: data,
    headers,
  });
  if (r.status === 204) {
    if (c) updates?.postMessage({ id: c.id, removed: true });
    return undefined as T;
  }
  const value = await r.json();
  if (!r.ok)
    throw Object.assign(new Error(value.message || "Please try again."), {
      status: r.status,
    });
  if (method !== "GET" && value.id && value.rowVersion)
    updates?.postMessage({ id: value.id, version: value.rowVersion });
  return value;
}
export const inr = (p: number) =>
  "₹" + (p / 100).toLocaleString("en-IN", { maximumFractionDigits: 2 });
export const eur = (p: number) =>
  "€" + (p / 100).toLocaleString("en-US", { maximumFractionDigits: 2 });
export function difference(c: Case) {
  if (!c.quotes.length)
    return c.excluded.length
      ? "Neither route can meet the university deadline."
      : "Request estimates to compare costs.";
  if (c.quotes.length === 1)
    return c.quotes[0].bank + " is the only route that meets the deadline.";
  const d = c.quotes[1].subtotal - c.quotes[0].subtotal;
  return (
    (d === 0
      ? "Both cost the same."
      : (d > 0 ? "Cedar" : "Kite") +
        " costs " +
        inr(Math.abs(d)) +
        " less after fees.") +
    " Kite’s maximum credit time is " +
    (c.quotes[0].hours - c.quotes[1].hours) +
    " hours shorter."
  );
}

export type VoiceLanguage = Inputs["Voice"]["language"];
export const voiceLanguages: Record<VoiceLanguage, string> = {
  en: "English (India)",
  hi: "Hindi",
  bn: "Bengali",
  gu: "Gujarati",
  kn: "Kannada",
  ml: "Malayalam",
  mr: "Marathi",
  pa: "Punjabi",
  ta: "Tamil",
  te: "Telugu",
  ur: "Urdu",
  or: "Odia",
  de: "German",
  fr: "French",
  es: "Spanish",
  it: "Italian",
  pt: "Portuguese",
  ar: "Arabic",
  ja: "Japanese",
  ko: "Korean",
  ru: "Russian",
  nl: "Dutch",
  tr: "Turkish",
  pl: "Polish",
  vi: "Vietnamese",
  id: "Indonesian",
  th: "Thai",
};
