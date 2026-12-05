import { useCallback, useEffect, useMemo, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  Download,
  Loader2,
  Pencil,
  Plus,
  RefreshCw,
  ShieldCheck,
  Users,
  X,
} from "lucide-react";
import api, { getApiErrorMessage } from "../services/api";

const localDate = (date) => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
};

const newAccount = {
  name: "",
  user_id: "",
  email: "",
  password: "",
  role: "staff",
  is_active: true,
};

function AdminStaff() {
  const today = localDate(new Date());
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(newAccount);
  const [startDate, setStartDate] = useState(`${today.slice(0, 7)}-01`);
  const [endDate, setEndDate] = useState(today);
  const [reportStaffId, setReportStaffId] = useState("");
  const [reportEmployee, setReportEmployee] = useState(null);
  const [reportPendingTasks, setReportPendingTasks] = useState([]);
  const [reportStartDate, setReportStartDate] = useState(`${today.slice(0, 7)}-01`);
  const [reportEndDate, setReportEndDate] = useState(today);
  const [reportRecords, setReportRecords] = useState([]);
  const [reportLoading, setReportLoading] = useState(false);
  const [reportExporting, setReportExporting] = useState(false);
  const [reportError, setReportError] = useState("");
  const [userIdFilter, setUserIdFilter] = useState("");
  const [userIdSort, setUserIdSort] = useState("asc");

  const loadEmployees = useCallback(async () => {
    try {
      const response = await api.get("/api/admin/staff");
      setEmployees(response.data.employees || []);
      setError("");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
    }
  }, [setLoading, setError, setEmployees]);

  useEffect(() => {
    loadEmployees();
  }, [loadEmployees]);

  const filteredEmployees = useMemo(() => employees
    .filter((person) => (person.user_id || "").toLowerCase().includes(userIdFilter.trim().toLowerCase()))
    .sort((left, right) => {
      const comparison = (left.user_id || "").localeCompare(right.user_id || "", undefined, {
        sensitivity: "base",
      });
      return userIdSort === "asc" ? comparison : -comparison;
    }), [employees, userIdFilter, userIdSort]);

  const openCreateForm = () => {
    setEditingId(null);
    setForm(newAccount);
    setIsFormOpen(true);
    setError("");
    setNotice("");
  };

  const openEditForm = (account) => {
    setEditingId(account.id);
    setIsFormOpen(true);
    setForm({
      name: account.name,
      user_id: account.user_id || "",
      email: account.email || "",
      password: "",
      role: account.role,
      is_active: account.is_active,
    });
    setError("");
    setNotice("");
  };

  const closeForm = () => {
    if (!saving) {
      setIsFormOpen(false);
      setEditingId(null);
      setForm(newAccount);
    }
  };

  const updateField = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const saveAccount = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");

    const payload = {
      name: form.name.trim(),
      user_id: form.user_id.trim(),
      role: form.role,
      email: form.email.trim() || null,
    };
    if (form.password) payload.password = form.password;
    if (editingId) payload.is_active = form.is_active;

    try {
      if (editingId) {
        await api.patch(`/api/admin/staff/${editingId}`, payload);
        setNotice("Staff account updated.");
      } else {
        await api.post("/api/admin/staff", payload);
        setNotice("Staff account created.");
      }
      setIsFormOpen(false);
      setEditingId(null);
      setForm(newAccount);
      await loadEmployees();
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setSaving(false);
    }
  };

  const exportReport = async (event) => {
    event.preventDefault();
    setExporting(true);
    setError("");
    setNotice("");
    try {
      const selectedStaff = employees.find((person) => String(person.id) === reportStaffId);
      const reportUrl = selectedStaff
        ? `/api/admin/staff/${selectedStaff.id}/report.csv`
        : "/api/admin/reports.csv";
      const response = await api.get(reportUrl, {
        params: { start_date: startDate, end_date: endDate },
        responseType: "blob",
      });
      const downloadUrl = URL.createObjectURL(
        new Blob([response.data], { type: "text/csv;charset=utf-8" }),
      );
      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = selectedStaff
        ? `staff-audit-${selectedStaff.user_id}-${startDate}-to-${endDate}.csv`
        : `staff-audit-${startDate}-to-${endDate}.csv`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
      setNotice(selectedStaff
        ? `Audit report downloaded for ${selectedStaff.user_id}.`
        : "Audit report downloaded for all staff.");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setExporting(false);
    }
  };

  const loadIndividualReport = async (person = reportEmployee, from = reportStartDate, through = reportEndDate) => {
    if (!person) return;
    setReportLoading(true);
    setReportError("");
    try {
      const response = await api.get(`/api/admin/staff/${person.id}/report`, {
        params: { start_date: from, end_date: through },
      });
      setReportRecords(response.data.records || []);
      setReportPendingTasks(response.data.pending_tasks || []);
    } catch (requestError) {
      setReportError(getApiErrorMessage(requestError));
      setReportRecords([]);
      setReportPendingTasks([]);
    } finally {
      setReportLoading(false);
    }
  };

  const openIndividualReport = (person) => {
    setReportEmployee(person);
    setReportStartDate(`${today.slice(0, 7)}-01`);
    setReportEndDate(today);
    setReportRecords([]);
    setReportPendingTasks([]);
    setReportError("");
    loadIndividualReport(person, `${today.slice(0, 7)}-01`, today);
  };

  const downloadIndividualReport = async () => {
    if (!reportEmployee) return;
    setReportExporting(true);
    setReportError("");
    try {
      const response = await api.get(`/api/admin/staff/${reportEmployee.id}/report.csv`, {
        params: { start_date: reportStartDate, end_date: reportEndDate },
        responseType: "blob",
      });
      const downloadUrl = URL.createObjectURL(
        new Blob([response.data], { type: "text/csv;charset=utf-8" }),
      );
      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = `staff-audit-${reportEmployee.user_id}-${reportStartDate}-to-${reportEndDate}.csv`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
    } catch (requestError) {
      setReportError(getApiErrorMessage(requestError));
    } finally {
      setReportExporting(false);
    }
  };

  const formatMinutes = (minutes) => `${Math.floor(minutes / 60)}h ${minutes % 60}m`;

  const activeCount = employees.filter((person) => person.is_active).length;
  const refreshEmployees = () => {
    setLoading(true);
    loadEmployees();
  };

  return (
    <div className="staff-admin-page">
      <div className="module-header">
        <div className="module-title">
          <div className="staff-admin-eyebrow">
            <ShieldCheck size={14} />
            <span>ADMINISTRATION</span>
          </div>
          <h1>Staff &amp; Audit Management</h1>
          <p>Manage staff access and export attendance, work logs, and completed tasks.</p>
        </div>
        <button type="button" className="btn btn-primary" onClick={openCreateForm}>
          <Plus size={16} />
          <span>Add staff account</span>
        </button>
      </div>

      {error && (
        <div className="staff-admin-alert error" role="alert">
          <AlertCircle size={17} />
          <span>{error}</span>
          <button type="button" className="btn btn-secondary btn-sm" onClick={loadEmployees}>
            <RefreshCw size={14} />
            Retry
          </button>
        </div>
      )}
      {notice && (
        <div className="staff-admin-alert success" role="status">
          <CheckCircle2 size={17} />
          <span>{notice}</span>
        </div>
      )}

      <section className="staff-admin-report-card">
        <div className="staff-admin-section-heading">
          <div className="staff-admin-section-icon"><Download size={18} /></div>
          <div>
            <h2>Download audit report</h2>
            <p>Download reports for all staff or select a User ID for an individual audit report.</p>
          </div>
        </div>
        <form className="staff-admin-report-form" onSubmit={exportReport}>
          <label className="form-group">
            <span className="form-label">From</span>
            <input
              className="form-input"
              type="date"
              value={startDate}
              max={endDate || undefined}
              onChange={(event) => setStartDate(event.target.value)}
              required
            />
          </label>
          <label className="form-group">
            <span className="form-label">Through</span>
            <input
              className="form-input"
              type="date"
              value={endDate}
              min={startDate || undefined}
              max={today}
              onChange={(event) => setEndDate(event.target.value)}
              required
            />
          </label>
          <label className="form-group">
            <span className="form-label">Staff User ID</span>
            <select
              className="form-input"
              value={reportStaffId}
              onChange={(event) => setReportStaffId(event.target.value)}
              disabled={loading || employees.length === 0}
            >
              <option value="">All staff</option>
              {[...employees]
                .sort((left, right) => (left.user_id || "").localeCompare(right.user_id || ""))
                .map((person) => (
                  <option key={person.id} value={person.id}>
                    {person.user_id || "No User ID"} — {person.name}
                  </option>
                ))}
            </select>
          </label>
          <button type="submit" className="btn btn-primary" disabled={exporting || loading}>
            {exporting ? <Loader2 className="spin" size={16} /> : <Download size={16} />}
            <span>{exporting ? "Preparing report..." : "Download CSV report"}</span>
          </button>
        </form>
      </section>

      <section className="staff-admin-accounts-card">
        <div className="staff-admin-section-heading">
          <div className="staff-admin-section-icon"><Users size={18} /></div>
          <div>
            <h2>Staff accounts</h2>
            <p>{activeCount} active of {employees.length} accounts</p>
          </div>
          <button
            type="button"
            className="btn btn-secondary btn-sm staff-admin-refresh"
            onClick={refreshEmployees}
            disabled={loading}
            aria-label="Refresh staff accounts"
          >
            <RefreshCw size={15} />
            Refresh
          </button>
        </div>

        {loading ? (
          <div className="staff-admin-state"><Loader2 className="spin" size={20} /> Loading staff accounts...</div>
        ) : employees.length === 0 ? (
          <div className="staff-admin-state">No staff accounts found.</div>
        ) : (
          <>
          <div className="staff-admin-filter-controls">
            <label className="form-group">
              <span className="form-label">Filter by User ID</span>
              <input
                className="form-input"
                type="search"
                value={userIdFilter}
                onChange={(event) => setUserIdFilter(event.target.value)}
                placeholder="Search a specific User ID"
              />
            </label>
            <label className="form-group">
              <span className="form-label">Sort User IDs</span>
              <select className="form-input" value={userIdSort} onChange={(event) => setUserIdSort(event.target.value)}>
                <option value="asc">A to Z</option>
                <option value="desc">Z to A</option>
              </select>
            </label>
          </div>
          {filteredEmployees.length === 0 ? (
            <div className="staff-admin-state">No staff accounts match that User ID.</div>
          ) : (
          <div className="staff-admin-table-wrap">
            <table className="staff-admin-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>User ID</th>
                  <th>Role</th>
                  <th>Access</th>
                  <th><span className="sr-only">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {filteredEmployees.map((person) => (
                  <tr key={person.id}>
                    <td data-label="Name">
                      <button type="button" className="staff-report-link staff-name-report-link" onClick={() => openIndividualReport(person)}>
                        {person.name}
                      </button>
                      {person.email && <span className="staff-admin-email">{person.email}</span>}
                    </td>
                    <td data-label="User ID">
                      {person.user_id
                        ? <button type="button" className="staff-report-link staff-user-id-report-link" onClick={() => openIndividualReport(person)}>{person.user_id}</button>
                        : "—"}
                    </td>
                    <td data-label="Role"><span className={`staff-role-badge ${person.role}`}>{person.role}</span></td>
                    <td data-label="Access">
                      <span className={`staff-access-badge ${person.is_active ? "active" : "inactive"}`}>
                        {person.is_active ? "Active" : "Disabled"}
                      </span>
                    </td>
                    <td className="staff-admin-actions">
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => openEditForm(person)}
                        aria-label={`Edit ${person.name}`}
                      >
                        <Pencil size={14} />
                        Edit
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          )}
          </>
        )}
      </section>

      {isFormOpen && (
        <div className="modal-overlay" onMouseDown={(event) => event.target === event.currentTarget && closeForm()}>
          <section className="modal-dialog staff-admin-modal" role="dialog" aria-modal="true" aria-labelledby="staff-form-title">
            <div className="modal-header">
              <div>
                <h2 id="staff-form-title">{editingId ? "Edit staff account" : "Create staff account"}</h2>
                <p>User IDs and passwords are managed by an administrator.</p>
              </div>
              <button type="button" className="modal-close-btn" onClick={closeForm} aria-label="Close" disabled={saving}>
                <X size={18} />
              </button>
            </div>
            <form onSubmit={saveAccount}>
              <div className="modal-body staff-admin-form-grid">
                <label className="form-group">
                  <span className="form-label">Full name</span>
                  <input className="form-input" value={form.name} onChange={(event) => updateField("name", event.target.value)} minLength={2} maxLength={100} required />
                </label>
                <label className="form-group">
                  <span className="form-label">User ID</span>
                  <input className="form-input" value={form.user_id} onChange={(event) => updateField("user_id", event.target.value)} minLength={3} maxLength={50} pattern="[A-Za-z0-9](?:[A-Za-z0-9._]|-)*" autoComplete="off" required />
                </label>
                <label className="form-group">
                  <span className="form-label">Role</span>
                  <select className="form-input" value={form.role} onChange={(event) => updateField("role", event.target.value)}>
                    <option value="staff">Staff</option>
                    {editingId && form.role === "manager" && <option value="manager">Manager (existing)</option>}
                    <option value="admin">Admin</option>
                  </select>
                </label>
                <label className="form-group">
                  <span className="form-label">Email <span className="staff-admin-optional">Optional</span></span>
                  <input className="form-input" type="email" value={form.email} onChange={(event) => updateField("email", event.target.value)} maxLength={255} autoComplete="email" />
                </label>
                <label className="form-group staff-admin-password-field">
                  <span className="form-label">{editingId ? "New password" : "Password"}</span>
                  <input
                    className="form-input"
                    type="password"
                    value={form.password}
                    onChange={(event) => updateField("password", event.target.value)}
                    minLength={10}
                    maxLength={128}
                    autoComplete="new-password"
                    placeholder={editingId ? "Leave blank to keep current password" : "At least 10 characters"}
                    required={!editingId}
                  />
                </label>
                {editingId && (
                  <label className="staff-admin-active-toggle">
                    <input type="checkbox" checked={form.is_active} onChange={(event) => updateField("is_active", event.target.checked)} />
                    <span>Account can sign in</span>
                  </label>
                )}
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={closeForm} disabled={saving}>Cancel</button>
                <button type="submit" className="btn btn-primary" disabled={saving}>
                  {saving && <Loader2 className="spin" size={15} />}
                  <span>{saving ? "Saving..." : editingId ? "Save changes" : "Create account"}</span>
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      {reportEmployee && (
        <div className="modal-overlay" onMouseDown={(event) => event.target === event.currentTarget && setReportEmployee(null)}>
          <section className="modal-dialog staff-report-modal" role="dialog" aria-modal="true" aria-labelledby="staff-report-title">
            <div className="modal-header">
              <div>
                <h2 id="staff-report-title">Individual staff audit report</h2>
                <p>{reportEmployee.name} · {reportEmployee.user_id} · {reportEmployee.role}</p>
              </div>
              <div className="staff-report-header-actions">
                <button type="button" className="btn btn-primary btn-sm" onClick={downloadIndividualReport} disabled={reportLoading || reportExporting}>
                  {reportExporting ? <Loader2 className="spin" size={15} /> : <Download size={15} />}
                  <span>{reportExporting ? "Preparing..." : "Download CSV"}</span>
                </button>
                <button type="button" className="modal-close-btn" onClick={() => setReportEmployee(null)} aria-label="Close report">
                  <X size={18} />
                </button>
              </div>
            </div>
            <form className="staff-report-filters" onSubmit={(event) => { event.preventDefault(); loadIndividualReport(); }}>
              <label className="form-group">
                <span className="form-label">From</span>
                <input className="form-input" type="date" value={reportStartDate} max={reportEndDate || undefined} onChange={(event) => setReportStartDate(event.target.value)} required />
              </label>
              <label className="form-group">
                <span className="form-label">Through</span>
                <input className="form-input" type="date" value={reportEndDate} min={reportStartDate || undefined} max={today} onChange={(event) => setReportEndDate(event.target.value)} required />
              </label>
              <button type="submit" className="btn btn-primary" disabled={reportLoading}>
                {reportLoading ? <Loader2 className="spin" size={15} /> : <RefreshCw size={15} />}
                <span>{reportLoading ? "Loading…" : "Load report"}</span>
              </button>
            </form>
            {reportError && <div className="staff-admin-alert error" role="alert">{reportError}</div>}
            <div className="staff-report-results">
              {reportPendingTasks.length > 0 && (
                <section className="staff-report-pending">
                  <h3>Pending tasks</h3>
                  <ul>
                    {reportPendingTasks.map((task, index) => (
                      <li key={`${task.title}-${index}`}>
                        <strong>{task.title}</strong>
                        <span>{task.status}{task.due_date ? ` · Due ${task.due_date}` : ""}</span>
                        {task.description && <p>{task.description}</p>}
                      </li>
                    ))}
                  </ul>
                </section>
              )}
              {reportLoading ? (
                <div className="staff-admin-state"><Loader2 className="spin" size={20} /> Loading staff history…</div>
              ) : reportRecords.length === 0 && reportPendingTasks.length === 0 && !reportError ? (
                <div className="staff-admin-state">No attendance, work, or completed-task records in this date range.</div>
              ) : reportRecords.length > 0 ? (
                <div className="staff-admin-table-wrap">
                  <table className="staff-admin-table staff-report-table">
                    <thead>
                      <tr><th>Date</th><th>Check-in</th><th>Check-out</th><th>Attendance hours</th><th>Logged work</th><th>Work done</th><th>Completed tasks</th></tr>
                    </thead>
                    <tbody>
                      {reportRecords.map((record) => (
                        <tr key={record.date}>
                          <td data-label="Date">{record.date}</td>
                          <td data-label="Check-in">{record.attendance?.check_in_time || "—"}</td>
                          <td data-label="Check-out">{record.attendance?.check_out_time || "—"}</td>
                          <td data-label="Attendance hours">{formatMinutes(record.attendance_minutes)}</td>
                          <td data-label="Logged work">{formatMinutes(record.work_minutes)}</td>
                          <td data-label="Work done">{record.work_done.length ? record.work_done.join("; ") : "—"}</td>
                          <td data-label="Completed tasks">{record.completed_tasks.length ? record.completed_tasks.join("; ") : "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : null}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export default AdminStaff;
