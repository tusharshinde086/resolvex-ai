import React from 'react';
import { LayoutDashboard, Inbox, MessageSquareText, Users, ChartNoAxesCombined, BrainCircuit, FileText, Settings, CircleHelp, ChevronDown, Building2, Sparkles } from 'lucide-react';
const groups = [
  { label: 'WORKSPACE', items: [{ name: 'Overview', icon: LayoutDashboard }, { name: 'Complaints', icon: Inbox }, { name: 'AI conversations', icon: MessageSquareText }, { name: 'Customers', icon: Users }] },
  { label: 'INTELLIGENCE', items: [{ name: 'Business insights', icon: ChartNoAxesCombined }, { name: 'AI assistant', icon: BrainCircuit, tag: 'AI' }, { name: 'Knowledge base', icon: FileText }] },
];
export default function Sidebar({ active, onNavigate, mobileOpen, onClose, business, user }) {
  return <><div className={`sidebar-backdrop ${mobileOpen ? 'show' : ''}`} onClick={onClose}/><aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
    <div className="brand"><div className="brand-mark"><Sparkles size={19}/></div><div><strong>ResolveX<span>AI</span></strong><small>SUPPORT INTELLIGENCE</small></div><button className="mobile-close" onClick={onClose}>×</button></div>
    <button className="workspace-switch"><div className="workspace-icon"><Building2 size={17}/></div><div className="workspace-copy"><strong>{business?.name || 'Business workspace'}</strong><small>{business?.business_type || 'Support workspace'}</small></div><ChevronDown size={16}/></button>
    {groups.map(group => <div className="nav-group" key={group.label}><div className="nav-label">{group.label}</div>{group.items.map(item => {const Icon=item.icon;return <button key={item.name} className={`nav-item ${active===item.name?'active':''}`} onClick={()=>{onNavigate(item.name);onClose();}}><Icon size={18}/><span>{item.name}</span>{item.count&&<b className="nav-count">{item.count}</b>}{item.tag&&<em>{item.tag}</em>}</button>})}</div>)}
    <div className="sidebar-bottom"><button className="nav-item"><Settings size={18}/><span>Settings</span></button><button className="nav-item"><CircleHelp size={18}/><span>Help center</span></button><div className="profile-mini"><div className="avatar avatar-purple">{`${user?.first_name?.[0] || 'U'}${user?.last_name?.[0] || ''}`}</div><div><strong>{[user?.first_name, user?.last_name].filter(Boolean).join(' ') || user?.email || 'Workspace user'}</strong><small>{business?.role || 'Member'}</small></div><ChevronDown size={16}/></div></div>
  </aside></>;
}
