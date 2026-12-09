"use client";

import { useEffect, useMemo, useState } from "react";
import { Activity, ArrowUpRight, Banknote, Check, ChevronRight, ClipboardCheck, Headphones, LayoutDashboard, LogOut, MapPinned, Package, RefreshCw, Search, ShieldCheck, Truck, Users, X } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
const nav = [
  ["overview", "Command center", LayoutDashboard], ["orders", "Orders & dispatch", Package], ["riders", "Riders", Truck], ["customers", "Customers", Users], ["kyc", "KYC review", ClipboardCheck], ["payments", "Payments & COD", Banknote], ["support", "Support inbox", Headphones], ["reports", "Reports", Activity],
];

function money(value) { return `₹${Number(value || 0).toLocaleString("en-IN", { maximumFractionDigits: 0 })}`; }
function time(value) { return value ? new Date(value).toLocaleString("en-IN", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }) : "—"; }
function Status({ value }) { return <span className={`status status-${String(value).replaceAll("_", "-")}`}><i />{String(value).replaceAll("_", " ")}</span>; }

export default function AdminHome() {
  const [token, setToken] = useState(null), [tab, setTab] = useState("overview"), [data, setData] = useState({}), [status, setStatus] = useState("Loading operations data…"), [query, setQuery] = useState(""), [email, setEmail] = useState(""), [password, setPassword] = useState(""), [totp, setTotp] = useState("");

  useEffect(() => {
    const stored = window.localStorage.getItem("weload24_admin_token");
    setToken(stored);
  }, []);

  async function request(path, options = {}) {
    const response = await fetch(`${API}${path}`, { ...options, headers: { ...(options.headers || {}), Authorization: `Bearer ${token}`, "Content-Type": "application/json" } });
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(body.detail || "Request failed");
    return body;
  }

  async function load(path, key = tab) {
    setStatus("Refreshing…");
    try { const value = await request(path); setData((old) => ({ ...old, [key]: value })); setStatus("Live · refreshed just now"); }
    catch (error) { setStatus(error.message); }
  }

  useEffect(() => {
    if (!token) return;
    const paths = { overview: ["/admin/overview", "overview"], orders: ["/admin/orders", "orders"], riders: ["/admin/riders", "riders"], customers: ["/admin/customers", "customers"], kyc: ["/admin/kyc", "kyc"], payments: ["/admin/payments", "payments"], support: ["/admin/support", "support"], reports: ["/admin/reports", "reports"] };
    load(...paths[tab]);
  }, [token, tab]);

  async function login(event) {
    event.preventDefault(); setStatus("Signing in…");
    try {
      const response = await fetch(`${API}/admin/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password, ...(totp ? { totp_code: totp } : {}) }) });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "Admin login failed");
      if (body.requires_2fa) { setStatus("Enter your 2FA code and submit again."); return; }
      window.localStorage.setItem("weload24_admin_token", body.access_token); setToken(body.access_token);
    } catch (error) { setStatus(error.message); }
  }

  function signOut() { window.localStorage.removeItem("weload24_admin_token"); setToken(null); }
  function filtered(rows = []) { return rows.filter((row) => JSON.stringify(row).toLowerCase().includes(query.toLowerCase())); }

  if (!token) return <main className="auth-shell"><div className="auth-glow" /><section className="auth-card"><div className="brand-mark">WL<span>24</span></div><p className="eyebrow">OPERATIONS CONTROL CENTER</p><h1>Move the city<br /><em>with confidence.</em></h1><p className="muted">Secure access to orders, riders, customers, money and support.</p><form onSubmit={login}><label>Email<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="ops@weload24.com" required /></label><label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Your admin password" required /></label><label>2FA code <small>(optional until enabled)</small><input inputMode="numeric" value={totp} onChange={(e) => setTotp(e.target.value)} placeholder="••••••" /></label><button className="primary-btn" type="submit">Enter operations <ArrowUpRight size={17} /></button></form><p className="login-status">{status}</p></section></main>;

  const overview = data.overview || {};
  const title = nav.find((item) => item[0] === tab)?.[1] || "Command center";
  return <main className="app-shell">
    <aside className="sidebar"><div className="brand"><div className="brand-mark">WL<span>24</span></div><div><strong>WeLoad</strong><small>OPERATIONS</small></div></div><div className="live-indicator"><i /> SYSTEMS OPERATIONAL</div><nav>{nav.map(([key, label, Icon]) => <button className={tab === key ? "nav-item active" : "nav-item"} key={key} onClick={() => { setTab(key); setQuery(""); }}><Icon size={17} /><span>{label}</span>{key === "kyc" && overview.pending_kyc > 0 && <b>{overview.pending_kyc}</b>}</button>)}</nav><div className="sidebar-foot"><div className="admin-avatar">AS</div><div><strong>Aiwan IT Solution</strong><small>Administrator</small></div><button aria-label="Sign out" onClick={signOut}><LogOut size={16} /></button></div></aside>
    <section className="workspace"><header className="workspace-head"><div><p className="eyebrow">WELOAD24 / {tab.toUpperCase()}</p><h1>{title}</h1><p className="muted">Real-time business control for Noida & Delhi NCR.</p></div><div className="head-actions"><span className="last-sync"><i />{status}</span><button className="icon-btn" aria-label="Refresh" onClick={() => { const path = tab === "overview" ? "/admin/overview" : `/admin/${tab}`; load(path, tab); }}><RefreshCw size={17} /></button><button className="profile-chip" onClick={signOut}><span>AS</span><strong>Admin</strong></button></div></header>
      {tab !== "overview" && tab !== "reports" && <div className="toolbar"><div className="search"><Search size={16} /><input aria-label="Search records" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={`Search ${title.toLowerCase()}…`} /></div><button className="filter-btn">All statuses <ChevronRight size={15} /></button></div>}
      {tab === "overview" && <Overview overview={overview} onOpen={setTab} />}
      {tab === "orders" && <Orders rows={filtered(data.orders)} />}
      {tab === "riders" && <Riders rows={filtered(data.riders)} />}
      {tab === "customers" && <Customers rows={filtered(data.customers)} />}
      {tab === "kyc" && <Kyc rows={filtered(data.kyc)} token={token} onRefresh={() => load("/admin/kyc", "kyc")} />}
      {tab === "payments" && <Payments rows={filtered(data.payments)} />}
      {tab === "support" && <Support rows={filtered(data.support)} />}
      {tab === "reports" && <Reports report={data.reports || {}} />}
    </section>
  </main>;
}

function Overview({ overview, onOpen }) { const metrics = [["Active orders", overview.orders?.active || 0, "orders", Package, "#f26c28"], ["Online riders", overview.riders?.online || 0, "riders", Truck, "#2477b7"], ["Pending KYC", overview.pending_kyc || 0, "kyc", ClipboardCheck, "#c48022"], ["Open support", overview.support_open || 0, "support", Headphones, "#4f8d72"]]; return <><section className="metric-grid">{metrics.map(([label, value, key, Icon, color], i) => <button className="metric-card" key={label} onClick={() => onOpen(key)} style={{ "--accent": color }}><div className="metric-top"><span>{label}</span><Icon size={18} /></div><strong>{value.toLocaleString("en-IN")}</strong><small><ArrowUpRight size={13} /> Live from MySQL</small><div className={`spark spark-${i}`} /></button>)}</section><section className="dashboard-grid"><article className="panel dispatch-panel"><div className="panel-head"><div><p className="eyebrow">LIVE OPERATIONS</p><h2>Dispatch pulse</h2></div><span className="live-pill"><i /> LIVE</span></div><div className="pulse-map"><div className="map-grid" /><div className="route route-a" /><div className="route route-b" /><div className="pulse-dot dot-a" /><div className="pulse-dot dot-b" /><div className="pulse-dot dot-c" /><div className="map-label label-a">Sector 62</div><div className="map-label label-b">Sector 18</div><div className="map-center">WL24</div></div><div className="dispatch-footer"><span><b>{overview.riders?.online || 0}</b> riders online</span><span><b>{overview.orders?.active || 0}</b> active trips</span><button onClick={() => onOpen("orders")}>Open dispatch <ArrowUpRight size={14} /></button></div></article><article className="panel snapshot-panel"><div className="panel-head"><div><p className="eyebrow">BUSINESS SNAPSHOT</p><h2>Today at a glance</h2></div><Activity size={18} className="muted-icon" /></div><div className="snapshot-row"><span>Customers</span><strong>{overview.customers || 0}</strong></div><div className="snapshot-row"><span>Payments pending</span><strong>{overview.payments_pending || 0}</strong></div><div className="snapshot-row"><span>Support waiting</span><strong>{overview.support_open || 0}</strong></div><div className="snapshot-row emphasis"><span>System health</span><strong><i /> Healthy</strong></div></article></section><section className="quick-grid"><button onClick={() => onOpen("kyc")}><ClipboardCheck /><span><b>Review KYC</b><small>Approve rider documents</small></span><ChevronRight /></button><button onClick={() => onOpen("payments")}><Banknote /><span><b>Reconcile money</b><small>COD and online settlement</small></span><ChevronRight /></button><button onClick={() => onOpen("support")}><Headphones /><span><b>Support inbox</b><small>Resolve customer issues</small></span><ChevronRight /></button></section></>; }

function Table({ children, headers }) { return <div className="table-wrap"><table><thead><tr>{headers.map((header) => <th key={header}>{header}</th>)}</tr></thead><tbody>{children}</tbody></table></div>; }
function Empty({ label = "No records found" }) { return <div className="empty-state"><Package size={28} /><strong>{label}</strong><span>New activity will appear here automatically.</span></div>; }
function Orders({ rows = [] }) { return <article className="panel table-panel"><PanelHeading eyebrow="ORDER CONTROL" title="All deliveries" count={rows.length} /><Table headers={["Order", "Status", "Vehicle", "Payment", "Fare", "Created"]}>{rows.length ? rows.map((row) => <tr key={row.id}><td><strong>#{row.id.slice(0, 8).toUpperCase()}</strong><small>{row.customer_id?.slice(0, 8)}</small></td><td><Status value={row.status} /></td><td>{row.vehicle_type}</td><td>{row.payment_method}</td><td>{money(row.fare)}</td><td>{time(row.created_at)}</td></tr>) : <tr><td colSpan="6"><Empty /></td></tr>}</Table></article>; }
function Riders({ rows = [] }) { return <article className="panel table-panel"><PanelHeading eyebrow="RIDER NETWORK" title="Rider fleet" count={rows.length} /><Table headers={["Rider", "KYC", "Availability", "Location", "City"]}>{rows.length ? rows.map((row) => <tr key={row.id}><td><strong>{row.name || "Unnamed rider"}</strong><small>{row.phone}</small></td><td><Status value={row.kyc_status} /></td><td><Status value={row.online ? "online" : "offline"} /></td><td>{row.location_ready ? "Ready" : "Not ready"}</td><td>{row.city}</td></tr>) : <tr><td colSpan="5"><Empty /></td></tr>}</Table></article>; }
function Customers({ rows = [] }) { return <article className="panel table-panel"><PanelHeading eyebrow="CUSTOMER BASE" title="Customers" count={rows.length} /><Table headers={["Customer", "Phone", "Email", "Account", "Joined"]}>{rows.length ? rows.map((row) => <tr key={row.id}><td><strong>{row.name || "Customer"}</strong></td><td>{row.phone}</td><td>{row.email || "—"}</td><td><Status value={row.active ? "active" : "suspended"} /></td><td>{time(row.created_at)}</td></tr>) : <tr><td colSpan="5"><Empty /></td></tr>}</Table></article>; }
function Kyc({ rows = [], token, onRefresh }) { const [busy, setBusy] = useState(""); async function decide(id, status) { setBusy(id); await fetch(`${API}/admin/kyc/${id}/decision`, { method: "POST", headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: JSON.stringify({ status, reason: status === "approved" ? "Approved by operations" : "Needs manual correction" }) }); setBusy(""); onRefresh(); } return <article className="panel table-panel"><PanelHeading eyebrow="COMPLIANCE" title="Rider KYC review" count={rows.length} /><Table headers={["Applicant", "Status", "Phone", "Submitted", "Decision"]}>{rows.length ? rows.map((row) => <tr key={row.id}><td><strong>{row.name || "Rider applicant"}</strong><small>{row.rider_id?.slice(0, 8)}</small></td><td><Status value={row.status} /></td><td>{row.phone}</td><td>{time(row.created_at)}</td><td className="row-actions"><button aria-label="Approve KYC" disabled={busy === row.id} className="action approve" onClick={() => decide(row.id, "approved")}><Check size={15} /></button><button aria-label="Request correction" disabled={busy === row.id} className="action reject" onClick={() => decide(row.id, "correction_required")}><X size={15} /></button></td></tr>) : <tr><td colSpan="5"><Empty label="KYC queue is clear" /></td></tr>}</Table></article>; }
function Payments({ rows = [] }) { return <article className="panel table-panel"><PanelHeading eyebrow="MONEY MOVEMENT" title="Payments & COD ledger" count={rows.length} /><Table headers={["Payment", "Order", "Method", "Status", "Amount", "Created"]}>{rows.length ? rows.map((row) => <tr key={row.id}><td><strong>#{row.id.slice(0, 8).toUpperCase()}</strong></td><td>{row.order_id?.slice(0, 8)}</td><td>{row.method}</td><td><Status value={row.status} /></td><td>{money(row.amount)}</td><td>{time(row.created_at)}</td></tr>) : <tr><td colSpan="6"><Empty /></td></tr>}</Table></article>; }
function Support({ rows = [] }) { return <article className="panel table-panel"><PanelHeading eyebrow="CUSTOMER CARE" title="Support inbox" count={rows.length} /><Table headers={["Subject", "Priority", "Status", "Order", "Created"]}>{rows.length ? rows.map((row) => <tr key={row.id}><td><strong>{row.subject}</strong><small>{row.requester_id?.slice(0, 8)}</small></td><td><Status value={row.priority} /></td><td><Status value={row.status} /></td><td>{row.order_id?.slice(0, 8) || "—"}</td><td>{time(row.created_at)}</td></tr>) : <tr><td colSpan="5"><Empty label="No support tickets" /></td></tr>}</Table></article>; }
function Reports({ report }) { const values = [["Gross revenue", money(report.gross_revenue), "Collected online"], ["COD outstanding", money(report.cod_outstanding), "Needs remittance"], ["Delivered orders", report.delivered_orders || 0, "Completed trips"], ["Cancelled orders", report.cancelled_orders || 0, "Review reasons"]]; return <section className="report-grid">{values.map(([label, value, note]) => <article className="panel report-card" key={label}><p className="eyebrow">{label}</p><strong>{value}</strong><span>{note}</span><div className="report-line"><i /></div></article>)}<article className="panel report-wide"><div className="panel-head"><div><p className="eyebrow">PERFORMANCE</p><h2>Operational trend</h2></div><span className="muted">Live database aggregates</span></div><div className="bars"><i style={{ height: "42%" }} /><i style={{ height: "62%" }} /><i style={{ height: "51%" }} /><i style={{ height: "78%" }} /><i style={{ height: "68%" }} /><i style={{ height: "88%" }} /><i style={{ height: "74%" }} /></div><div className="bar-labels"><span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span></div></article></section>; }
function PanelHeading({ eyebrow, title, count }) { return <div className="panel-head section-heading"><div><p className="eyebrow">{eyebrow}</p><h2>{title}</h2></div><span className="count-badge">{count} records</span></div>; }
