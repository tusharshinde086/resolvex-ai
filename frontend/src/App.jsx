import React, { useState } from 'react';
import { Menu } from 'lucide-react';
import Sidebar from './components/Sidebar.jsx';
import Topbar from './components/Topbar.jsx';
import NewTicketModal from './components/NewTicketModal.jsx';
import Overview from './pages/Overview.jsx';
import Complaints from './pages/Complaints.jsx';
import AIConversations from './pages/AIConversations.jsx';
import KnowledgeBase from './pages/KnowledgeBase.jsx';
import Placeholder from './pages/Placeholder.jsx';
import { tickets as initialTickets } from './data/mockData.js';
export default function App({ activeBusinessId, currentUser, onLogout }){const [active,setActive]=useState('Overview');const [mobileOpen,setMobileOpen]=useState(false);const [modalOpen,setModalOpen]=useState(false);const [ticketRows,setTicketRows]=useState(initialTickets);function createTicket(data){const initials=data.customer.split(' ').map(s=>s[0]).join('').slice(0,2).toUpperCase();setTicketRows(rows=>[{id:`RX-${2050+rows.length}`,customer:data.customer,initials,subject:data.subject,category:data.category,priority:'Medium',sentiment:'Neutral',status:'Open',channel:'Dashboard',time:'Just now',color:'violet'},...rows]);setModalOpen(false);setActive('Complaints');}return <div className="app-shell"><Sidebar active={active} onNavigate={setActive} mobileOpen={mobileOpen} onClose={()=>setMobileOpen(false)}/><main className="main-area"><Topbar active={active} onMenu={()=>setMobileOpen(true)} onNewTicket={()=>setModalOpen(true)}/>{active==='Overview'?<Overview onNewTicket={()=>setModalOpen(true)} onNavigate={setActive}/>:active==='Complaints'?<Complaints onNewTicket={()=>setModalOpen(true)} rows={ticketRows}/>:active==='AI conversations'?<AIConversations businessId={activeBusinessId}/>:active==='Knowledge base'?<KnowledgeBase businessId={activeBusinessId}/>:<Placeholder title={active}/>}</main><NewTicketModal open={modalOpen} onClose={()=>setModalOpen(false)} onCreate={createTicket}/></div>;}
