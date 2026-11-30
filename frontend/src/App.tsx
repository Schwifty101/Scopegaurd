import { useEffect, useState } from "react";
import { api, Project, UserProfile } from "./api";
import { CheckerView } from "./components/CheckerView";
import { ProjectsView } from "./components/ProjectsView";
import { DashboardView, PastTasksView } from "./components/TasksAndDashboard";

type Tab = "projects" | "checker" | "tasks" | "dashboard";

export default function App() {
  const [tab, setTab] = useState<Tab>("projects");
  const [user, setUser] = useState<UserProfile | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(null);
  const [rateInput, setRateInput] = useState("25");

  function refresh() {
    api.listProjects().then(setProjects).catch(() => {});
  }

  useEffect(() => {
    api
      .getMe()
      .then((u) => {
        setUser(u);
        setRateInput(String(u.hourly_rate));
      })
      .catch(() => {});
    refresh();
  }, []);

  async function saveRate() {
    const val = Number(rateInput);
    if (!val || val <= 0) return;
    const updated = await api.updateRate(val);
    setUser((prev) => (prev ? { ...prev, hourly_rate: updated.hourly_rate } : updated));
  }

  async function connectGmail() {
    const { auth_url } = await api.getGoogleAuthUrl();
    window.location.href = auth_url;
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-4 py-3">
          <div className="flex items-center gap-6">
            <span className="text-lg font-bold tracking-tight text-slate-900">ScopeGuard</span>
            <nav className="flex gap-1 text-sm">
              {(
                [
                  ["projects", "Projects"],
                  ["checker", "Message Checker"],
                  ["tasks", "Past Tasks"],
                  ["dashboard", "Dashboard"],
                ] as [Tab, string][]
              ).map(([id, label]) => (
                <button
                  key={id}
                  onClick={() => setTab(id)}
                  className={`rounded-lg px-3 py-1.5 font-medium ${
                    tab === id ? "bg-slate-900 text-white" : "text-slate-600 hover:bg-slate-100"
                  }`}
                >
                  {label}
                </button>
              ))}
            </nav>
          </div>

          <div className="flex items-center gap-3 text-xs">
            <label className="flex items-center gap-1.5 text-slate-600">
              Rate $/hr:
              <input
                type="number"
                className="w-16 rounded border border-slate-300 px-2 py-1 text-xs"
                value={rateInput}
                onChange={(e) => setRateInput(e.target.value)}
                onBlur={saveRate}
              />
            </label>
            {user && !user.gmail_connected && (
              <button
                onClick={connectGmail}
                className="rounded-lg border border-slate-300 px-2.5 py-1 hover:bg-slate-50"
              >
                Connect Gmail
              </button>
            )}
            {user?.gmail_connected && (
              <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-emerald-800">Gmail Connected</span>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-6">
        {tab === "projects" && (
          <ProjectsView
            projects={projects}
            onRefresh={refresh}
            onSelectProject={(p) => {
              setSelectedProjectId(p.id);
              setTab("checker");
            }}
          />
        )}
        {tab === "checker" && (
          <CheckerView
            projects={projects}
            selectedProjectId={selectedProjectId}
            onSelectProjectId={setSelectedProjectId}
            gmailConnected={Boolean(user?.gmail_connected)}
          />
        )}
        {tab === "tasks" && <PastTasksView />}
        {tab === "dashboard" && <DashboardView />}
      </main>

      <footer className="border-t border-slate-200 bg-white py-3 text-center text-xs text-slate-500">
        ScopeGuard is an AI assistant, not a lawyer. Nothing is sent to clients without your approval.
      </footer>
    </div>
  );
}
