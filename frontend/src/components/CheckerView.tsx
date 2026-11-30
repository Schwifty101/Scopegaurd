import { useEffect, useState } from "react";
import { api, CheckedMessage, Project, Tone } from "../api";

interface Props {
  projects: Project[];
  selectedProjectId: number | null;
  onSelectProjectId: (id: number) => void;
  gmailConnected: boolean;
}

const VERDICT_STYLES = {
  in_scope: "bg-emerald-100 text-emerald-800 border-emerald-200",
  ambiguous: "bg-amber-100 text-amber-800 border-amber-200",
  out_of_scope: "bg-rose-100 text-rose-800 border-rose-200",
};

export function CheckerView({ projects, selectedProjectId, onSelectProjectId, gmailConnected }: Props) {
  const confirmedProjects = projects.filter((p) => p.confirmed);
  const activeId = selectedProjectId ?? confirmedProjects[0]?.id ?? null;

  const [messages, setMessages] = useState<CheckedMessage[]>([]);
  const [body, setBody] = useState("");
  const [sender, setSender] = useState("");
  const [tone, setTone] = useState<Tone>("warm");
  const [checking, setChecking] = useState(false);
  const [syncMsg, setSyncMsg] = useState("");
  const [error, setError] = useState("");
  const [copiedId, setCopiedId] = useState<string | null>(null);

  useEffect(() => {
    if (!activeId) return;
    api.listMessages(activeId).then(setMessages).catch(() => {});
  }, [activeId]);

  async function handleCheck(e: React.FormEvent) {
    e.preventDefault();
    if (!activeId || !body.trim()) return;
    setChecking(true);
    setError("");
    try {
      const checked = await api.checkMessage(activeId, body, sender, tone);
      setMessages((prev) => [checked, ...prev]);
      setBody("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Check failed");
    } finally {
      setChecking(false);
    }
  }

  async function handleRedraft(msgId: number, newTone: Tone) {
    if (!activeId) return;
    const updated = await api.redraft(activeId, msgId, newTone);
    setMessages((prev) => prev.map((m) => (m.id === msgId ? updated : m)));
  }

  async function handleDismiss(msgId: number) {
    if (!activeId) return;
    const res = await api.toggleDismiss(activeId, msgId);
    setMessages((prev) => prev.map((m) => (m.id === msgId ? { ...m, dismissed: res.dismissed } : m)));
  }

  async function handleSyncGmail() {
    if (!activeId) return;
    setSyncMsg("");
    try {
      await api.syncGmail(activeId);
      setSyncMsg("Gmail sync started in background. Refresh in a few seconds.");
      setTimeout(() => api.listMessages(activeId).then(setMessages).catch(() => {}), 4000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sync failed");
    }
  }

  function copy(key: string, text: string) {
    navigator.clipboard.writeText(text);
    setCopiedId(key);
    setTimeout(() => setCopiedId(null), 1500);
  }

  if (confirmedProjects.length === 0) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-600">
        Confirm at least one project's Scope Ledger in the <strong>Projects</strong> tab first.
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <select
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium"
          value={activeId ?? ""}
          onChange={(e) => onSelectProjectId(Number(e.target.value))}
        >
          {confirmedProjects.map((p) => (
            <option key={p.id} value={p.id}>
              {p.title}
            </option>
          ))}
        </select>

        {gmailConnected && (
          <button
            onClick={handleSyncGmail}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium hover:bg-slate-50"
          >
            Sync Gmail Thread
          </button>
        )}
      </div>

      {syncMsg && <p className="rounded bg-indigo-50 px-3 py-2 text-xs text-indigo-700">{syncMsg}</p>}
      {error && <p className="rounded bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}

      <form onSubmit={handleCheck} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold">Check Client Message</h2>
          <div className="flex items-center gap-2 text-xs">
            <span className="text-slate-500">Draft tone:</span>
            {(["warm", "neutral", "firm"] as Tone[]).map((t) => (
              <button
                type="button"
                key={t}
                onClick={() => setTone(t)}
                className={`rounded-full px-2.5 py-1 capitalize ${
                  tone === t ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-700"
                }`}
              >
                {t}
              </button>
            ))}
          </div>
        </div>
        <input
          className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
          placeholder="Client name or email (optional)"
          value={sender}
          onChange={(e) => setSender(e.target.value)}
        />
        <textarea
          rows={4}
          className="w-full rounded-lg border border-slate-300 p-3 text-sm"
          placeholder='Paste a client email or chat message (e.g. "Hey, could you also add Stripe checkout before launch?")'
          value={body}
          onChange={(e) => setBody(e.target.value)}
          required
        />
        <button
          disabled={checking}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
        >
          {checking ? "Checking Against Scope Ledger..." : "Check Scope & Draft Reply"}
        </button>
      </form>

      <div className="space-y-4">
        {messages.map((m) => (
          <div
            key={m.id}
            className={`rounded-xl border bg-white p-5 shadow-xs space-y-3 ${
              m.dismissed ? "opacity-55 border-slate-200" : "border-slate-200"
            }`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold uppercase ${VERDICT_STYLES[m.verdict]}`}>
                  {m.verdict.replace("_", " ")}
                </span>
                <span className="text-xs text-slate-500">
                  Confidence {(m.confidence * 100).toFixed(0)}% · {m.verified ? "Clause verified" : "Unverified (abstained)"}
                </span>
                {m.est_price !== null && (
                  <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-800">
                    Est. {m.est_hours_min}–{m.est_hours_max}h · ${m.est_price}
                  </span>
                )}
              </div>
              <button
                onClick={() => handleDismiss(m.id)}
                className="text-xs text-slate-500 hover:text-slate-900"
              >
                {m.dismissed ? "Restore flag" : "Dismiss false alarm"}
              </button>
            </div>

            <p className="rounded-lg bg-slate-50 p-3 text-sm text-slate-800 whitespace-pre-wrap">
              {m.body_redacted}
            </p>

            <div className="rounded-lg border border-indigo-100 bg-indigo-50/50 p-3 text-xs space-y-1">
              <p className="font-semibold text-indigo-900">
                {m.cited_clause_ref ? `Cited Clause ${m.cited_clause_ref}` : "No matching clause in ledger"}
              </p>
              {m.cited_quote && <p className="italic text-slate-700">"{m.cited_quote}"</p>}
              {m.rationale && <p className="text-slate-600">{m.rationale}</p>}
            </div>

            {m.draft_reply && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase text-slate-500">
                    Suggested Reply ({m.tone})
                  </span>
                  <div className="flex items-center gap-2">
                    {(["warm", "neutral", "firm"] as Tone[]).map((t) => (
                      <button
                        key={t}
                        onClick={() => handleRedraft(m.id, t)}
                        className={`text-xs capitalize ${m.tone === t ? "font-semibold text-indigo-700" : "text-slate-400 hover:text-slate-700"}`}
                      >
                        {t}
                      </button>
                    ))}
                    <button
                      onClick={() => copy(`reply-${m.id}`, m.draft_reply!)}
                      className="rounded border border-slate-300 px-2 py-0.5 text-xs hover:bg-slate-50"
                    >
                      {copiedId === `reply-${m.id}` ? "Copied!" : "Copy"}
                    </button>
                  </div>
                </div>
                <pre className="whitespace-pre-wrap rounded-lg border border-slate-200 bg-slate-50 p-3 font-sans text-sm text-slate-800">
                  {m.draft_reply}
                </pre>
              </div>
            )}

            {m.draft_change_order && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase text-rose-700">Change Order Draft</span>
                  <button
                    onClick={() => copy(`co-${m.id}`, m.draft_change_order!)}
                    className="rounded border border-slate-300 px-2 py-0.5 text-xs hover:bg-slate-50"
                  >
                    {copiedId === `co-${m.id}` ? "Copied!" : "Copy Change Order"}
                  </button>
                </div>
                <pre className="whitespace-pre-wrap rounded-lg border border-rose-200 bg-rose-50/40 p-3 font-sans text-sm text-slate-800">
                  {m.draft_change_order}
                </pre>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
