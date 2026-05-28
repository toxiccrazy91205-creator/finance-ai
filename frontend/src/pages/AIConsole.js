import React, { useState, useRef, useEffect } from 'react';
import { aiAPI } from '../services/api';

export default function AIConsole() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversations, setConversations] = useState([]);
  const [activeConv, setActiveConv] = useState(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    aiAPI.conversations.list().then((res) => setConversations(res.data.results || [])).catch(console.error);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadConversation = async (id) => {
    setActiveConv(id);
    const res = await aiAPI.conversations.messages(id);
    setMessages(res.data.data || []);
  };

  const newChat = () => {
    setActiveConv(null);
    setMessages([]);
  };

  const sendMessage = async () => {
    if (!input.trim()) return;
    const userMsg = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await aiAPI.chat({ query: input, conversation_id: activeConv });
      const agentMsg = { role: 'agent', content: res.data.data.response, agent_type: res.data.data.agent_type };
      setMessages((prev) => [...prev, agentMsg]);
      if (!activeConv) {
        setActiveConv(res.data.data.conversation_id);
        const convRes = await aiAPI.conversations.list();
        setConversations(convRes.data.results || []);
      }
    } catch (err) {
      setMessages((prev) => [...prev, { role: 'agent', content: 'Sorry, I encountered an error. Please try again.', agent_type: 'error' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
  };

  return (
    <div className="ai-console-page">
      <div className="page-header">
        <h1>AI Agent Console</h1>
        <p>Chat with your finance AI assistants</p>
      </div>

      <div style={{ display: 'flex', gap: 24, height: 'calc(100vh - 180px)' }}>
        <div className="card" style={{ width: 280, flexShrink: 0, display: 'flex', flexDirection: 'column' }}>
          <div style={{ marginBottom: 16 }}>
            <button className="btn btn-primary w-full" onClick={newChat}>+ New Chat</button>
          </div>
          <div style={{ flex: 1, overflowY: 'auto' }}>
            {conversations.map((c) => (
              <div
                key={c.id}
                className={`nav-item ${activeConv === c.id ? 'active' : ''}`}
                onClick={() => loadConversation(c.id)}
                style={{ cursor: 'pointer', marginBottom: 2 }}
              >
                <span className="nav-icon">
                  {c.agent_type === 'invoice' ? '📄' : c.agent_type === 'expense' ? '💰' : c.agent_type === 'payroll' ? '👥' : c.agent_type === 'tax' ? '🧾' : '🤖'}
                </span>
                <span className="nav-label" style={{ fontSize: 13 }}>{c.title || c.agent_type}</span>
              </div>
            ))}
            {conversations.length === 0 && <div className="text-muted text-sm text-center mt-24">No conversations yet</div>}
          </div>
        </div>

        <div className="card" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <div style={{ flex: 1, overflowY: 'auto', marginBottom: 16 }}>
            {messages.map((msg, i) => (
              <div key={i} className={`message ${msg.role}`} style={{
                display: 'flex',
                marginBottom: 16,
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
              }}>
                <div style={{
                  maxWidth: '80%',
                  padding: '12px 16px',
                  borderRadius: msg.role === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                  background: msg.role === 'user' ? 'var(--primary)' : 'var(--bg-card)',
                  border: msg.role === 'agent' ? '1px solid var(--border-color)' : 'none',
                  color: msg.role === 'user' ? 'white' : 'var(--text-primary)',
                  lineHeight: 1.6,
                  fontSize: 14,
                }}>
                  {msg.role === 'agent' && msg.agent_type && (
                    <div style={{ fontSize: 11, color: 'var(--primary-light)', marginBottom: 4, fontWeight: 600, textTransform: 'uppercase' }}>
                      {msg.agent_type} Agent
                    </div>
                  )}
                  <div style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</div>
                </div>
              </div>
            ))}
            {loading && (
              <div style={{ display: 'flex', marginBottom: 16 }}>
                <div style={{
                  padding: '12px 16px',
                  borderRadius: '16px 16px 16px 4px',
                  background: 'var(--bg-card)',
                  border: '1px solid var(--border-color)',
                }}>
                  <div className="loading-spinner" style={{ width: 20, height: 20, borderWidth: 2 }} />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div style={{ display: 'flex', gap: 8 }}>
            <textarea
              className="form-input form-textarea"
              style={{ minHeight: 48, flex: 1, resize: 'none' }}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask about invoices, expenses, payroll, or taxes..."
            />
            <button className="btn btn-primary" onClick={sendMessage} disabled={loading || !input.trim()} style={{ alignSelf: 'flex-end' }}>
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
