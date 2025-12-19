/**
 * Inventory page
 */
import React, { useState, useEffect } from 'react';
import { inventoryAPI } from '../services/api';

function Inventory() {
  const [inventory, setInventory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInventory();
  }, []);

  const loadInventory = async () => {
    try {
      const response = await inventoryAPI.getSummary({ limit: 100 });
      setInventory(response.data);
    } catch (error) {
      console.error('Error loading inventory:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading inventory</div>;
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>Current Inventory</h2>

      <div className="card">
        <h3>Stock Levels by Location</h3>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>SKU</th>
                <th>Item Name</th>
                <th>Category</th>
                <th>Location</th>
                <th>Batch/Lot</th>
                <th>Quantity</th>
                <th>Unit Price</th>
                <th>Expiry Date</th>
              </tr>
            </thead>
            <tbody>
              {inventory.map((inv) => (
                <tr key={inv.inventory_id}>
                  <td><strong>{inv.sku}</strong></td>
                  <td>{inv.item_name}</td>
                  <td>{inv.category}</td>
                  <td><code>{inv.location_path}</code></td>
                  <td>{inv.batch_lot || '-'}</td>
                  <td style={{ fontWeight: 'bold' }}>{inv.quantity} {inv.unit}</td>
                  <td>{inv.unit_price ? `$${inv.unit_price.toFixed(2)}` : '-'}</td>
                  <td>{inv.expiry_date || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {inventory.length === 0 && (
          <p style={{ textAlign: 'center', color: '#7f8c8d', marginTop: '1rem' }}>
            No inventory records found
          </p>
        )}
      </div>
    </div>
  );
}

export default Inventory;
