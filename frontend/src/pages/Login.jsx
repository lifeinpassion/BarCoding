/**
 * Login page component
 */
import React, { useState } from 'react';
import { authAPI } from '../services/api';
import { setToken, setUser } from '../utils/auth';

function Login({ onLogin }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // Login
      const loginResponse = await authAPI.login(username, password);
      const { access_token } = loginResponse.data;

      // Save token
      setToken(access_token);

      // Get user info
      const userResponse = await authAPI.getCurrentUser();
      setUser(userResponse.data);

      // Call onLogin callback
      onLogin();
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h2>F&G Warehouse System</h2>
        <p style={{ textAlign: 'center', color: '#7f8c8d', marginBottom: '1.5rem' }}>
          Barcode Management System
        </p>

        {error && (
          <div className="alert alert-error">{error}</div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              autoFocus
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={loading}
            style={{ width: '100%', marginTop: '1rem' }}
          >
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div style={{ marginTop: '2rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '4px' }}>
          <p style={{ fontSize: '0.85rem', color: '#7f8c8d', marginBottom: '0.5rem' }}>
            <strong>Demo Credentials:</strong>
          </p>
          <p style={{ fontSize: '0.8rem', color: '#95a5a6', margin: '0.25rem 0' }}>
            Admin: admin / admin123
          </p>
          <p style={{ fontSize: '0.8rem', color: '#95a5a6', margin: '0.25rem 0' }}>
            Supervisor: supervisor / super123
          </p>
          <p style={{ fontSize: '0.8rem', color: '#95a5a6', margin: '0.25rem 0' }}>
            Staff: staff1 / staff123
          </p>
        </div>
      </div>
    </div>
  );
}

export default Login;
