/**
 * Main App Component
 */
import React, { useState, useEffect } from 'react';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Operations from './pages/Operations';
import Items from './pages/Items';
import Inventory from './pages/Inventory';
import { isAuthenticated, logout, getUser } from './utils/auth';
import './styles/App.css';

function App() {
  const [authenticated, setAuthenticated] = useState(false);
  const [currentPage, setCurrentPage] = useState('dashboard');
  const [user, setUser] = useState(null);

  useEffect(() => {
    if (isAuthenticated()) {
      setAuthenticated(true);
      setUser(getUser());
    }
  }, []);

  const handleLogin = () => {
    setAuthenticated(true);
    setUser(getUser());
  };

  const handleLogout = () => {
    logout();
    setAuthenticated(false);
    setUser(null);
  };

  if (!authenticated) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <div className="app">
      {/* Navbar */}
      <nav className="navbar">
        <div className="navbar-content">
          <h1>F&G Warehouse System</h1>
          <div className="navbar-user">
            <span>{user?.full_name} ({user?.role})</span>
            <button onClick={handleLogout} className="btn-logout">
              Logout
            </button>
          </div>
        </div>
      </nav>

      {/* Main Container */}
      <div className="container">
        {/* Navigation Menu */}
        <div className="nav-menu">
          <button
            className={`nav-button ${currentPage === 'dashboard' ? 'active' : ''}`}
            onClick={() => setCurrentPage('dashboard')}
          >
            Dashboard
          </button>
          <button
            className={`nav-button ${currentPage === 'operations' ? 'active' : ''}`}
            onClick={() => setCurrentPage('operations')}
          >
            Operations
          </button>
          <button
            className={`nav-button ${currentPage === 'items' ? 'active' : ''}`}
            onClick={() => setCurrentPage('items')}
          >
            Items
          </button>
          <button
            className={`nav-button ${currentPage === 'inventory' ? 'active' : ''}`}
            onClick={() => setCurrentPage('inventory')}
          >
            Inventory
          </button>
        </div>

        {/* Page Content */}
        {currentPage === 'dashboard' && <Dashboard />}
        {currentPage === 'operations' && <Operations />}
        {currentPage === 'items' && <Items />}
        {currentPage === 'inventory' && <Inventory />}
      </div>
    </div>
  );
}

export default App;
