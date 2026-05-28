import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { authAPI } from '../services/api';

export default function Settings() {
  const { user } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [passwords, setPasswords] = useState({ old_password: '', new_password: '' });
  const [message, setMessage] = useState('');

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    try {
      await authAPI.changePassword(passwords);
      setMessage('Password changed successfully');
      setPasswords({ old_password: '', new_password: '' });
    } catch (err) {
      setMessage(err.response?.data?.message || 'Error changing password');
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Settings</h1>
        <p>Manage your account and preferences</p>
      </div>

      <div className="grid grid-2">
        <div className="card">
          <h3 className="card-title mb-16">Profile</h3>
          {user && (
            <div>
              <div className="form-group">
                <label className="form-label">Username</label>
                <input className="form-input" value={user.username || ''} disabled />
              </div>
              <div className="form-group">
                <label className="form-label">Email</label>
                <input className="form-input" value={user.email || ''} disabled />
              </div>
              <div className="form-group">
                <label className="form-label">Role</label>
                <input className="form-input" value={user.role || 'viewer'} disabled />
              </div>
            </div>
          )}
        </div>

        <div>
          <div className="card mb-24">
            <h3 className="card-title mb-16">Appearance</h3>
            <div className="flex items-center justify-between">
              <span>Theme</span>
              <button className="btn btn-secondary" onClick={toggleTheme}>
                {theme === 'dark' ? '☀️ Light Mode' : '🌙 Dark Mode'}
              </button>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title mb-16">Change Password</h3>
            {message && (
              <div style={{
                background: message.includes('success') ? 'rgba(0,184,148,0.1)' : 'rgba(225,112,85,0.1)',
                color: message.includes('success') ? 'var(--success)' : 'var(--danger)',
                padding: '8px 12px', borderRadius: 'var(--radius-sm)', marginBottom: 16, fontSize: 13,
              }}>
                {message}
              </div>
            )}
            <form onSubmit={handlePasswordChange}>
              <div className="form-group">
                <label className="form-label">Current Password</label>
                <input type="password" className="form-input" value={passwords.old_password} onChange={(e) => setPasswords({ ...passwords, old_password: e.target.value })} required />
              </div>
              <div className="form-group">
                <label className="form-label">New Password</label>
                <input type="password" className="form-input" value={passwords.new_password} onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })} required minLength={8} />
              </div>
              <button type="submit" className="btn btn-primary">Update Password</button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
