import React, { useState, useEffect } from 'react';
import { taxAPI } from '../services/api';

export default function Tax() {
  const [records, setRecords] = useState([]);
  const [summary, setSummary] = useState(null);
  const [gstReturns, setGstReturns] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([taxAPI.records.list(), taxAPI.records.summary(), taxAPI.gstReturns.list()])
      .then(([recRes, sumRes, gstRes]) => {
        setRecords(recRes.data.results || []);
        setSummary(sumRes.data.data);
        setGstReturns(gstRes.data.results || []);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const statusBadge = (status) => {
    const map = { paid: 'success', filed: 'info', pending: 'warning', overdue: 'danger' };
    return <span className={`badge badge-${map[status] || 'primary'}`}>{status}</span>;
  };

  if (loading) return <div className="loading-container"><div className="loading-spinner" /></div>;

  return (
    <div>
      <div className="page-header">
        <h1>Tax & GST Center</h1>
        <p>Manage tax records, GST returns, and compliance</p>
      </div>

      {summary && (
        <div className="grid grid-4 mb-24">
          <div className="card-glass">
            <div className="card-title">Pending Tax</div>
            <div className="card-value">₹{Number(summary.total_pending).toLocaleString()}</div>
          </div>
          <div className="card-glass">
            <div className="card-title">Paid Tax</div>
            <div className="card-value">₹{Number(summary.total_paid).toLocaleString()}</div>
          </div>
          <div className="card-glass">
            <div className="card-title">Overdue</div>
            <div className="card-value">{summary.overdue_count}</div>
          </div>
          <div className="card-glass">
            <div className="card-title">Total Records</div>
            <div className="card-value">{summary.total_records}</div>
          </div>
        </div>
      )}

      <div className="card mb-24">
        <div className="card-header">
          <h3 className="card-title">Tax Records</h3>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr><th>Title</th><th>Type</th><th>Amount</th><th>Due Date</th><th>Status</th></tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr key={r.id}>
                  <td className="font-medium">{r.title}</td>
                  <td><span className="badge badge-primary">{r.tax_type}</span></td>
                  <td>₹{Number(r.tax_amount).toLocaleString()}</td>
                  <td>{r.due_date}</td>
                  <td>{statusBadge(r.status)}</td>
                </tr>
              ))}
              {records.length === 0 && <tr><td colSpan={5} className="text-center text-muted py-8">No tax records</td></tr>}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">GST Returns</h3>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr><th>Return Type</th><th>Period</th><th>Tax Payable</th><th>Due Date</th><th>Status</th></tr>
            </thead>
            <tbody>
              {gstReturns.map((g) => (
                <tr key={g.id}>
                  <td className="font-medium">{g.return_type}</td>
                  <td>{g.period}</td>
                  <td>₹{Number(g.tax_payable).toLocaleString()}</td>
                  <td>{g.due_date}</td>
                  <td>{statusBadge(g.status)}</td>
                </tr>
              ))}
              {gstReturns.length === 0 && <tr><td colSpan={5} className="text-center text-muted py-8">No GST returns</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
