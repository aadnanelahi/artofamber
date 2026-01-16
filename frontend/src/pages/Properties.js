import React, { useEffect, useState } from 'react';
import { Card, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Input from '../components/ui/Input';
import { propertiesAPI, projectsAPI, usersAPI } from '../lib/api';
import { formatCurrency } from '../lib/utils';
import { Home, Edit2, Trash2, UserPlus } from 'lucide-react';
import { toast } from 'sonner';

const Properties = () => {
  const [properties, setProperties] = useState([]);
  const [projects, setProjects] = useState([]);
  const [clients, setClients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [editingProperty, setEditingProperty] = useState(null);
  const [formData, setFormData] = useState({
    project_id: '',
    unit: '',
    price: '',
    total_price: '',
    status: 'available',
    images: [],
    client_id: ''
  });
  const [assignClientId, setAssignClientId] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [propertiesRes, projectsRes, usersRes] = await Promise.all([
        propertiesAPI.getAll(),
        projectsAPI.getAll(),
        usersAPI.getAll()
      ]);
      setProperties(propertiesRes.data);
      setProjects(projectsRes.data);
      setClients(usersRes.data.filter(u => u.role === 'client'));
    } catch (error) {
      toast.error('Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const propertyData = {
        ...formData,
        price: parseFloat(formData.price),
        total_price: parseFloat(formData.total_price),
        images: formData.images.length > 0 ? formData.images : ['https://images.unsplash.com/photo-1746458258536-b9ee5db20a73?w=800&h=600&fit=crop']
      };

      if (editingProperty) {
        await propertiesAPI.update(editingProperty.id, propertyData);
        toast.success('Property updated successfully');
      } else {
        await propertiesAPI.create(propertyData);
        toast.success('Property created successfully');
      }
      
      setShowForm(false);
      setEditingProperty(null);
      resetForm();
      fetchData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to save property');
    }
  };

  const handleEdit = (property) => {
    setEditingProperty(property);
    setFormData({
      project_id: property.project_id,
      unit: property.unit,
      price: property.price,
      total_price: property.total_price,
      status: property.status,
      images: property.images,
      client_id: property.client_id || ''
    });
    setShowForm(true);
  };

  const handleDelete = async (propertyId) => {
    if (!window.confirm('Are you sure you want to delete this property?')) return;
    
    try {
      await propertiesAPI.delete(propertyId);
      toast.success('Property deleted successfully');
      fetchData();
    } catch (error) {
      toast.error('Failed to delete property');
    }
  };

  const handleAssignProperty = async () => {
    if (!assignClientId) {
      toast.error('Please select a client');
      return;
    }

    try {
      await propertiesAPI.update(selectedProperty.id, {
        ...selectedProperty,
        client_id: assignClientId,
        status: 'sold'
      });
      toast.success('Property assigned to client successfully');
      setShowAssignModal(false);
      setSelectedProperty(null);
      setAssignClientId('');
      fetchData();
    } catch (error) {
      toast.error('Failed to assign property');
    }
  };

  const openAssignModal = (property) => {
    setSelectedProperty(property);
    setAssignClientId(property.client_id || '');
    setShowAssignModal(true);
  };

  const resetForm = () => {
    setFormData({
      project_id: '',
      unit: '',
      price: '',
      total_price: '',
      status: 'available',
      images: [],
      client_id: ''
    });
  };

  const handleCancel = () => {
    setShowForm(false);
    setEditingProperty(null);
    resetForm();
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="space-y-6" data-testid="properties-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Properties</h1>
          <p className="text-muted-foreground">Manage property inventory</p>
        </div>
        <Button onClick={() => setShowForm(true)} data-testid="add-property-btn">
          <Home size={18} />
          Add Property
        </Button>
      </div>

      {showForm && (
        <Card data-testid="property-form-card">
          <CardContent className="p-6">
            <h3 className="text-lg font-semibold mb-4">
              {editingProperty ? 'Edit Property' : 'Create New Property'}
            </h3>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Project</label>
                  <select
                    value={formData.project_id}
                    onChange={(e) => setFormData({ ...formData, project_id: e.target.value })}
                    required
                    className="w-full h-10 rounded-md border border-input bg-white px-3 py-2 text-sm"
                    data-testid="property-project-select"
                  >
                    <option value="">Select Project</option>
                    {projects.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Unit Number</label>
                  <Input
                    value={formData.unit}
                    onChange={(e) => setFormData({ ...formData, unit: e.target.value })}
                    required
                    placeholder="e.g., #A-305"
                    data-testid="property-unit-input"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Installment Price</label>
                  <Input
                    type="number"
                    value={formData.price}
                    onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                    required
                    placeholder="5000"
                    data-testid="property-price-input"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Total Price</label>
                  <Input
                    type="number"
                    value={formData.total_price}
                    onChange={(e) => setFormData({ ...formData, total_price: e.target.value })}
                    required
                    placeholder="50000"
                    data-testid="property-total-price-input"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Status</label>
                  <select
                    value={formData.status}
                    onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                    className="w-full h-10 rounded-md border border-input bg-white px-3 py-2 text-sm"
                    data-testid="property-status-select"
                  >
                    <option value="available">Available</option>
                    <option value="reserved">Reserved</option>
                    <option value="sold">Sold</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Assign to Client (Optional)</label>
                  <select
                    value={formData.client_id}
                    onChange={(e) => setFormData({ ...formData, client_id: e.target.value })}
                    className="w-full h-10 rounded-md border border-input bg-white px-3 py-2 text-sm"
                    data-testid="property-client-select"
                  >
                    <option value="">No Client</option>
                    {clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                  </select>
                </div>
              </div>
              <div className="flex gap-3">
                <Button type="submit" data-testid="property-submit-btn">
                  {editingProperty ? 'Update Property' : 'Create Property'}
                </Button>
                <Button type="button" variant="ghost" onClick={handleCancel}>
                  Cancel
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {showAssignModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" data-testid="assign-modal">
          <Card className="w-full max-w-md">
            <CardContent className="p-6">
              <h3 className="text-lg font-semibold mb-4">Assign Property to Client</h3>
              <p className="text-sm text-muted-foreground mb-4">
                Property: <strong>{selectedProperty?.unit}</strong>
              </p>
              <div className="mb-4">
                <label className="block text-sm font-medium mb-2">Select Client</label>
                <select
                  value={assignClientId}
                  onChange={(e) => setAssignClientId(e.target.value)}
                  className="w-full h-10 rounded-md border border-input bg-white px-3 py-2 text-sm"
                  data-testid="assign-client-select"
                >
                  <option value="">Select Client</option>
                  {clients.map(c => <option key={c.id} value={c.id}>{c.name} ({c.email})</option>)}
                </select>
              </div>
              <div className="flex gap-3">
                <Button onClick={handleAssignProperty} data-testid="confirm-assign-btn">
                  Assign Property
                </Button>
                <Button variant="ghost" onClick={() => {
                  setShowAssignModal(false);
                  setSelectedProperty(null);
                  setAssignClientId('');
                }}>
                  Cancel
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {properties.map((property) => (
          <Card key={property.id} data-testid={`property-card-${property.id}`}>
            <div className="h-48 bg-gradient-to-br from-[#8B1538]/20 to-[#4A0E2A]/20 relative">
              <img src={property.images[0]} alt={property.unit} className="w-full h-full object-cover" />
              <Badge status={property.status} className="absolute top-3 right-3">{property.status}</Badge>
            </div>
            <CardContent className="p-5">
              <h3 className="text-xl font-bold mb-2">{property.unit}</h3>
              <div className="space-y-1 text-sm mb-4">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Price:</span>
                  <span className="font-semibold">{formatCurrency(property.total_price)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Balance:</span>
                  <span className="font-semibold text-amber-600">{formatCurrency(property.balance)}</span>
                </div>
                {property.client_id && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Assigned:</span>
                    <Badge status="active">Client</Badge>
                  </div>
                )}
              </div>
              
              <div className="flex flex-wrap gap-2">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => handleEdit(property)}
                  data-testid={`edit-property-${property.id}`}
                >
                  <Edit2 size={14} />
                  Edit
                </Button>
                <Button
                  size="sm"
                  variant="secondary"
                  onClick={() => openAssignModal(property)}
                  data-testid={`assign-property-${property.id}`}
                >
                  <UserPlus size={14} />
                  Assign
                </Button>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => handleDelete(property.id)}
                  data-testid={`delete-property-${property.id}`}
                >
                  <Trash2 size={14} className="text-red-600" />
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default Properties;
