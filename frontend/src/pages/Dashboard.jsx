/**
 * Dashboard page component
 */
import React, { useState, useEffect } from 'react';
import { inventoryAPI } from '../services/api';

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [lowStock, setLowStock] = useState([]);
  const [expiring, setExpiring] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [statsRes, lowStockRes, expiringRes] = await Promise.all([
        inventoryAPI.getDashboardStats(),
        inventoryAPI.getLowStock(),
        inventoryAPI.getExpiringSoon(30),
      ]);

      setStats(statsRes.data);
      setLowStock(lowStockRes.data);
      setExpiring(expiringRes.data);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading dashboard</div>;
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>Dashboard</h2>

      {/* Statistics Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Items</h3>
          <div className="stat-value">{stats?.total_items || 0}</div>
        </div>

        <div className="stat-card">
          <h3>Inventory Value</h3>
          <div className="stat-value">${(stats?.total_inventory_value || 0).toFixed(2)}</div>
        </div>

        <div className="stat-card low-stock">
          <h3>Low Stock Items</h3>
          <div className="stat-value">{stats?.low_stock_items || 0}</div>
        </div>

        <div className="stat-card expiring">
          <h3>Expiring Soon</h3>
          <div className="stat-value">{stats?.expiring_soon_items || 0}</div>
        </div>

        <div className="stat-card">
          <h3>Inbound (7 days)</h3>
          <div className="stat-value">{stats?.recent_inbound_transactions || 0}</div>
        </div>

        <div className="stat-card">
          <h3>Outbound (7 days)</h3>
          <div className="stat-value">{stats?.recent_outbound_transactions || 0}</div>
        </div>
      </div>

      {/* Alerts Section */}
      <div className="card">
        <h3>Low Stock Alerts</h3>
        {lowStock.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>SKU</th>
                  <th>Item Name</th>
                  <th>Category</th>
                  <th>Current Stock</th>
                  <th>Reorder Level</th>
                  <th>Shortage</th>
                </tr>
              </thead>
              <tbody>
                {lowStock.slice(0, 10).map((item) => (
                  <tr key={item.item_id}>
                    <td>{item.sku}</td>
                    <td>{item.name}</td>
                    <td>{item.category}</td>
                    <td>{item.current_stock}</td>
                    <td>{item.reorder_level}</td>
                    <td style={{ color: '#e74c3c', fontWeight: 'bold' }}>
                      {item.shortage}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p style={{ color: '#7f8c8d' }}>No low stock items</p>
        )}
      </div>

      {/* Expiring Items Section */}
      <div className="card">
        <h3>Items Expiring Soon (30 days)</h3>
        {expiring.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>SKU</th>
                  <th>Item Name</th>
                  <th>Location</th>
                  <th>Batch/Lot</th>
                  <th>Quantity</th>
                  <th>Expiry Date</th>
                  <th>Days Until Expiry</th>
                </tr>
              </thead>
              <tbody>
                {expiring.slice(0, 10).map((item, index) => (
                  <tr key={index}>
                    <td>{item.sku}</td>
                    <td>{item.item_name}</td>
                    <td>{item.location_path}</td>
                    <td>{item.batch_lot}</td>
                    <td>{item.quantity}</td>
                    <td>{item.expiry_date}</td>
                    <td style={{
                      color: item.days_until_expiry < 0 ? '#e74c3c' : '#f39c12',
                      fontWeight: 'bold'
                    }}>
                      {item.days_until_expiry < 0
                        ? 'EXPIRED'
                        : `${item.days_until_expiry} days`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p style={{ color: '#7f8c8d' }}>No items expiring soon</p>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
