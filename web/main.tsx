import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource/barlow-condensed/latin-700.css";
import "@fontsource/dm-sans/latin-400.css";
import "@fontsource/dm-sans/latin-700.css";
import "./style.css";
import {
  request,
  root,
  type Case,
  type Setup,
  type Inputs,
  type Quote,
  inr,
  eur,
  difference,
  updates,
} from "./client";
import { Landing, Tara } from "./Art";
import { Guide } from "./Guide";
const slots: Record<string, string> = {
  offer: "Admission offer",
  invoice: "Fee notice",
  loan: "Loan letter",
};
const steps = [
  "Home",
  "Setup",
  "Documents",
  "Check",
  "Compare",
  "Review",
  "Record",
  "History",
];
const defaults: Setup = {
  institutionId: "ALP",
  payerRole: "student",
  funding: "self",
};
type Catalog = {
  otherInstitutions: Record<string, string>;
  samples: string[];
  institutions: Record<string, string[]>;
};
function Evidence({ c, slot }: { c: Case; slot?: string }) {
  return (
    <>
      {Object.entries(c.documents)
        .filter(([s]) => !slot || slot === s)
        .map(([s, d]) => (
          <details key={s}>
            <summary>
              {slots[s]} · revision {d.revision}
            </summary>
            <small>tfidf-v1 · Scores describe field recognition only.</small>
            {d.fields.map((f, j) => (
              <p key={j}>
                <small>
                  Page {f.page} · line {f.line} · {f.score}
                </small>
                <br />
                {f.excerpt}
              </p>
            ))}
          </details>
        ))}
    </>
  );
}
function Bank({ q, c }: { q: Quote; c: Case }) {
  const other = c.quotes.find((item) => item.id !== q.id);
  return (
    <>
      {other && (
        <div className="tags">
          {q.subtotal < other.subtotal && (
            <b>Save {inr(other.subtotal - q.subtotal)}</b>
          )}
          {q.hours < other.hours && <b>{other.hours - q.hours} h faster</b>}
        </div>
      )}
      <h2>{q.bank} Demo Bank</h2>
      <strong>{inr(q.subtotal)}</strong> before tax
      <small>Excludes tax, TCS and unmodelled charges</small>
      <p>
        {eur(c.values.invoice!.total)} credit within {q.hours} h
      </p>
      <dl className="breakdown">
        <dt>Applied rate</dt>
        <dd>₹{((9500 + q.markup) / 100).toFixed(2)} / €</dd>
        <dt>Converted amount</dt>
        <dd>{inr(q.principal)}</dd>
        <dt>Service + handling</dt>
        <dd>{inr(100 * (q.fee + q.handling))}</dd>
      </dl>
      <details>
        <summary>Rate, fees and support</summary>₹95 interbank + {inr(q.markup)}{" "}
        markup = {inr(9500 + q.markup)} per euro
        <br />
        Principal {inr(q.principal)}
        <br />
        Service ₹{q.fee} + handling ₹{q.handling}
        <p>
          Fictional authorised dealer and rate provider · {q.bank} Demo Bank
        </p>
        help@{q.bank.toLowerCase()}.invalid · +XX DEMO · response within 48 h
        <small>
          {new Date(q.issued * 1000).toUTCString()} · 10 min validity
        </small>
      </details>
    </>
  );
}
function EstimateTime({ seconds }: { seconds: number }) {
  const t = Math.max(seconds, 0);
  return (
    <span className={t <= 60 ? "timer urgent" : "timer"}>
      Expires in {Math.floor(t / 60)}:{String(t % 60).padStart(2, "0")}
      <span className="sr" role="status">
        {t > 0 && t <= 60 ? "Less than a minute left to review." : ""}
      </span>
    </span>
  );
}
function ChannelCheck({
  institutionId,
  funding,
  children,
}: Inputs["Eligibility"] & { children: React.ReactNode }) {
  const [result, setResult] = useState<Inputs["Decision"]>();
  const [failed, setFailed] = useState(false);
  const [attempt, retry] = useState(0);
  useEffect(() => {
    let active = true;
    request<Inputs["Decision"]>("/eligibility", "POST", {
      institutionId,
      funding,
    })
      .then((value) => {
        if (active) setResult(value);
      })
      .catch(() => {
        if (active) setFailed(true);
      });
    return () => {
      active = false;
    };
  }, [institutionId, funding, attempt]);
  if (failed)
    return (
      <div role="alert">
        Unable to check this university.{" "}
        <button
          onClick={() => {
            setFailed(false);
            retry(attempt + 1);
          }}
        >
          Retry
        </button>
      </div>
    );
  if (!result) return <p role="status">Checking university instructions...</p>;
  if (result.status !== "ALLOWED")
    return (
      <div role="status">
        <strong>{result.reason}</strong>
        <p>{result.nextAction}</p>
      </div>
    );
  return <>{children}</>;
}

