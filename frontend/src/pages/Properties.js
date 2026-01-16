import React, { useEffect, useState } from 'react';
import { Card, CardContent } from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { propertiesAPI } from '../lib/api';
import { formatCurrency } from '../lib/utils';
import { toast } from 'sonner';

const Properties = () => {
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProperties();
  }, []);

  const fetchProperties = async () => {
    try {
      const response = await propertiesAPI.getAll();
      setProperties(response.data);
    } catch (error) {
      toast.error('Failed to fetch properties');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="space-y-6" data-testid="properties-page">
      <div>
        <h1 className="text-3xl font-bold">Properties</h1>
        <p className="text-muted-foreground">Manage property inventory</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {properties.map((property) => (
          <Card key={property.id} data-testid={`property-card-${property.id}`}>
            <div className="h-48 bg-gradient-to-br from-[#8B1538]/20 to-[#4A0E2A]/20 relative">
              <img src={property.images[0]} alt={property.unit} className="w-full h-full object-cover" />
              <Badge status={property.status} className="absolute top-3 right-3">{property.status}</Badge>
            </div>
            <CardContent className="p-5">
              <h3 className="text-xl font-bold mb-2">{property.unit}</h3>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Price:</span>
                  <span className="font-semibold">{formatCurrency(property.total_price)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Balance:</span>
                  <span className="font-semibold text-amber-600">{formatCurrency(property.balance)}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default Properties;
