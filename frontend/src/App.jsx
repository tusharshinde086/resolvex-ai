import React, { useState } from 'react';
import Sidebar from './components/Sidebar.jsx';
import Topbar from './components/Topbar.jsx';
import NewTicketModal from './components/NewTicketModal.jsx';
import Overview from './pages/Overview.jsx';
import Complaints from './pages/Complaints.jsx';
import AIConversations from './pages/AIConversations.jsx';
import KnowledgeBase from './pages/KnowledgeBase.jsx';
import BusinessInsights from './pages/BusinessInsights.jsx';
import Placeholder from './pages/Placeholder.jsx';
import { createTicket } from './services/api.js';

export default function App({ activeBusinessId, activeBusiness, currentUser, onLogout }) {
  const [active, setActive] = useState('Overview');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [ticketRefresh, setTicketRefresh] = useState(0);
  const [ticketError, setTicketError] = useState('');
  async function handleCreateTicket(data) {
    try {
      await createTicket(activeBusinessId, { customer_name: data.customer, subject: data.subject, description: data.description, category: data.category, customer_email: data.email || '' });
      setTicketError(''); setTicketRefresh(value => value + 1); setModalOpen(false); setActive('Complaints'); return true;
    } catch (error) { setTicketError(error.message || 'Unable to create ticket.'); return false; }
  }
  return <div className="app-shell">
    <Sidebar business={activeBusiness} user={currentUser} active={active} onNavigate={setActive} mobileOpen={mobileOpen} onClose={() => setMobileOpen(false)} />
    <main className="main-area">
      <Topbar active={active} onMenu={() => setMobileOpen(true)} onNewTicket={() => setModalOpen(true)} />
      {active === 'Overview' ? <Overview onNewTicket={() => setModalOpen(true)} onNavigate={setActive} /> :
       active === 'Complaints' ? <Complaints businessId={activeBusinessId} refreshKey={ticketRefresh} onNewTicket={() => setModalOpen(true)} /> :
       active === 'AI conversations' ? <AIConversations businessId={activeBusinessId} /> :
       active === 'Knowledge base' ? <KnowledgeBase businessId={activeBusinessId} /> :
       active === 'Business insights' ? <BusinessInsights businessId={activeBusinessId} /> : <Placeholder title={active} />}
    </main>
    <NewTicketModal open={modalOpen} onClose={() => { setModalOpen(false); setTicketError(''); }} onCreate={handleCreateTicket} error={ticketError} />
  </div>;
}
