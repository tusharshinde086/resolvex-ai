import React, { useEffect, useState } from 'react';
import { AlertTriangle, ArrowDownRight, ArrowUpRight, BarChart3, CheckCircle2, Clock3, RefreshCw, Sparkles, Ticket } from 'lucide-react';
import { getBusinessInsights } from '../services/api.js';

const number = value => new Intl.NumberFormat().format(value ?? 0);
function Metric({ icon: Icon, label, value, note, tone = 'purple' }) {
  return <article className="insight-metric"><div className={`insight-metric-icon ${tone}`}><Icon size={18}/></div><div><span>{label}</span><strong>{value}</strong><small>{note}</small></div></article>;
}
function Distribution({ title, rows, nameKey }) {
  const max = Math.max(1, ...rows.map(row => row.count));
  return <section className="panel insight-panel"><div className="panel-heading"><div><h3>{title}</h3><p>Tickets created in the selected period</p></div></div>{rows.length ? <div className="insight-bars">{rows.map(row => <div className="insight-bar-row" key={row[nameKey]}><div><span>{row[nameKey] || 'Unspecified'}</span><b>{number(row.count)}</b></div><div className="insight-track"><i style={{ width: `${Math.max(3, row.count / max * 100)}%` }}/></div></div>)}</div> : <p className="insight-empty">No ticket data for this period.</p>}</section>;
}
export default function BusinessInsights({ businessId }) {
  const [days, setDays] = useState('30');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  async function load() {
    if (!businessId) return;
    setLoading(true); setError('');
    try { setData(await getBusinessInsights(businessId, days)); }
    catch (err) { setError(err.message || 'Unable to load business insights.'); }
    finally { setLoading(false); }
  }
  useEffect(() => { load(); }, [businessId, days]);
  const summary = data?.summary;
  const trendMax = Math.max(1, ...(data?.daily_trend || []).map(day => day.created));
  return <div className="page-content">
    <div className="insights-page-heading"><div><div className="eyebrow"><Sparkles size={13}/> SUPPORT INTELLIGENCE</div><h1>Business insights</h1><p>Identify recurring support issues and operational risks from your ticket data.</p></div><div className="insights-actions"><select aria-label="Analysis period" value={days} onChange={event => setDays(event.target.value)}><option value="7">Last 7 days</option><option value="30">Last 30 days</option><option value="60">Last 60 days</option><option value="90">Last 90 days</option></select><button className="export-btn" onClick={load} disabled={loading}><RefreshCw size={15}/> Refresh</button></div></div>
    {error && <div className="insight-error" role="alert">{error}</div>}
    {loading && !data ? <div className="panel insight-loading">Loading ticket intelligence…</div> : data && <>
      <div className="insight-metrics-grid">
        <Metric icon={Ticket} label="Tickets in period" value={number(summary.period_tickets)} note={`${number(summary.all_time_tickets)} all-time`} />
        <Metric icon={CheckCircle2} label="Resolution rate" value={`${summary.resolution_rate}%`} note={`${number(summary.resolved_tickets)} resolved`} tone="green" />
        <Metric icon={Clock3} label="Unresolved tickets" value={number(summary.unresolved_tickets)} note="Across all recorded tickets" tone="blue" />
        <Metric icon={AlertTriangle} label="Overdue tickets" value={number(summary.overdue_tickets)} note="Past SLA and not resolved" tone="orange" />
      </div>
      <div className="insight-main-grid">
        <section className="panel insight-panel trend-panel"><div className="panel-heading"><div><h3>Ticket activity</h3><p>New tickets per day · {data.period_days} days</p></div><BarChart3 size={19}/></div><div className="daily-bars">{data.daily_trend.map(day => <div className="daily-bar-column" key={day.date} title={`${day.date}: ${day.created} created, ${day.resolved} resolved`}><div className="daily-bar-space"><i style={{ height: `${Math.max(day.created ? 5 : 0, day.created / trendMax * 100)}%` }}/></div><small>{new Date(`${day.date}T00:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })}</small></div>)}</div><div className="insight-legend"><span><i/> New tickets</span><span className="trend-caption">Resolved count is also available in the daily API data.</span></div></section>
        <section className="panel insight-panel"><div className="panel-heading"><div><h3>Top complaint themes</h3><p>Most frequent categories</p></div></div>{data.top_issues.length ? data.top_issues.map(issue => <div className="top-issue" key={issue.category}><div><strong>{issue.category}</strong><span>{issue.share}%</span></div><div className="insight-track"><i style={{ width: `${issue.share}%` }}/></div><small>{issue.count} ticket(s)</small></div>) : <p className="insight-empty">No complaint categories recorded yet.</p>}</section>
      </div>
      <div className="insight-distribution-grid"><Distribution title="Sentiment breakdown" rows={data.distributions.sentiments} nameKey="sentiment"/><Distribution title="Priority breakdown" rows={data.distributions.priorities} nameKey="priority"/><Distribution title="Ticket status" rows={data.distributions.statuses} nameKey="status"/></div>
      <section className="panel recommendations-panel"><div className="panel-heading"><div><h3>Recommended actions</h3><p>Rule-based suggestions generated from recorded ticket patterns, not unverified AI claims.</p></div><Sparkles size={18}/></div><div className="recommendation-list">{data.recommendations.map((item, index) => <article className={`recommendation-item ${item.severity}`} key={`${item.title}-${index}`}><div className="recommendation-symbol">{item.severity === 'high' ? <AlertTriangle size={17}/> : item.severity === 'medium' ? <ArrowUpRight size={17}/> : <ArrowDownRight size={17}/>}</div><div><strong>{item.title}</strong><p>{item.detail}</p></div><span>{item.severity}</span></article>)}</div></section>
      <p className="insight-footnote">Generated {new Date(data.generated_at).toLocaleString()}. Insights reflect tickets available to this business; they do not establish root cause or prove customer satisfaction.</p>
    </>}
  </div>;
}
