import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import Attendance from "./Attendance";
import MyWork from "./MyWork";
import TeamChat from "./TeamChat";
import AdminStaff from "./AdminStaff";
import {
  LayoutDashboard,
  Clock,
  CheckSquare,
  MessageSquare,
  Activity,
  LogOut,
  Menu,
  X,
  ChevronLeft,
  ChevronRight,
  Calendar,
  Users,
} from "lucide-react";
import DashboardOverview from "./DashboardOverview";

function StaffDashboard({ initialTab = "Dashboard" }) {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  const [activeMenu, setActiveMenu] = useState(initialTab);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [unreadChatCount, setUnreadChatCount] = useState(0);

  // Real today attendance state from database
  const [todayAttendance, setTodayAttendance] = useState(null);
  const [attendanceLoading, setAttendanceLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;
    async function loadTodayAttendance() {
      try {
        const res = await api.get("/api/attendance/today");
        if (isMounted) {
          setTodayAttendance(res.data);
        }
      } catch (err) {
        console.error("Failed to load today's attendance in dashboard:", err);
      } finally {
        if (isMounted) {
          setAttendanceLoading(false);
        }
      }
    }

    if (activeMenu === "Dashboard") {
      loadTodayAttendance();
    }

    return () => {
      isMounted = false;
    };
  }, [activeMenu]);

  useEffect(() => {
    if (!user?.id) return undefined;

    let active = true;
    const refreshUnreadCount = async () => {
      try {
        const response = await api.get("/api/chat/unread-count");
        if (active) setUnreadChatCount(response.data.total || 0);
      } catch (error) {
        if (active) console.error("Failed to load unread chat count:", error);
      }
    };
    const handleUnreadUpdate = () => refreshUnreadCount();
    refreshUnreadCount();
    window.addEventListener("chat:unread-updated", handleUnreadUpdate);
    const intervalId = window.setInterval(refreshUnreadCount, 30_000);

    return () => {
      active = false;
      window.removeEventListener("chat:unread-updated", handleUnreadUpdate);
      window.clearInterval(intervalId);
    };
  }, [user?.id]);

  useEffect(() => {
    if (initialTab) {
      setActiveMenu(initialTab);
    }
  }, [initialTab]);

  const menuItems = [
    { name: "Dashboard", icon: LayoutDashboard },
    { name: "Attendance", icon: Clock },
    { name: "My Work", icon: CheckSquare },
    { name: "Team Chat", icon: MessageSquare },
  ];
  if (isAdmin) {
    menuItems.push({ name: "Staff Management", icon: Users });
  }

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  const getInitials = (name) => {
    if (!name) return "SA";
    const parts = name.trim().split(" ");
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return name.slice(0, 2).toUpperCase();
  };

  const formatRoleTitle = (r) => {
    if (!r) return "Associate";
    switch (r.toLowerCase()) {
      case "admin":
        return "Practice Partner / Admin";
      case "manager":
        return "Audit & Tax Manager";
      case "staff":
      default:
        return "Tax & Audit Associate";
    }
  };

  const displayName = user?.name || "Staff Member";
  const displayRole = formatRoleTitle(user?.role);

  const renderContent = () => {
    if (activeMenu === "Staff Management" && isAdmin) {
      return <AdminStaff />;
    }

    if (activeMenu === "Attendance") {
      return <Attendance />;
    }

    if (activeMenu === "My Work") {
      return <MyWork />;
    }

    if (activeMenu === "Team Chat") {
      return <TeamChat />;
    }

    return (
      <DashboardOverview
        user={user}
        isAdmin={isAdmin}
        todayAttendance={todayAttendance}
        attendanceLoading={attendanceLoading}
        setActiveMenu={setActiveMenu}
      />
    );
  };

  return (
    <div className="staff-portal-shell">
      {/* COLLAPSIBLE SIDEBAR */}
      <aside
        className={`portal-sidebar ${sidebarCollapsed ? "collapsed" : ""} ${
          mobileSidebarOpen ? "mobile-open" : ""
        }`}
      >
        <div className="sidebar-header">
          <div className="sidebar-brand-wrap">
            <div className="brand-emblem brand-emblem-logo" style={{ width: 34, height: 34 }}>
              <img src="/smart-audit-circle.png" alt="Smart Audit" className="brand-emblem-image" />
            </div>
            {!sidebarCollapsed && (
              <div className="brand-titles">
                <span className="brand-firm-name">Aravind &amp; Associates</span>
                <span className="brand-firm-tag">Smart Associate</span>
              </div>
            )}
          </div>

          <button
            className="sidebar-toggle-btn"
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            title={sidebarCollapsed ? "Expand Sidebar" : "Collapse Sidebar"}
          >
            {sidebarCollapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
          </button>
        </div>

        {/* STAFF MEMBER PROFILE IN SIDEBAR */}
        <div className="sidebar-user-card">
          <div className="user-avatar-circle">
            {getInitials(displayName)}
            <span className="status-online-dot"></span>
          </div>
          {!sidebarCollapsed && (
            <div className="user-info-text">
              <strong>{displayName}</strong>
              <span>{displayRole}</span>
            </div>
          )}
        </div>

        {/* SIDEBAR NAVIGATION MENU */}
        <nav className="sidebar-nav">
          {!sidebarCollapsed && (
            <span className="sidebar-section-title">Operations Portal</span>
          )}

          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeMenu === item.name;
            return (
              <button
                key={item.name}
                className={`sidebar-nav-btn ${isActive ? "active" : ""}`}
                onClick={() => {
                  setActiveMenu(item.name);
                  setMobileSidebarOpen(false);
                }}
                title={sidebarCollapsed ? item.name : undefined}
              >
                <Icon size={18} />
                {!sidebarCollapsed && <span>{item.name}</span>}
                {item.name === "Team Chat" && unreadChatCount > 0 && (
                  <span className="chat-unread-badge" aria-label={`${unreadChatCount} unread messages`}>
                    {unreadChatCount > 99 ? "99+" : unreadChatCount}
                  </span>
                )}
              </button>
            );
          })}

          {!sidebarCollapsed && (
            <span className="sidebar-section-title" style={{ marginTop: "16px" }}>
              System &amp; Diagnostics
            </span>
          )}

          <Link
            to="/backend-test"
            className="sidebar-nav-btn"
            title={sidebarCollapsed ? "Server Diagnostics" : undefined}
          >
            <Activity size={18} />
            {!sidebarCollapsed && <span>API Diagnostics</span>}
          </Link>
        </nav>

        {/* SIDEBAR FOOTER & LOGOUT */}
        <div className="sidebar-footer">
          <button
            className="logout-nav-btn"
            onClick={handleLogout}
            title={sidebarCollapsed ? "Sign Out" : undefined}
          >
            <LogOut size={17} />
            {!sidebarCollapsed && <span>Sign Out</span>}
          </button>
        </div>
      </aside>

      {/* MAIN VIEWPORT */}
      <div className="portal-main-wrapper">
        {/* TOPBAR */}
        <header className="portal-topbar">
          <div className="topbar-left">
            <button
              className="topbar-mobile-toggle"
              onClick={() => setMobileSidebarOpen(!mobileSidebarOpen)}
              aria-label="Toggle Mobile Sidebar"
            >
              {mobileSidebarOpen ? <X size={22} /> : <Menu size={22} />}
            </button>

            <div className="topbar-breadcrumb">
              <span>Portal</span>
              <span>/</span>
              <strong>{activeMenu}</strong>
            </div>
          </div>

          <div className="topbar-right">
            <div className="topbar-date-pill">
              <Calendar size={14} color="var(--primary-blue)" />
              <span>{new Date().toLocaleDateString(undefined, { weekday: "long", day: "2-digit", month: "long", year: "numeric" })}</span>
            </div>

            <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
              <div
                className="user-avatar-circle"
                style={{ width: 34, height: 34, fontSize: "12px" }}
                title={`${displayName} (${displayRole})`}
              >
                {getInitials(displayName)}
              </div>
            </div>
          </div>
        </header>

        {/* CONTENT VIEWPORT */}
        <main className="portal-content-body">
          {renderContent()}
        </main>
      </div>
    </div>
  );
}

export default StaffDashboard;