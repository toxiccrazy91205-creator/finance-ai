import React, { useState, useEffect } from 'react';
import { expenseAPI } from '../services/api';

export default function Expenses() {
  const [expenses, setExpenses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: '', amount: '', category: '', expense_date: '', description: '' });

  useEffect(() => {
    Promise.all([expenseAPI.list(), expenseAPI.categories.list()])
      .then(([expRes, catRes]) => {
        setExpenses(expRes.data.results || []);
        setCategories(catRes.data.results || []);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const [categories, setCategories] = useState([]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await expenseAPI.create(form);
      setShowForm(false);
      const res = await expenseAPI.list();
      setExpenses(res.data.results || []);
    } catch (err) { console.error(err); }
  };

  const statusBadge = (status) => {
    const map = { approved: 'success', pending: 'warning', rejected: 'danger', reimbursed: 'info' };
    return <span className={`badge badge-${map[status] || 'primary'}`}>{status}</span>;
  };

  if (loading) return <div className="loading-container"><div className="loading-spinner" /></div>;

  return (
    <div>
      <div className="page-header flex justify-between items-center">
        <div>
          <h1>Expenses</h1>
          <p>Track and manage your expenses</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(true)}>+ Add Expense</button>
      </div>

      <div className="card mb-24">
        <div className="table-container">
          <table>
            <thead>
              <tr><th>Title</th><th>Category</th><th>Amount</th><th>Date</th><th>Status</th></tr>
            </thead>
            <tbody>
              {expenses.map((exp) => (
                <tr key={exp.id}>
                  <td className="font-medium">{exp.title}</td>
                  <td>{exp.category_name || 'Uncategorized'}</td>
                  <td>₹{Number(exp.amount).toLocaleString()}</td>
                  <td>{exp.expense_date}</td>
                  <td>{statusBadge(exp.status)}</td>
                </tr>
              ))}
              {expenses.length === 0 && <tr><td colSpan={5} className="text-center text-muted py-8">No expenses yet</td></tr>}
            </tbody>
          </table>
        </div>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="modal-title">Add Expense</h2>
              <button className="btn-icon" onClick={() => setShowForm(false)}>✕</button>
            </div>
            <form onSubmit={handleCreate}>
              <div className="grid grid-2 gap-16">
                <div className="form-group">
                  <label className="form-label">Title</label>
                  <input className="form-input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
                </div>
                <div className="form-group">
                  <label className="form-label">Amount</label>
                  <input type="number" step="0.01" className="form-input" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required />
                </div>
              </div>
              <div className="grid grid-2 gap-16">
                <div className="form-group">
                  <label className="form-label">Category</label>
                  <select className="form-select" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                    <option value="">Select</option>
                    {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                  </select>
                </div>
                <div className="form-group">
                  <label className="form-label">Date</label>
                  <input type="date" className="form-input" value={form.expense_date} onChange={(e) => setForm({ ...form, expense_date: e.target.value })} required />
                </div>
              </div>
              <div className="form-group">
                <label className="form-label">Description</label>
                <textarea className="form-input form-textarea" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
              </div>
              <div className="flex gap-16">
                <button type="submit" className="btn btn-primary w-full">Add Expense</button>
                <button type="button" className="btn btn-secondary w-full" onClick={() => setShowForm(false)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
