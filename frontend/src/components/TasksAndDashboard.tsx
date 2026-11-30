import { useEffect, useState } from "react";
import { Analytics, api, PastTask } from "../api";

export function PastTasksView() {
  const [tasks, setTasks] = useState<PastTask[]>([]);
  const [description, setDescription] = useState("");
  const [hours, setHours] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api.listPastTasks().then(setTasks).catch(() => {});
  }, []);

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!description.trim() || !hours) return;
    setSaving(true);
    try {
      const added = await api.addPastTask(description, Number(hours));
      setTasks((prev) => [added, ...prev]);
      setDescription("");
      setHours("");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-5">
      <form onSubmit={handleAdd} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
        <h2 className="text-base font-semibold">Log Completed Task Hours</h2>
        <p className="text-xs text-slate-500">
          ScopeGuard retrieves similar past tasks to ground future effort & price estimates.
        </p>
        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="Task description (e.g. Stripe checkout integration with webhooks)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
          />
          <input
            type="number"
            step="0.5"
            min="0.5"
            className="w-32 rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="Hours"
            value={hours}
            onChange={(e) => setHours(e.target.value)}
            required
          />
          <button
            disabled={saving}
            className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
          >
            Add Task
          </button>
        </div>
      </form>

      <div className="rounded-xl border border-slate-200 bg-white divide-y divide-slate-100">
        {tasks.length === 0 ? (
          <p className="p-4 text-sm text-slate-500">No logged tasks yet.</p>
        ) : (
          tasks.map((t) => (
            <div key={t.id} className="flex items-center justify-between px-4 py-3 text-sm">
              <span>{t.description}</span>
              <span className="font-mono font-semibold text-slate-700">{t.actual_hours}h</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export function DashboardView() {
  const [stats, setStats] = useState<Analytics | null>(null);

  useEffect(() => {
    api.getAnalytics().then(setStats).catch(() => {});
  }, []);

  if (!stats) return <p className="text-sm text-slate-500">Loading analytics...</p>;

  const cards = [
    { label: "Out-of-Scope Hours Caught", value: `${stats.hours_caught} hrs` },
    { label: "Est. Revenue Recovered", value: `$${stats.revenue_recovered.toFixed(0)}` },
    { label: "Messages Checked", value: String(stats.total_checked) },
    { label: "Out-of-Scope / Ambiguous", value: `${stats.out_of_scope_count} / ${stats.ambiguous_count}` },
    { label: "Dismissed False Alarms", value: String(stats.dismissed_count) },
    { label: "Total LLM Cost (Avg Latency)", value: `$${stats.llm_total_cost_usd.toFixed(4)} (${stats.avg_latency_ms}ms)` },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {cards.map((c) => (
        <div key={c.label} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{c.label}</p>
          <p className="mt-2 text-2xl font-bold text-slate-900">{c.value}</p>
        </div>
      ))}
    </div>
  );
}
