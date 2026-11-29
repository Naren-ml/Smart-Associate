import { useCallback, useEffect, useState } from "react";
import {
  ArrowRight,
  Calendar,
  CheckCircle2,
  CheckSquare,
  Clock,
  FileText,
  RefreshCw,
  Users,
  UserCheck,
} from "lucide-react";
import api, { getApiErrorMessage } from "../services/api";
import TaxCalendar from "../components/TaxCalendar";

const localMonth = () => {
  const date = new Date();
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}`;
};

function DashboardOverview({
  user,
  isAdmin,
  todayAttendance,
  attendanceLoading,
  setActiveMenu,
}) {
  const [month, setMonth] = useState(localMonth);
  const [overview, setOverview] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  const loadOverview = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    else setLoading(true);
    setError("");
    try {
      const [overviewResponse, tasksResponse] = await Promise.all([
        api.get("/api/dashboard/overview", { params: { month } }),
        api.get("/api/tasks", { params: { sort_by: "upcoming", limit: 50 } }),
      ]);
      setOverview(overviewResponse.data);
      setTasks((tasksResponse.data.tasks || []).filter((task) => task.status !== "Completed").slice(0, 4));
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [month]);

  useEffect(() => {
    let active = true;
    let requestInFlight = false;
    const refresh = async (isRefresh = false) => {
      if (requestInFlight || !active) return;
      requestInFlight = true;
      try {
        await loadOverview(isRefresh);
      } finally {
        requestInFlight = false;
      }
    };

    refresh();
    const timer = window.setInterval(() => refresh(true), 30_000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [loadOverview]);

  const displayName = user?.name || "Staff Member";
  const greeting = new Date().getHours() < 12
    ? "Good morning"
    : new Date().getHours() < 17
      ? "Good afternoon"
      : "Good evening";
  const cards = isAdmin
    ? [
        {
          label: "Total Associates",
          value: overview?.total_associates,
          detail: "Active non-admin accounts",
          icon: Users,
          tone: "blue",
        },
        {
          label: "Associates Present",
          value: overview?.associates_present,
          detail: "Checked in today",
          icon: UserCheck,
          tone: "emerald",
        },
        {
          label: "Filings Due",
          value: overview?.filings_due,
          detail: "Due today or overdue",
          icon: FileText,
          tone: "amber",
        },
      ]
    : [
        {
          label: "My Open Tasks",
          value: overview?.open_tasks,
          detail: "Assigned to your account",
          icon: CheckSquare,
          tone: "blue",
        },
        {
          label: "My Filings Due",
          value: overview?.filings_due,
          detail: "Assigned GST/TDS due today or overdue",
          icon: FileText,
          tone: "amber",
        },
        {
          label: "Today's Attendance",
          value: attendanceLoading
            ? "..."
            : todayAttendance?.checked_out
              ? "Completed"
              : todayAttendance?.checked_in
                ? "Present"
                : "Not checked in",
          detail: todayAttendance?.record?.check_in_time
            ? `Checked in at ${todayAttendance.record.check_in_time}`
            : "Your attendance status",
          icon: Clock,
          tone: "emerald",
        },
      ];

  return (
    <div className="dashboard-overview-container">
      <div className="overview-header">
        <div className="overview-greeting">
          <div className="dashboard-eyebrow">
            <CheckCircle2 size={13} />
            <span>Aravind &amp; Associates · Staff Portal</span>
          </div>
          <h1>{greeting}, {displayName.split(" ")[0]}</h1>
          <p>Live workload, attendance, and statutory filing information.</p>
        </div>
        <button type="button" className="btn btn-secondary btn-sm" onClick={() => loadOverview(true)} disabled={refreshing}>
          <RefreshCw size={14} className={refreshing ? "spin" : ""} />
          <span>{refreshing ? "Refreshing…" : "Refresh overview"}</span>
        </button>
      </div>

      {error && <div className="dashboard-data-error" role="alert">{error}</div>}

      <section className="dashboard-live-metrics" aria-label="Live overview metrics">
        {cards.map(({ label, value, detail, icon: Icon, tone }) => (
          <article className="stat-metric-card" key={label}>
            <div className={`stat-metric-icon ${tone}`}><Icon size={22} /></div>
            <div className="stat-metric-details">
              <span className="label">{label}</span>
              <strong className="value">{loading ? "…" : value ?? 0}</strong>
              <span className="subtext">{detail}</span>
            </div>
          </article>
        ))}
      </section>

      <TaxCalendar
        key={month}
        month={month}
        events={overview?.calendar_events || []}
        loading={loading}
        onMonthChange={setMonth}
      />

      <section className="dashboard-split-grid">
        <div className="panel-card dashboard-recent-work">
          <div className="panel-card-header">
            <div>
              <h2>Current Work &amp; Filings</h2>
              <p>Open tasks from your records{isAdmin ? " and the team" : ""}.</p>
            </div>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setActiveMenu("My Work")}>
              <span>Manage work</span><ArrowRight size={13} />
            </button>
          </div>
          <div className="dashboard-task-list">
            {tasks.map((task) => (
              <article className="dashboard-task-row" key={task.id}>
                <div className="dashboard-task-title">
                  <span className={`tax-category-badge ${task.category.toLowerCase()}`}>{task.category}</span>
                  <div>
                    <strong>{task.title}</strong>
                    <span>{task.assignee?.name ? `Assigned to ${task.assignee.name}` : task.description || "No additional details"}</span>
                  </div>
                </div>
                <div className="dashboard-task-meta">
                  <span className={`badge ${task.priority === "High" ? "badge-red" : task.priority === "Medium" ? "badge-amber" : "badge-slate"}`}>{task.priority}</span>
                  <span className={task.is_overdue ? "dashboard-overdue" : ""}>{task.due_date || "No due date"}</span>
                </div>
              </article>
            ))}
            {!loading && tasks.length === 0 && (
              <div className="dashboard-empty-state">
                <CheckSquare size={20} />
                <p>No open tasks yet. New work will appear here when assigned.</p>
              </div>
            )}
            {loading && <div className="dashboard-empty-state">Loading work records…</div>}
          </div>
        </div>

        <div className="panel-card dashboard-attendance-card">
          <div className="panel-card-header">
            <div><h2>Today's Attendance</h2><p>Your live attendance session.</p></div>
          </div>
          <div className="dashboard-attendance-content">
            <div className="dashboard-attendance-icon"><Clock size={23} /></div>
            <strong>
              {attendanceLoading
                ? "Loading attendance…"
                : todayAttendance?.checked_out
                  ? "Workday completed"
                  : todayAttendance?.checked_in
                    ? "Checked in"
                    : "Not checked in"}
            </strong>
            <span>
              {todayAttendance?.record?.check_in_time
                ? `Check-in ${todayAttendance.record.check_in_time}${todayAttendance?.record?.check_out_time ? ` · Check-out ${todayAttendance.record.check_out_time}` : ""}`
                : "Check in from the attendance page to start your record."}
            </span>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setActiveMenu("Attendance")}>
              <Calendar size={14} /><span>Open attendance</span>
            </button>
          </div>
        </div>
      </section>

      <div className="dashboard-quick-links">
        <button type="button" className="btn btn-secondary" onClick={() => setActiveMenu("My Work")}><CheckSquare size={16} />My Work</button>
        <button type="button" className="btn btn-secondary" onClick={() => setActiveMenu("Team Chat")}><ArrowRight size={16} />Team Chat</button>
      </div>
    </div>
  );
}

export default DashboardOverview;
