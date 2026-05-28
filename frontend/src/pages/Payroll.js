import React, { useState, useEffect } from 'react';
import { payrollAPI } from '../services/api';

export default function Payroll() {
  const [payrolls, setPayrolls] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([payrollAPI.list(), payrollAPI.summary()])
      .then(([payRes, sumRes]) => {
        setPayrolls(payRes.data.results || []);
        setSummary(sumRes.data.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const statusBadge = (status) => {
    const map = { paid: 'success', processed: 'info', pending: 'warning', cancelled: 'danger' };
    return <span className={`badge badge-${map[status] || 'primary'}`}>{status}</span>;
  };

  if (loading) return <div className="loading-container"><div className="loading-spinner" /></div>;

  return (
    <div>
      <div className="page-header">
        <h1>Payroll</h1>
        <p>Manage employee salaries and payroll</p>
      </div>

      {summary && (
        <div className="grid grid-3 mb-24">
          <div className="card-glass">
            <div className="card-title">Total Payroll</div>
            <div className="card-value">₹{Number(summary.total_payroll).toLocaleString()}</div>
          </div>
          <div className="card-glass">
            <div className="card-title">Employees</div>
            <div className="card-value">{summary.total_employees}</div>
          </div>
          <div className="card-glass">
            <div className="card-title">Average Salary</div>
            <div className="card-value">₹{Number(summary.average_salary).toLocaleString()}</div>
          </div>
        </div>
      )}

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr><th>Employee</th><th>Month</th><th>Gross Pay</th><th>Deductions</th><th>Net Pay</th><th>Status</th></tr>
            </thead>
            <tbody>
              {payrolls.map((p) => (
                <tr key={p.id}>
                  <td className="font-medium">{p.employee_name || p.employee_id}</td>
                  <td>{p.month}/{p.year}</td>
                  <td>₹{Number(p.gross_pay).toLocaleString()}</td>
                  <td>₹{Number(p.total_deductions).toLocaleString()}</td>
                  <td className="font-semibold">₹{Number(p.net_pay).toLocaleString()}</td>
                  <td>{statusBadge(p.status)}</td>
                </tr>
              ))}
              {payrolls.length === 0 && <tr><td colSpan={6} className="text-center text-muted py-8">No payroll records</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
