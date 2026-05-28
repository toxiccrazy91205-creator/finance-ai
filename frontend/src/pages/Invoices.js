import React, { useState, useEffect } from 'react';
import { invoiceAPI } from '../services/api';

export default function Invoices() {
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ client_name: '', client_email: '', issue_date: '', due_date: '', items: [{ description: '', quantity: 1, unit_price: 0 }] });

  useEffect(() => {
    invoiceAPI.list().then((res) => setInvoices(res.data.results || [])).catch(console.error).finally(() => setLoading(false));
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await invoiceAPI.create({
        client: { name: form.client_name, email: form.client_email },
        invoice_number: `INV-${Date.now()}`,
        issue_date: form.issue_date,
        due_date: form.due_date,
        items: form.items.map((i) => ({ ...i, amount: i.quantity * i.unit_price })),
      });
      setShowForm(false);
      const res = await invoiceAPI.list();
      setInvoices(res.data.results || []);
    } catch (err) {
      console.error(err);
    }
  };

  const updateStatus = async (id, status) => {
    const action = status === 'paid' ? 'markPaid' : 'markSent';
    await invoiceAPI[action](id);
    const res = await invoiceAPI.list();
    setInvoices(res.data.results || []);
  };

  const statusBadge = (status) => {
    const map = { paid: 'success', sent: 'info', draft: 'primary', overdue: 'danger', cancelled: 'warning' };
    return <span className={`badge badge-${map[status] || 'primary'}`}>{status}</span>;
  };

  if (loading) return <div className="loading-container"><div className="loading-spinner" /></div>;

  return (
    <div>
      <div className="page-header flex justify-between items-center">
        <div>
          <h1>Invoices</h1>
          <p>Manage your invoices and payments</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(true)}>+ New Invoice</button>
      </div>

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr><th>Invoice #</th><th>Client</th><th>Amount</th><th>Due Date</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              {invoices.map((inv) => (
                <tr key={inv.id}>
                  <td className="font-medium">{inv.invoice_number}</td>
                  <td>{inv.client_name}</td>
                  <td>₹{Number(inv.total).toLocaleString()}</td>
                  <td>{inv.due_date}</td>
                  <td>{statusBadge(inv.status)}</td>
                  <td>
                    <div className="flex gap-8">
                      {inv.status === 'draft' && <button className="btn btn-sm btn-secondary" onClick={() => updateStatus(inv.id, 'sent')}>Send</button>}
                      {inv.status === 'sent' && <button className="btn btn-sm btn-success" onClick={() => updateStatus(inv.id, 'paid')}>Mark Paid</button>}
                    </div>
                  </td>
                </tr>
              ))}
              {invoices.length === 0 && (
                <tr><td colSpan={6} className="text-center text-muted py-8">No invoices yet</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="modal-title">New Invoice</h2>
              <button className="btn-icon" onClick={() => setShowForm(false)}>✕</button>
            </div>
            <form onSubmit={handleCreate}>
              <div className="form-group">
                <label className="form-label">Client Name</label>
                <input className="form-input" value={form.client_name} onChange={(e) => setForm({ ...form, client_name: e.target.value })} required />
              </div>
              <div className="form-group">
                <label className="form-label">Client Email</label>
                <input type="email" className="form-input" value={form.client_email} onChange={(e) => setForm({ ...form, client_email: e.target.value })} required />
              </div>
              <div className="grid grid-2 gap-16">
                <div className="form-group">
                  <label className="form-label">Issue Date</label>
                  <input type="date" className="form-input" value={form.issue_date} onChange={(e) => setForm({ ...form, issue_date: e.target.value })} required />
                </div>
                <div className="form-group">
                  <label className="form-label">Due Date</label>
                  <input type="date" className="form-input" value={form.due_date} onChange={(e) => setForm({ ...form, due_date: e.target.value })} required />
                </div>
              </div>
              <div style={{ marginTop: 24, marginBottom: 16 }}>
                <label className="form-label">Items</label>
                {form.items.map((item, i) => (
                  <div key={i} className="grid grid-3 gap-12 mb-8">
                    <input className="form-input" placeholder="Description" value={item.description} onChange={(e) => { const items = [...form.items]; items[i].description = e.target.value; setForm({ ...form, items }); }} />
                    <input type="number" className="form-input" placeholder="Qty" value={item.quantity} onChange={(e) => { const items = [...form.items]; items[i].quantity = Number(e.target.value); setForm({ ...form, items }); }} />
                    <input type="number" step="0.01" className="form-input" placeholder="Price" value={item.unit_price} onChange={(e) => { const items = [...form.items]; items[i].unit_price = Number(e.target.value); setForm({ ...form, items }); }} />
                  </div>
                ))}
              </div>
              <div className="flex gap-16">
                <button type="submit" className="btn btn-primary w-full">Create Invoice</button>
                <button type="button" className="btn btn-secondary w-full" onClick={() => setShowForm(false)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
