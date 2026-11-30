import { useState } from "react";
import { api, Project, ScopeLedger } from "../api";

interface Props {
  projects: Project[];
  onRefresh: () => void;
  onSelectProject: (p: Project) => void;
}

export function ProjectsView({ projects, onRefresh, onSelectProject }: Props) {
  const [title, setTitle] = useState("");
  const [clientEmail, setClientEmail] = useState("");
  const [contractText, setContractText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [editing, setEditing] = useState<Project | null>(null);
  const [ledgerDraft, setLedgerDraft] = useState<ScopeLedger | null>(null);
  const [saving, setSaving] = useState(false);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append("title", title);
      if (clientEmail.trim()) fd.append("client_email", clientEmail.trim());
      if (file) fd.append("file", file);
      else fd.append("contract_text", contractText);

      const created = await api.createProject(fd);
      setTitle("");
      setClientEmail("");
      setContractText("");
      setFile(null);
      setEditing(created);
      setLedgerDraft(created.ledger_json);
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Extraction failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleConfirm() {
    if (!editing || !ledgerDraft) return;
    setSaving(true);
    setError("");
    try {
      await api.confirmLedger(editing.id, ledgerDraft);
      setEditing(null);
      setLedgerDraft(null);
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to confirm ledger");
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(id: number) {
    await api.deleteProject(id);
    if (editing?.id === id) {
      setEditing(null);
      setLedgerDraft(null);
    }
    onRefresh();
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleCreate} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
        <h2 className="text-lg font-semibold">1. Import Contract / Brief</h2>
        {error && <p className="rounded bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <div className="grid gap-3 sm:grid-cols-2">
          <input
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="Project title (e.g. Acme Webflow Redesign)"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
          <input
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="Client email (optional, for Gmail sync)"
            type="email"
            value={clientEmail}
            onChange={(e) => setClientEmail(e.target.value)}
          />
        </div>
        <div className="space-y-2">
          <input
            type="file"
            accept=".pdf,.txt,.md"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="block text-sm text-slate-600 file:mr-3 file:rounded-lg file:border-0 file:bg-slate-100 file:px-3 file:py-1.5 file:text-sm file:font-medium hover:file:bg-slate-200"
          />
          {!file && (
            <textarea
              className="w-full rounded-lg border border-slate-300 p-3 text-sm"
              rows={5}
              placeholder="Or paste your contract, SOW, or project brief here..."
              value={contractText}
              onChange={(e) => setContractText(e.target.value)}
            />
          )}
        </div>
        <button
          disabled={loading}
          className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        >
          {loading ? "Extracting Scope Ledger..." : "Extract Scope Ledger"}
        </button>
      </form>

      {editing && ledgerDraft && (
        <div className="rounded-xl border-2 border-indigo-200 bg-white p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-semibold">Review & Confirm Scope Ledger — {editing.title}</h3>
            <button onClick={() => setEditing(null)} className="text-xs text-slate-500 hover:text-slate-700">
              Cancel
            </button>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            <label className="text-xs font-medium text-slate-600">
              Price
              <input
                className="mt-1 w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm"
                value={ledgerDraft.price || ""}
                onChange={(e) => setLedgerDraft({ ...ledgerDraft, price: e.target.value || null })}
              />
            </label>
            <label className="text-xs font-medium text-slate-600">
              Deadline
              <input
                className="mt-1 w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm"
                value={ledgerDraft.deadline || ""}
                onChange={(e) => setLedgerDraft({ ...ledgerDraft, deadline: e.target.value || null })}
              />
            </label>
            <label className="text-xs font-medium text-slate-600">
              Revision Rounds
              <input
                type="number"
                className="mt-1 w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm"
                value={ledgerDraft.revision_rounds ?? ""}
                onChange={(e) =>
                  setLedgerDraft({ ...ledgerDraft, revision_rounds: e.target.value ? Number(e.target.value) : null })
                }
              />
            </label>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <label className="text-xs font-medium text-slate-600">
              Deliverables (one per line)
              <textarea
                rows={4}
                className="mt-1 w-full rounded border border-slate-300 p-2 text-sm"
                value={ledgerDraft.deliverables.join("\n")}
                onChange={(e) =>
                  setLedgerDraft({
                    ...ledgerDraft,
                    deliverables: e.target.value.split("\n").map((s) => s.trim()).filter(Boolean),
                  })
                }
              />
            </label>
            <label className="text-xs font-medium text-slate-600">
              Exclusions (one per line)
              <textarea
                rows={4}
                className="mt-1 w-full rounded border border-slate-300 p-2 text-sm"
                value={ledgerDraft.exclusions.join("\n")}
                onChange={(e) =>
                  setLedgerDraft({
                    ...ledgerDraft,
                    exclusions: e.target.value.split("\n").map((s) => s.trim()).filter(Boolean),
                  })
                }
              />
            </label>
          </div>

          <div>
            <p className="mb-2 text-xs font-medium text-slate-600">
              Indexed Clauses ({ledgerDraft.clauses.length}) — used for verbatim citations
            </p>
            <div className="max-h-48 space-y-1.5 overflow-y-auto rounded border border-slate-200 bg-slate-50 p-2.5 text-xs">
              {ledgerDraft.clauses.map((c, idx) => (
                <div key={idx} className="flex gap-2">
                  <span className="font-mono font-semibold text-indigo-700">{c.clause_ref}</span>
                  <span className="rounded bg-slate-200 px-1.5 py-0.5 text-[10px] uppercase">{c.category}</span>
                  <span className="text-slate-700">{c.text}</span>
                </div>
              ))}
            </div>
          </div>

          <button
            onClick={handleConfirm}
            disabled={saving}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {saving ? "Indexing Clauses..." : "Confirm & Index Scope Ledger"}
          </button>
        </div>
      )}

      <div className="space-y-3">
        <h2 className="text-lg font-semibold">Projects</h2>
        {projects.length === 0 ? (
          <p className="text-sm text-slate-500">No projects yet. Upload a contract or paste a brief above.</p>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            {projects.map((p) => (
              <div key={p.id} className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs flex flex-col justify-between gap-3">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="font-semibold text-slate-900">{p.title}</h3>
                    <span
                      className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                        p.confirmed ? "bg-emerald-100 text-emerald-800" : "bg-amber-100 text-amber-800"
                      }`}
                    >
                      {p.confirmed ? "Confirmed" : "Needs Review"}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-500">
                    {p.ledger_json.price || "No price"} · {p.ledger_json.deadline || "No deadline"} ·{" "}
                    {p.ledger_json.clauses?.length || 0} clauses
                  </p>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <button
                    onClick={() => {
                      setEditing(p);
                      setLedgerDraft(p.ledger_json);
                    }}
                    className="rounded border border-slate-300 px-2.5 py-1 hover:bg-slate-50"
                  >
                    Edit Ledger
                  </button>
                  {p.confirmed && (
                    <button
                      onClick={() => onSelectProject(p)}
                      className="rounded bg-slate-900 px-2.5 py-1 text-white hover:bg-slate-800"
                    >
                      Check Messages →
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(p.id)}
                    className="ml-auto text-red-600 hover:underline"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
