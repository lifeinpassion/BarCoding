/**
 * Warehouse Operations page
 * Handles inbound, outbound, and stock movement operations
 */
import React, { useState, useEffect } from 'react';
import { operationsAPI, itemsAPI, shelvesAPI, warehousesAPI, zonesAPI, racksAPI } from '../services/api';

function Operations() {
  const [activeTab, setActiveTab] = useState('inbound');
  const [scanResult, setScanResult] = useState(null);
  const [barcodeInput, setBarcodeInput] = useState('');
  const [warehouses, setWarehouses] = useState([]);
  const [zones, setZones] = useState([]);
  const [racks, setRacks] = useState([]);
  const [shelves, setShelves] = useState([]);
  const [message, setMessage] = useState(null);

  // Form states
  const [formData, setFormData] = useState({
    item_id: '',
    from_shelf_id: '',
    to_shelf_id: '',
    quantity: '',
    batch_lot: '',
    expiry_date: '',
    unit_price: '',
    reference_number: '',
    notes: '',
  });

  useEffect(() => {
    loadWarehouses();
  }, []);

  const loadWarehouses = async () => {
    try {
      const response = await warehousesAPI.list();
      setWarehouses(response.data);
    } catch (error) {
      console.error('Error loading warehouses:', error);
    }
  };

  const loadZones = async (warehouseId) => {
    try {
      const response = await warehousesAPI.listZones(warehouseId);
      setZones(response.data);
      setRacks([]);
      setShelves([]);
    } catch (error) {
      console.error('Error loading zones:', error);
    }
  };

  const loadRacks = async (zoneId) => {
    try {
      const response = await zonesAPI.listRacks(zoneId);
      setRacks(response.data);
      setShelves([]);
    } catch (error) {
      console.error('Error loading racks:', error);
    }
  };

  const loadShelves = async (rackId) => {
    try {
      const response = await racksAPI.listShelves(rackId);
      setShelves(response.data);
    } catch (error) {
      console.error('Error loading shelves:', error);
    }
  };

  const handleScan = async () => {
    if (!barcodeInput.trim()) return;

    try {
      const response = await operationsAPI.scan(barcodeInput);
      setScanResult(response.data);
      setFormData({ ...formData, item_id: response.data.item_id });
      setMessage({ type: 'success', text: `Item found: ${response.data.name}` });
    } catch (error) {
      setMessage({ type: 'error', text: 'Item not found with this barcode' });
      setScanResult(null);
    }
  };

  const handleInbound = async (e) => {
    e.preventDefault();
    try {
      await operationsAPI.inbound({
        item_id: parseInt(formData.item_id),
        to_shelf_id: parseInt(formData.to_shelf_id),
        quantity: parseInt(formData.quantity),
        batch_lot: formData.batch_lot || null,
        expiry_date: formData.expiry_date || null,
        unit_price: formData.unit_price ? parseFloat(formData.unit_price) : null,
        reference_number: formData.reference_number || null,
        notes: formData.notes || null,
      });
      setMessage({ type: 'success', text: 'Goods received successfully!' });
      resetForm();
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Error receiving goods' });
    }
  };

  const handleOutbound = async (e) => {
    e.preventDefault();
    try {
      await operationsAPI.outbound({
        item_id: parseInt(formData.item_id),
        from_shelf_id: parseInt(formData.from_shelf_id),
        quantity: parseInt(formData.quantity),
        batch_lot: formData.batch_lot || null,
        reference_number: formData.reference_number || null,
        notes: formData.notes || null,
      });
      setMessage({ type: 'success', text: 'Goods issued successfully!' });
      resetForm();
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Error issuing goods' });
    }
  };

  const handleMovement = async (e) => {
    e.preventDefault();
    try {
      await operationsAPI.movement({
        item_id: parseInt(formData.item_id),
        from_shelf_id: parseInt(formData.from_shelf_id),
        to_shelf_id: parseInt(formData.to_shelf_id),
        quantity: parseInt(formData.quantity),
        batch_lot: formData.batch_lot || null,
        notes: formData.notes || null,
      });
      setMessage({ type: 'success', text: 'Stock moved successfully!' });
      resetForm();
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Error moving stock' });
    }
  };

  const resetForm = () => {
    setFormData({
      item_id: '',
      from_shelf_id: '',
      to_shelf_id: '',
      quantity: '',
      batch_lot: '',
      expiry_date: '',
      unit_price: '',
      reference_number: '',
      notes: '',
    });
    setScanResult(null);
    setBarcodeInput('');
  };

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>Warehouse Operations</h2>

      {/* Tab Navigation */}
      <div className="nav-menu">
        <button
          className={`nav-button ${activeTab === 'inbound' ? 'active' : ''}`}
          onClick={() => setActiveTab('inbound')}
        >
          Receive Goods (Inbound)
        </button>
        <button
          className={`nav-button ${activeTab === 'outbound' ? 'active' : ''}`}
          onClick={() => setActiveTab('outbound')}
        >
          Issue Goods (Outbound)
        </button>
        <button
          className={`nav-button ${activeTab === 'movement' ? 'active' : ''}`}
          onClick={() => setActiveTab('movement')}
        >
          Stock Movement
        </button>
      </div>

      {/* Message Alert */}
      {message && (
        <div className={`alert alert-${message.type}`}>
          {message.text}
          <button
            onClick={() => setMessage(null)}
            style={{ float: 'right', background: 'none', border: 'none', cursor: 'pointer' }}
          >
            ×
          </button>
        </div>
      )}

      {/* Barcode Scanner */}
      <div className="card">
        <h3>Scan Barcode</h3>
        <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
          <input
            type="text"
            value={barcodeInput}
            onChange={(e) => setBarcodeInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleScan()}
            placeholder="Enter or scan barcode"
            style={{ flex: 1 }}
          />
          <button onClick={handleScan} className="btn btn-primary">
            Scan
          </button>
        </div>

        {scanResult && (
          <div className="scanner-result">
            <h4>{scanResult.name}</h4>
            <p><strong>SKU:</strong> {scanResult.sku}</p>
            <p><strong>Barcode:</strong> {scanResult.barcode}</p>
            <p><strong>Category:</strong> {scanResult.category}</p>
            <p><strong>Unit:</strong> {scanResult.unit}</p>
            {scanResult.available_inventory.length > 0 && (
              <div>
                <strong>Available Inventory:</strong>
                <ul>
                  {scanResult.available_inventory.map((inv, idx) => (
                    <li key={idx}>
                      Shelf ID: {inv.shelf_id}, Qty: {inv.quantity}
                      {inv.batch_lot && `, Batch: ${inv.batch_lot}`}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Operation Forms */}
      {activeTab === 'inbound' && (
        <div className="card">
          <h3>Receive Goods (Inbound)</h3>
          <form onSubmit={handleInbound}>
            <div className="form-grid">
              <div className="form-group">
                <label>Item ID*</label>
                <input
                  type="number"
                  value={formData.item_id}
                  onChange={(e) => setFormData({ ...formData, item_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>Shelf ID*</label>
                <input
                  type="number"
                  value={formData.to_shelf_id}
                  onChange={(e) => setFormData({ ...formData, to_shelf_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>Quantity*</label>
                <input
                  type="number"
                  value={formData.quantity}
                  onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                  required
                  min="1"
                />
              </div>

              <div className="form-group">
                <label>Batch/Lot Number</label>
                <input
                  type="text"
                  value={formData.batch_lot}
                  onChange={(e) => setFormData({ ...formData, batch_lot: e.target.value })}
                />
              </div>

              <div className="form-group">
                <label>Expiry Date</label>
                <input
                  type="date"
                  value={formData.expiry_date}
                  onChange={(e) => setFormData({ ...formData, expiry_date: e.target.value })}
                />
              </div>

              <div className="form-group">
                <label>Unit Price</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.unit_price}
                  onChange={(e) => setFormData({ ...formData, unit_price: e.target.value })}
                />
              </div>

              <div className="form-group">
                <label>Reference Number</label>
                <input
                  type="text"
                  value={formData.reference_number}
                  onChange={(e) => setFormData({ ...formData, reference_number: e.target.value })}
                  placeholder="PO number, DO number, etc."
                />
              </div>
            </div>

            <div className="form-group">
              <label>Notes</label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                rows="3"
              />
            </div>

            <button type="submit" className="btn btn-success">Receive Goods</button>
          </form>
        </div>
      )}

      {activeTab === 'outbound' && (
        <div className="card">
          <h3>Issue Goods (Outbound)</h3>
          <form onSubmit={handleOutbound}>
            <div className="form-grid">
              <div className="form-group">
                <label>Item ID*</label>
                <input
                  type="number"
                  value={formData.item_id}
                  onChange={(e) => setFormData({ ...formData, item_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>From Shelf ID*</label>
                <input
                  type="number"
                  value={formData.from_shelf_id}
                  onChange={(e) => setFormData({ ...formData, from_shelf_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>Quantity*</label>
                <input
                  type="number"
                  value={formData.quantity}
                  onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                  required
                  min="1"
                />
              </div>

              <div className="form-group">
                <label>Batch/Lot Number</label>
                <input
                  type="text"
                  value={formData.batch_lot}
                  onChange={(e) => setFormData({ ...formData, batch_lot: e.target.value })}
                />
              </div>

              <div className="form-group">
                <label>Reference Number</label>
                <input
                  type="text"
                  value={formData.reference_number}
                  onChange={(e) => setFormData({ ...formData, reference_number: e.target.value })}
                />
              </div>
            </div>

            <div className="form-group">
              <label>Notes</label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                rows="3"
              />
            </div>

            <button type="submit" className="btn btn-danger">Issue Goods</button>
          </form>
        </div>
      )}

      {activeTab === 'movement' && (
        <div className="card">
          <h3>Stock Movement</h3>
          <form onSubmit={handleMovement}>
            <div className="form-grid">
              <div className="form-group">
                <label>Item ID*</label>
                <input
                  type="number"
                  value={formData.item_id}
                  onChange={(e) => setFormData({ ...formData, item_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>From Shelf ID*</label>
                <input
                  type="number"
                  value={formData.from_shelf_id}
                  onChange={(e) => setFormData({ ...formData, from_shelf_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>To Shelf ID*</label>
                <input
                  type="number"
                  value={formData.to_shelf_id}
                  onChange={(e) => setFormData({ ...formData, to_shelf_id: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>Quantity*</label>
                <input
                  type="number"
                  value={formData.quantity}
                  onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                  required
                  min="1"
                />
              </div>

              <div className="form-group">
                <label>Batch/Lot Number</label>
                <input
                  type="text"
                  value={formData.batch_lot}
                  onChange={(e) => setFormData({ ...formData, batch_lot: e.target.value })}
                />
              </div>
            </div>

            <div className="form-group">
              <label>Notes</label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                rows="3"
              />
            </div>

            <button type="submit" className="btn btn-primary">Move Stock</button>
          </form>
        </div>
      )}
    </div>
  );
}

export default Operations;
