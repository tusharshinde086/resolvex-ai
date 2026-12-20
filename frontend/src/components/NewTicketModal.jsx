import React, { useState } from 'react';
import { X, Sparkles } from 'lucide-react';
export default function NewTicketModal({ open, onClose, onCreate, error }) {
  const [customer, setCustomer] = useState(''); const [email, setEmail] = useState('');
  const [subject, setSubject] = useState(''); const [description, setDescription] = useState(''); const [category, setCategory] = useState('Other');
  const [saving, setSaving] = useState(false);
  if (!open) return null;
  async function submit(e) {
    e.preventDefault(); setSaving(true);
    try { const created = await onCreate({ customer, email, subject, description, category }); if (created) { setCustomer(''); setEmail(''); setSubject(''); setDescription(''); setCategory('Other'); } }
    finally { setSaving(false); }
  }
  return <div className="modal-backdrop-custom" onMouseDown={e => e.target === e.currentTarget && onClose()}>
    <form className="ticket-modal" onSubmit={submit}>
      <div className="modal-heading"><div><span className="eyebrow">SUPPORT WORKSPACE</span><h2>Create a ticket</h2><p>AI will analyse the complaint after submission.</p></div><button type="button" className="modal-close" onClick={onClose}><X size={19}/></button></div>
      <label>Customer name<input required maxLength="160" value={customer} onChange={e => setCustomer(e.target.value)} placeholder="Enter customer name"/></label>
      <label>Customer email (optional)<input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="customer@example.com"/></label>
      <label>Complaint subject<input required maxLength="220" value={subject} onChange={e => setSubject(e.target.value)} placeholder="Briefly describe the issue"/></label>
      <label>Initial category<select value={category} onChange={e => setCategory(e.target.value)}>{['Delivery','Product Quality','Payment','Account','Technical Support','Returns & Refunds','Service','Other'].map(x => <option key={x}>{x}</option>)}</select></label>
      <label>Description<textarea required rows="4" value={description} onChange={e => setDescription(e.target.value)} placeholder="Describe the customer's issue..."/></label>
      <div className="ai-modal-note"><Sparkles size={16}/><span>AI suggests category, sentiment, priority and a reply. An agent must review the suggestion before sending it.</span></div>
      {error && <div className="kb-alert error">{error}</div>}
      <div className="modal-actions"><button type="button" className="outline-btn" onClick={onClose}>Cancel</button><button type="submit" className="new-ticket" disabled={saving}>{saving ? 'Creating…' : 'Create ticket'}</button></div>
    </form>
  </div>;
}