type Choices = Omit<Setup, "institutionId"> & { institutionId: string };
function App() {
  const [catalog, cat] = useState<Catalog>(),
    [cases, list] = useState<Case[]>([]),
    [c, set] = useState<Case>(),
    [page, go] = useState(0),
    [setup, setChoices] = useState<Choices>(defaults),
    [sample, pick] = useState(0),
    [ok, agree] = useState(false),
    [help, ask] = useState(false),
    [busy, wait] = useState(""),
    [error, err] = useState(""),
    [notice, notify] = useState(""),
    [left, tick] = useState(0),
    [repair, show] = useState(false);
  const retry = useRef<() => void>(() => {}),
    heading = useRef<HTMLHeadingElement>(null);
  function edit(value: Choices) {
    agree(false);
    setChoices(value);
  }
  function move(p: number) {
    notify("");
    go(p);
    ask(false);
    show(false);
    agree(false);
    err("");
    window.scrollTo(0, 0);
  }
  function open(v: Case) {
    set(v);
    edit({
      institutionId: v.institutionId,
      payerRole: v.payerRole,
      funding: v.funding,
    });
    move(
      (
        { DRAFT: 2, QUOTED: 4, SELECTED: 5, SUBMITTED: 6 } as Record<
          string,
          number
        >
      )[v.state] || 3,
    );
  }
  async function task(label: string, fn: () => Promise<void>) {
    wait(label);
    err("");
    retry.current = () => task(label, fn);
    try {
      await fn();
    } catch (e) {
      if ((e as { status: number }).status === 412 && c) {
        agree(false);
        ask(false);
        try {
          open(await request("/cases/" + c.id));
          notify("This case changed. Review the latest details.");
          return;
        } catch {
          retry.current = () => location.reload();
        }
      }
      err((e as Error).message);
    } finally {
      wait("");
    }
  }
  async function history() {
    list(await request("/cases"));
  }
  useEffect(() => {
    task("Opening Passport", async () => {
      cat(await request("/catalog"));
      await history();
      await request("/health");
    });
  }, []);
  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
  }, [page, c?.state]);
  useEffect(() => {
    if (!c || !updates) return;
    let active = true;
    async function refresh(event: MessageEvent) {
      const change = event.data;
      if (!c || change.id !== c.id || change.version <= c.rowVersion) return;
      agree(false);
      ask(false);
      if (change.removed) {
        set(undefined);
        move(7);
        list((rows) => rows.filter((row) => row.id !== c.id));
        notify("This case was deleted in another tab.");
        return;
      }
      try {
        const latest = await request("/cases/" + c.id);
        if (active && latest.rowVersion > c.rowVersion) {
          open(latest);
          notify("Updated in another tab. Review the latest details.");
        }
      } catch {
        if (active) {
          retry.current = () => location.reload();
          err("Unable to load the changed case. Refresh before continuing.");
        }
      }
    }
    updates.addEventListener("message", refresh);
    return () => {
      active = false;
      updates?.removeEventListener("message", refresh);
    };
  }, [c]);
  useEffect(() => {
    if (!c?.quotes.length || c.state === "SUBMITTED") return;
    const end = Date.now() + 1000 * (c.quotes[0].expires - c.clock);
    tick(Math.ceil((end - Date.now()) / 1000));
    const timer = setInterval(() => {
      const s = Math.ceil((end - Date.now()) / 1000);
      tick(s);
      if (s <= 0) {
        clearInterval(timer);
        ask(false);
        agree(false);
        task("Refreshing", async () => {
          open(await request("/cases/" + c.id));
          notify("Estimate expired. Compare routes again.");
        });
      }
    }, 500);
    return () => clearInterval(timer);
  }, [c]);
  function nav(p: number) {
    if (ok && !confirm("Leave and clear your confirmation?")) return;
    set(undefined);
    move(p);
    task("Refreshing", history);
  }
  function begin(n: number) {
    set(undefined);
    edit(defaults);
    pick(n);
    move(1);
  }
  function choose(n: number) {
    pick(n);
    edit({
      ...setup,
      institutionId: n === 4 ? "NEK" : "ALP",
      funding: n === 3 ? "loan" : "self",
    });
  }
  async function upload(v: Case, s: string, source: number | File) {
    let f = source;
    if (typeof f === "number") {
      const r = await fetch(root + "/samples/" + f + "/" + s);
      if (!r.ok) throw Error("Sample unavailable.");
      f = new File([await r.blob()], s + ".pdf", { type: "application/pdf" });
    }
    const form = new FormData();
    form.append("file", f);
    const next = await request("/documents/" + s, "PUT", form, v);
    set(next);
    return next;
  }
  function start() {
    const { institutionId } = setup;
    if (institutionId !== "ALP" && institutionId !== "NEK") return;
    const allowed: Setup = { ...setup, institutionId };
    task("Preparing documents", async () => {
      let v = c
        ? await request("", "PATCH", allowed, c)
        : await request("/cases", "POST", {
            ...allowed,
            consentVersion: "v1",
            consent: true,
          });
      set(v);
      move(2);
      if (!c && sample >= 0)
        for (const s of [
          "offer",
          "invoice",
          ...(setup.funding === "loan" && sample !== 3 ? ["loan"] : []),
        ])
          v = await upload(v, s, sample);
    });
  }
  async function analyze(v: Case) {
    open(
      await request("/analyze", "POST", { inputRevision: v.inputRevision }, v),
    );
  }
  function replace(s: string, f: File | number) {
    task("Reading " + slots[s], async () => {
      const v = await upload(c!, s, f);
      if (page === 3) {
        move(2);
        await analyze(v);
      }
    });
  }
  function file(s: string) {
    return (
      <label
        className="file"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          if (e.dataTransfer.files[0]) replace(s, e.dataTransfer.files[0]);
        }}
      >
        {c?.documents[s] ? "Replace" : "Choose"} {slots[s].toLowerCase()}
        <input
          type="file"
          accept=".pdf,.txt"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) replace(s, f);
            e.target.value = "";
          }}
        />
      </label>
    );
  }
  const i = c?.values.invoice,
    f = c?.findings[0],
    ref = f?.code === "C05" && !!c?.expected && i?.reference !== c.expected,
    clean = c?.analysisId && !f,
    school = c && catalog?.institutions[c.institutionId][0],
    q = c?.selected;
  const advice = [
    "",
    "Who’s preparing this tuition payment?",
    "Add the university documents. I’ll check them together.",
    ref
      ? c?.institutionId === "ALP"
        ? "The student number needs to come first."
        : "The term needs to come first."
      : clean
        ? "The details agree. Let’s look at cost and timing."
        : "Let’s resolve these issues before comparing routes.",
    "Compare the total after fees and the time to credit.",
    "Check the details once more before submitting.",
  ][page];
  const title = [
    "",
    "Set up your check",
    "Your documents",
    ref
      ? "Check the reference"
      : clean
        ? "Documents agree"
        : "Check your documents",
    "Compare routes",
    "Review details",
    "Submitted for simulated review",
    "Case history",
  ][page];
  const talk = <button onClick={() => ask(true)}>Talk to Tara</button>;
  const compare = (
    <button
      className="primary"
      onClick={() =>
        task("Checking routes", async () => {
          set(
            await request("/quotes", "POST", { analysisId: c!.analysisId }, c),
          );
          move(4);
        })
      }
    >
      Compare routes
    </button>
  );
  const confirmBox = (text: string) => (
    <label className="check">
      <input
        type="checkbox"
        checked={ok}
        onChange={(e) => agree(e.target.checked)}
      />
      {text}
    </label>
  );
  const remove = (v: Case) => (
    <button
      onClick={() =>
        confirm("Delete this case and all its evidence?") &&
        task("Deleting", async () => {
          await request("?confirm=true", "DELETE", undefined, v);
          set(undefined);
          move(7);
          await history();
        })
      }
    >
      Delete case
    </button>
  );
  const timeline = (v: Case) => (
    <details>
      <summary>History · {v.events.length} events</summary>
      {v.events.map((e, j) => (
        <p key={j}>
          {e.event} {e.codes}
          <small>
            Revision {e.revision} · {new Date(e.at).toUTCString()}
          </small>
        </p>
      ))}
    </details>
  );
  function back() {
    if (page === 1 || page >= 6) nav(0);
    else if (page === 5) {
      agree(false);
      move(4);
    } else move(page - 1);
  }
  return (
    <>
      <header>
        <div>
          {page > 0 ? (
            <button disabled={!!busy} onClick={back}>
              ← Back
            </button>
          ) : (
            <b className="brand">▣ Passport</b>
          )}
          {page > 0 && page < 6 && (
            <section>
              Step {page} of 5 · {steps[page]}
              <progress aria-label="Preparation step" max="5" value={page} />
            </section>
          )}
          <small>Demo data. No money moves.</small>
        </div>
      </header>
      {page === 0 && <Landing />}
      <main className={page === 0 ? "home" : ""}>
        <div role="status" className="notice">
          {notice}
        </div>
        {error && (
          <aside role="alert">
            {error} <button onClick={() => retry.current()}>Retry</button>
          </aside>
        )}
        {busy && <aside role="status">{busy}…</aside>}
        <fieldset disabled={!!busy}>
          {page === 0 && (
            <>
              <small className="journey">
                INDIA　 →　 GERMANY　 /　 INR → EUR
              </small>
              <h1>
                Check your tuition payment
                <br /> before you send it.
              </h1>
              <p>
                Check an offer and fee notice, compare costs and prepare a
                review packet. Use fictional files only.
              </p>
              <button className="primary" onClick={() => begin(0)}>
                Try a sample
              </button>
              <button onClick={() => begin(-1)}>Check my demo files</button>
              {cases[0] && (
                <button
                  onClick={() =>
                    task("Opening", async () =>
                      open(await request("/cases/" + cases[0].id)),
                    )
                  }
                >
                  Resume last case
                </button>
              )}
            </>
          )}
          {advice && (
            <div className="guide">
              <Tara />
              <div className="speech">
                <b>TARA</b>
                {advice}
              </div>
            </div>
          )}
          {page > 0 && (
            <h1 tabIndex={-1} ref={heading}>
              {title}
            </h1>
          )}
          {page === 1 && catalog && (
            <>
              {!c && sample >= 0 && (
                <label>
                  Sample
                  <select
                    value={sample}
                    onChange={(e) => choose(+e.target.value)}
                  >
                    {catalog.samples.map((x, j) => (
                      <option key={x} value={j}>
                        {x}
                      </option>
                    ))}
                  </select>
                </label>
              )}
              <label>
                University
                <select
                  value={setup.institutionId}
                  onChange={(e) =>
                    edit({
                      ...setup,
                      institutionId: e.target.value,
                    })
                  }
                >
                  {Object.entries(catalog.institutions).map(([k, v]) => (
                    <option key={k} value={k}>
                      {v[0]}
                    </option>
                  ))}
                  {Object.entries(catalog.otherInstitutions).map(
                    ([id, name]) => (
                      <option key={id} value={id}>
                        {name}
                      </option>
                    ),
                  )}
                </select>
              </label>
              <label>
                Preparing as
                <select
                  value={setup.payerRole}
                  onChange={(e) =>
                    edit({
                      ...setup,
                      payerRole: e.target.value as Setup["payerRole"],
                    })
                  }
                >
                  <option value="student">Student</option>
                  <option value="parent">Parent</option>
                </select>
              </label>
              <label>
                Funding
                <select
                  value={setup.funding}
                  onChange={(e) =>
                    edit({
                      ...setup,
                      funding: e.target.value as Setup["funding"],
                    })
                  }
                >
                  <option value="self">Self-funded</option>
                  <option value="loan">Education loan</option>
                </select>
              </label>
              <p>Pay in INR for tuition billed in EUR.</p>
              <ChannelCheck
                key={JSON.stringify(setup)}
                institutionId={setup.institutionId}
                funding={setup.funding}
              >
                {confirmBox(
                  "I’ll use only fictional SAMPLE files and agree to local processing and storage for up to 24 hours.",
                )}
                <button className="primary" disabled={!ok} onClick={start}>
                  Continue
                </button>
              </ChannelCheck>
            </>
          )}
          {page === 2 && c && (
            <>
              <p>
                Drop or choose a selectable PDF or UTF-8 TXT · 5 MiB, 5 pages
                each. Include SAMPLE.
              </p>
              {Object.keys(slots)
                .filter((s) => s !== "loan" || c.funding === "loan")
                .map((s) => (
                  <article key={s}>
                    <b>
                      {c.documents[s] ? "✓ " : ""}
                      {slots[s]}
                    </b>
                    <Evidence c={c} slot={s} />
                    <div className="row">
                      {file(s)}
                      {c.documents[s] && (
                        <button
                          onClick={() =>
                            task("Removing", async () =>
                              set(
                                await request(
                                  "/documents/" + s,
                                  "DELETE",
                                  undefined,
                                  c,
                                ),
                              ),
                            )
                          }
                        >
                          Remove
                        </button>
                      )}
                    </div>
                    <a
                      href={
                        root +
                        "/samples/" +
                        (sample < 0 ? 1 : sample) +
                        "/" +
                        s +
                        "?format=txt"
                      }
                    >
                      Download editable sample
                    </a>
                    {s === "loan" && !c.documents.loan && (
                      <button
                        onClick={() =>
                          replace(s, c.institutionId === "ALP" ? 1 : 4)
                        }
                      >
                        Add sample letter
                      </button>
                    )}
                  </article>
                ))}
              <button
                className="primary"
                onClick={() => task("Checking documents", () => analyze(c))}
              >
                Check documents
              </button>
            </>
          )}
          {page === 3 && c && (
            <div className="grid">
              <section>
                <b className={clean ? "good" : "bad"}>
                  {clean
                    ? "✓ Clear"
                    : f?.block
                      ? "⊘ Blocked"
                      : "△ Needs evidence"}
                </b>
                {ref && i?.id === c.values.offer?.id && (
                  <p>The student ID matches. The reference order differs.</p>
                )}
                {ref &&
                  [i?.reference || "", c.expected].map((v, j) => {
                    const tokens = v.split(" "),
                      other = (j ? i?.reference || "" : c.expected).split(" "),
                      diff = tokens.findIndex((t, n) => t !== other[n]);
                    return (
                      <details className="source" key={j}>
                        <summary>
                          <small>
                            {j
                              ? "Expected by " + school?.split(" ")[0]
                              : "Fee notice, page " +
                                c.documents.invoice.fields.find(
                                  (x) => x.field === "reference",
                                )?.page}
                          </small>
                          {tokens.map((t, n) => (
                            <span key={n} className={n === diff ? "under" : ""}>
                              {t}{" "}
                            </span>
                          ))}
                        </summary>
                        {j
                          ? "Directory v1 · " +
                            catalog?.institutions[c.institutionId][2]
                          : c.documents.invoice.fields.find(
                              (x) => x.field === "reference",
                            )?.excerpt}
                      </details>
                    );
                  })}
                {c.findings.map((a, j) => (
                  <details className="issue" key={j}>
                    <summary>
                      {a.code} · {a.reason}
                    </summary>
                    <small>
                      {a.block ? "Blocked" : "Needs evidence"} · {slots[a.slot]}
                    </small>
                    {a.code === "C04" && (
                      <p>
                        Directory v1 · {school} · {c.recipient}
                      </p>
                    )}
                    <Evidence c={c} slot={a.slot} />
                    {a.slot !== "offer" &&
                      ["C02", "C03", "C05"].includes(a.code) && (
                        <Evidence c={c} slot="offer" />
                      )}
                  </details>
                ))}
                {i?.recipient &&
                  i.recipient === c.recipient &&
                  !c.findings.some((a) => a.code === "C04") && (
                    <small className="good">
                      ✓ Recipient matches · •••• {c.recipient?.slice(-4)}
                    </small>
                  )}
                {i?.total !== undefined &&
                  !c.findings.some((x) => ["C01", "C03"].includes(x.code)) && (
                    <small className="good">
                      ✓ {eur(i.tuition)} tuition + {eur(i.contribution)}{" "}
                      contribution = {eur(i.total)}
                    </small>
                  )}
                {!clean && (
                  <small>Route comparison locked until checks clear.</small>
                )}
              </section>
              <section>
                {repair && (
                  <article>
                    {file("invoice")}
                    <button
                      onClick={() =>
                        replace("invoice", c.institutionId === "NEK" ? 4 : 1)
                      }
                    >
                      Use corrected sample
                    </button>
                  </article>
                )}
                <details>
                  <summary>Why this?</summary>Directory v1 · {school} ·{" "}
                  {c.recipient} · {catalog?.institutions[c.institutionId][2]}
                  <Evidence c={c} />
                </details>
                {timeline(c)}
                <div className="actions">
                  {clean ? (
                    compare
                  ) : f?.slot === "invoice" ? (
                    <button className="primary" onClick={() => show(!repair)}>
                      Replace fee notice
                    </button>
                  ) : (
                    <button className="primary" onClick={() => move(2)}>
                      Update documents
                    </button>
                  )}
                  {talk}
                </div>
              </section>
            </div>
          )}
          {page === 4 && c && (
            <>
              <p className="trade">
                {difference(c)} Campus posting may take longer.
              </p>
              {c.quotes.length === 2 && (
                <div className="quickCompare" aria-label="Estimates before tax">
                  {c.quotes.map((bank) => (
                    <div key={bank.id}>
                      <b>
                        {bank.bank} · {bank.hours} h
                      </b>
                      <strong>{inr(bank.subtotal)}</strong>
                    </div>
                  ))}
                  <small>Excludes tax, TCS and unmodelled charges.</small>
                </div>
              )}
              <div className="deadline">
                <small>
                  Demo deadline ·{" "}
                  {new Date(c.values.invoice!.due * 1000).toLocaleString(
                    "en-GB",
                    {
                      timeZone: "Europe/Berlin",
                      dateStyle: "medium",
                      timeStyle: "short",
                    },
                  )}{" "}
                  Berlin
                </small>
                {!!c.quotes.length && <EstimateTime seconds={left} />}
              </div>
              {c.excluded.map((x) => (
                <p key={x}>{x}</p>
              ))}
              <div className="grid">
                {c.quotes.map((bank) => (
                  <article key={bank.id}>
                    <Bank q={bank} c={c} />
                    <button
                      className="primary"
                      onClick={() =>
                        task("Selecting", async () =>
                          open(
                            await request(
                              "/selection",
                              "PUT",
                              { quoteId: bank.id },
                              c,
                            ),
                          ),
                        )
                      }
                    >
                      Choose {bank.bank}
                    </button>
                  </article>
                ))}
              </div>
              {!c.quotes.length && (
                <button className="primary" onClick={() => move(2)}>
                  Update fee notice
                </button>
              )}
              {talk}
            </>
          )}
          {(page === 5 || page === 6) && c && q && i && (
            <div className="grid">
              <article>
                {school}
                <h2>{i.name}</h2>
                {c.funding} · •••• {c.recipient.slice(-4)}
                <p>Reference · {i.reference}</p>
                <Evidence c={c} />
                {timeline(c)}
              </article>
              <section>
                <Bank c={c} q={q} />
                {page === 5 ? (
                  <>
                    <EstimateTime seconds={left} />
                    {confirmBox(
                      "I’ve checked these details and the current fictional estimate.",
                    )}
                    <button
                      className="primary"
                      disabled={!ok || left <= 0}
                      onClick={() =>
                        task("Submitting", async () =>
                          open(
                            await request(
                              "/submissions",
                              "POST",
                              {
                                quoteId: q.id,
                                inputRevision: c.inputRevision,
                                acknowledged: true,
                              },
                              c,
                            ),
                          ),
                        )
                      }
                    >
                      Submit for demo review
                    </button>
                  </>
                ) : (
                  <>
                    <p>Case {c.id}</p>
                    <a
                      className="file primary"
                      download="review.pdf"
                      href={root + "/cases/" + c.id + "/packet.pdf"}
                    >
                      Download review PDF
                    </a>
                    <button onClick={() => begin(0)}>New case</button>
                    {remove(c)}
                  </>
                )}
              </section>
            </div>
          )}
          {page === 7 && (
            <>
              {!cases.length && <p>No cases yet.</p>}
              {cases.map((v) => (
                <article key={v.id}>
                  <b>
                    {v.institutionId} · {v.state}
                  </b>
                  <small>{v.id}</small>
                  {timeline(v)}
                  <div className="row">
                    <button
                      onClick={() =>
                        task("Opening", async () =>
                          open(await request("/cases/" + v.id)),
                        )
                      }
                    >
                      Open case
                    </button>
                    {remove(v)}
                  </div>
                </article>
              ))}
            </>
          )}
        </fieldset>
        <nav aria-label="Passport" inert={!!busy}>
          <button onClick={() => nav(0)}>Home</button>
          <button onClick={() => nav(7)}>History</button>
          <button onClick={() => ask(true)}>Help</button>
        </nav>
      </main>
      {help && <Guide c={c} close={() => ask(false)} />}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
