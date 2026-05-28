import React, { useState, useEffect } from 'react';
import { reportsAPI } from '../services/api';

export default function Reports() {
  const [activeTab, setActiveTab] = useState('financial');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    reportsAPI.get(activeTab)
      .then((res) => setData(res.data.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [activeTab]);

  const tabs = [
    { id: 'financial', label: 'Financial' },
    { id: 'expense', label: 'Expenses' },
    { id: 'payroll', label: 'Payroll' },
    { id: 'tax', label: 'Tax' },
  ];

  const renderFinancial = () => data && (
    <div className="grid grid-2">
      <div className="card-gradient">
        <div className="card-title">Total Revenue</div>
        <div className="card-value" style={{ color: 'var(--success)' }}>₹{Number(data.total_revenue).toLocaleString()}</div>
      </div>
      <div className="card-gradient">
        <div className="card-title">Total Expenses</div>
        <div className="card-value" style={{ color: 'var(--danger)' }}>₹{Number(data.total_expenses).toLocaleString()}</div>
      </div>
      <div className="card-gradient">
        <div className="card-title">Net Profit</div>
        <div className="card-value" style={{ color: data.net_profit >= 0 ? 'var(--success)' : 'var(--danger)' }}>₹{Number(data.net_profit).toLocaleString()}</div>
      </div>
      <div className="card-gradient">
        <div className="card-title">Profit Margin</div>
        <div className="card-value">{data.profit_margin}%</div>
      </div>
    </div>
  );

  const renderExpense = () => data && (
    <div>
      <div className="card mb-24">
        <div className="card-header"><h3 className="card-title">Category Breakdown</h3></div>
        <div className="table-container">
          <table>
            <thead><tr><th>Category</th><th>Total</th><th>Count</th></tr></thead>
            <tbody>
              {data.category_breakdown?.map((c, i) => (
                <tr key={i}><td>{c.category__name || 'Uncategorized'}</td><td>₹{Number(c.total).toLocaleString()}</td><td>{c.count}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <div className="card">
        <div className="card-header"><h3 className="card-title">Monthly Trend</h3></div>
        <div className="table-container">
          <table>
            <thead><tr><th>Month</th><th>Total</th><th>Count</th></tr></thead>
            <tbody>
              {data.monthly_trend?.map((m, i) => (
                <tr key={i}><td>{m.month}</td><td>₹{Number(m.total).toLocaleString()}</td><td>{m.count}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderPayroll = () => data && (
    <div className="grid grid-3">
      <div className="card-glass"><div className="card-title">Total Payroll</div><div className="card-value">₹{Number(data.total_payroll).toLocaleString()}</div></div>
      <div className="card-glass"><div className="card-title">Average Salary</div><div className="card-value">₹{Number(data.average_salary).toLocaleString()}</div></div>
      <div className="card-glass"><div className="card-title">Employees</div><div className="card-value">{data.employee_count}</div></div>
    </div>
  );

  const renderTax = () => data && (
    <div className="grid grid-2">
      <div className="card-glass"><div className="card-title">Total Pending</div><div className="card-value">₹{Number(data.total_pending).toLocaleString()}</div></div>
      <div className="card-glass"><div className="card-title">Total Paid</div><div className="card-value">₹{Number(data.total_paid).toLocaleString()}</div></div>
    </div>
  );

  const renderContent = () => {
    if (loading) return <div className="loading-container"><div className="loading-spinner" /></div>;
    switch (activeTab) {
      case 'financial': return renderFinancial();
      case 'expense': return renderExpense();
      case 'payroll': return renderPayroll();
      case 'tax': return renderTax();
      default: return null;
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Reports & Analytics</h1>
        <p>Financial insights and performance metrics</p>
      </div>

      <div className="flex gap-8 mb-24" style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: 12 }}>
        {tabs.map((tab) => (
          <button
            key={tab.id}
            className={`btn ${activeTab === tab.id ? 'btn-primary' : 'btn-secondary'} btn-sm`}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {renderContent()}
    </div>
  );
}
