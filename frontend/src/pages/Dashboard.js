import React, { useState, useEffect } from 'react';
import { dashboardAPI, invoiceAPI, expenseAPI } from '../services/api';

function StatCard({ title, value, subtitle, icon, color }) {
  return (
    <div className="card-glass" style={{ borderLeft: `3px solid ${color}` }}>
      <div className="card-header">
        <span className="card-title">{title}</span>
        <span style={{ fontSize: 24 }}>{icon}</span>
      </div>
      <div className="card-value">₹{Number(value).toLocaleString()}</div>
      <div className="card-subtitle">{subtitle}</div>
    </div>
  );
}

function RecentActivity({ items, type }) {
  return (
    <div className="card">
      <div className="card-header">
        <h3 className="card-title">Recent {type}</h3>
      </div>
      {items.length === 0 ? (
        <div className="empty-state">
          <p>No recent {type.toLowerCase()}</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>{type === 'Invoices' ? 'Number' : 'Title'}</th>
                <th>Amount</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>{item.number || item.title}</td>
                  <td>₹{Number(item.amount).toLocaleString()}</td>
                  <td>
                    <span className={`badge badge-${item.status === 'paid' ? 'success' : item.status === 'overdue' ? 'danger' : item.status === 'pending' ? 'warning' : item.status === 'sent' ? 'info' : 'primary'}`}>
                      {item.status || 'N/A'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([dashboardAPI.get()])
      .then(([dashRes]) => setData(dashRes.data.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading-container"><div className="loading-spinner" /></div>;

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Your financial overview at a glance</p>
      </div>

      <div className="grid grid-4 mb-24">
        <StatCard title="Total Revenue" value={data?.invoices?.total || 0} subtitle={`${data?.invoices?.count || 0} invoices`} icon="💰" color="#6c5ce7" />
        <StatCard title="Pending Invoices" value={data?.invoices?.pending * 1000 || 0} subtitle={`${data?.invoices?.pending || 0} pending`} icon="⏳" color="#fdcb6e" />
        <StatCard title="Overdue" value={data?.invoices?.overdue * 1000 || 0} subtitle={`${data?.invoices?.overdue || 0} overdue`} icon="⚠️" color="#e17055" />
        <StatCard title="Expenses" value={data?.expenses?.total || 0} subtitle={`${data?.expenses?.count || 0} transactions`} icon="💳" color="#00cec9" />
      </div>

      <div className="grid grid-2">
        <RecentActivity items={data?.recent_invoices || []} type="Invoices" />
        <RecentActivity items={data?.recent_expenses || []} type="Expenses" />
      </div>
    </div>
  );
}
