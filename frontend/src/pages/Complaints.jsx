import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Search, Plus, RefreshCw, UserRound, Clock3 } from 'lucide-react';
import { getTickets, updateTicket, getBusinessAgents } from '../services/api.js';

function initials(name = '') { return name.split(/\s+/).filter(Boolean).slice(0, 2).map(part => part[0]).join('').toUpperCase() || 'C'; }
function formatTime(value) { const date = new Date(value); return Number.isNaN(date.getTime()) ? '' : date.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }); }
function mapTicket(ticket) { return { ...ticket, customer: ticket.customer_name, id: `RX-${String(ticket.id).slice(0, 8).toUpperCase()}`, rawId: ticket.id, time: formatTime(ticket.created_at), initials: initials(ticket.customer_name), channel: ticket.channel || 'Dashboard' }; }

export default function Complaints({ businessId, refreshKey = 0, onNewTicket }) {
  const [rows, setRows] = useState([]); const [agents, setAgents] = useState([]);
  const [query, setQuery] = useState(''); const [filter, setFilter] = useState('All');
  const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [updating, setUpdating] = useState('');
  const load = useCallback(async () => {
    if (!businessId) return;
    setLoading(true); setError('');
    try { const [tickets, members] = await Promise.all([getTickets(businessId), getBusinessAgents(businessId)]); setRows(tickets.map(mapTicket)); setAgents(members); }
    catch (err) { setError(err.message || 'Unable to load tickets.'); }
    finally { setLoading(false); }
  }, [businessId]);
  useEffect(() => { load(); }, [load, refreshKey]);
  const filtered = useMemo(() => rows.filter(t => (`${t.id} ${t.customer} ${t.subject}`.toLowerCase().includes(query.toLowerCase())) && (filter === 'All' || t.status === filter)), [rows, query, filter]);
  const counts = useMemo(() => ({ all: rows.length, open: rows.filter(t => t.status === 'Open').length, progress: rows.filter(t => t.status === 'In Progress').length, resolved: rows.filter(t => t.status === 'Resolved').length }), [rows]);
  async function changeTicket(id, payload) {
    setUpdating(id); setError('');
    try { const updated = await updateTicket(businessId, id, payload); setRows(current => current.map(row => row.rawId === id ? mapTicket(updated) : row)); }
    catch (err) { setError(err.message || 'Unable to update ticket.'); }
    finally { setUpdating(''); }
  }
  return <div className="page-content">
    <div className="welcome-row"><div><div className="eyebrow">WORKSPACE / SUPPORT</div><h1>Complaints</h1><p>Manage, prioritise and resolve customer issues.</p></div><button className="new-ticket" onClick={onNewTicket}><Plus size={17}/> New ticket</button></div>
    <div className="complaint-summary"><div><small>All tickets</small><b>{counts.all}</b></div><div><small>Open</small><b>{counts.open}</b></div><div><small>In progress</small><b>{counts.progress}</b></div><div><small>Resolved</small><b>{counts.resolved}</b></div></div>
    {error && <div className="kb-alert error">{error}</div>}
    <section className="panel complaint-list"><div className="list-toolbar"><div className="search-box list-search"><Search size={16}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search complaints..."/></div><select className="filter-select" value={filter} onChange={e => setFilter(e.target.value)}><option>All</option><option>Open</option><option>In Progress</option><option>Pending</option><option>Resolved</option></select><button className="outline-btn" onClick={load} disabled={loading}><RefreshCw size={15}/> Refresh</button></div>
      {loading ? <div className="empty-state">Loading tickets…</div> : <div className="table-responsive"><table className="ticket-table"><thead><tr><th>Customer</th><th>Complaint</th><th>Category</th><th>Priority</th><th>Sentiment</th><th>Status</th><th>Assigned agent</th><th>SLA</th></tr></thead><tbody>{filtered.map(row => <tr key={row.rawId}>
        <td><div className="customer-cell"><div className="avatar avatar-violet">{row.initials}</div><div><strong>{row.customer}</strong><small>{row.id} · {row.time}</small></div></div></td>
        <td><div className="subject-cell"><strong>{row.subject}</strong><small>{row.channel}</small></div></td><td>{row.category}</td>
        <td><span className={`priority priority-${row.priority.toLowerCase()}`}><i/>{row.priority}</span></td>
        <td><span className={`sentiment sentiment-${(row.sentiment || 'Neutral').toLowerCase()}`}>{row.sentiment || 'Neutral'}</span></td>
        <td><select aria-label={`Status for ${row.subject}`} className="ticket-inline-select" disabled={updating === row.rawId} value={row.status} onChange={e => changeTicket(row.rawId, { status: e.target.value })}>{['Open','In Progress','Pending','Resolved'].map(s => <option key={s}>{s}</option>)}</select></td>
        <td><select aria-label={`Agent for ${row.subject}`} className="ticket-inline-select agent-select" disabled={updating === row.rawId} value={row.assigned_to || ''} onChange={e => changeTicket(row.rawId, { assigned_to: e.target.value || null })}><option value="">Unassigned</option>{agents.map(a => <option key={a.id} value={a.id}>{a.name} ({a.role})</option>)}</select></td>
        <td><span className={row.is_overdue ? 'sla-label overdue' : 'sla-label'}><Clock3 size={12}/>{row.is_overdue ? 'Overdue' : row.sla_due_at ? formatTime(row.sla_due_at) : '—'}</span></td>
      </tr>)}</tbody></table>{filtered.length === 0 && <div className="empty-state">{rows.length ? 'No tickets match your search.' : 'No tickets yet. Create the first support ticket.'}</div>}</div>}
    </section>
    <p className="ticket-footnote"><UserRound size={13}/> AI-generated summaries and replies are recommendations only. Agents must verify them before responding to customers.</p>
  </div>;
}
