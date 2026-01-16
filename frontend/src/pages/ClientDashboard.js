import React, { useEffect, useState } from 'react';
import { Card, CardContent, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import { propertiesAPI, installmentsAPI, paymentsAPI } from '../lib/api';
import { formatCurrency, formatDate } from '../lib/utils';
import { CircularProgressbar, buildStyles } from 'react-circular-progressbar';
import 'react-circular-progressbar/dist/styles.css';
import { Download, Upload } from 'lucide-react';
import { toast } from 'sonner';

const ClientDashboard = () => {
  const [properties, setProperties] = useState([]);
  const [installments, setInstallments] = useState([]);
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [propertiesRes, installmentsRes, paymentsRes] = await Promise.all([
          propertiesAPI.getAll(),
          installmentsAPI.getAll(),
          paymentsAPI.getAll()
        ]);
        
        setProperties(propertiesRes.data);
        setInstallments(installmentsRes.data);
        setPayments(paymentsRes.data);
      } catch (error) {
        console.error('Failed to fetch data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const handleDownloadStatement = async (propertyId) => {
    try {
      const response = await paymentsAPI.downloadStatement(propertyId);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `statement_${propertyId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Statement downloaded successfully');
    } catch (error) {
      toast.error('Failed to download statement');
    }
  };

  if (loading) {
    return <div className="flex items-center justify-center h-full">Loading...</div>;
  }

  const totalPaid = payments.filter(p => p.status === 'paid').reduce((sum, p) => sum + p.amount, 0);
  const totalDue = properties.reduce((sum, p) => sum + p.balance, 0);
  const paymentProgress = properties[0] ? ((properties[0].paid_amount / properties[0].total_price) * 100).toFixed(0) : 0;

  return (
    <div className="space-y-6" data-testid="client-dashboard">
      <div>
        <h1 className="text-3xl font-bold mb-2">Welcome, Sarah!</h1>
        <p className="text-muted-foreground">Here is the latest update on your properties and payments.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card data-testid="properties-summary-card">
          <CardContent className="p-6">
            <div className="flex items-start gap-4">
              <div className="w-20 h-20 bg-[#8B1538]/10 rounded-lg flex items-center justify-center flex-shrink-0">
                <img src="https://images.unsplash.com/photo-1746458258536-b9ee5db20a73?w=100&h=100&fit=crop" alt="Property" className="w-full h-full object-cover rounded-lg" />
              </div>
              <div className="flex-1">
                <h3 className="text-2xl font-bold mb-1">{properties.length}</h3>
                <p className="text-sm text-muted-foreground">Properties</p>
                {properties.map((p, idx) => (
                  <p key={idx} className="text-xs text-muted-foreground mt-1">
                    Amber Residencia {p.unit}
                  </p>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="payment-progress-card">
          <CardContent className="p-6">
            <div className="flex items-center gap-6">
              <div className="w-24 h-24">
                <CircularProgressbar
                  value={paymentProgress}
                  text={`${paymentProgress}%`}
                  styles={buildStyles({
                    textSize: '20px',
                    pathColor: '#8B1538',
                    textColor: '#8B1538',
                    trailColor: '#F5F5F4',
                  })}
                />
              </div>
              <div className="flex-1">
                <h3 className="text-2xl font-bold text-[#8B1538] mb-1">{formatCurrency(totalPaid)}</h3>
                <p className="text-sm text-muted-foreground mb-2">Payment Progress</p>
                <p className="text-xs text-muted-foreground">
                  Paid {payments.filter(p => p.status === 'paid').length} of 10 Installments
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-6">
          <CardTitle>My Properties</CardTitle>
          {properties.map((property) => (
            <Card key={property.id} data-testid={`property-card-${property.unit}`}>
              <div className="relative h-48 bg-gradient-to-br from-[#8B1538]/20 to-[#4A0E2A]/20">
                <img
                  src={property.images[0] || 'https://images.unsplash.com/photo-1746458258536-b9ee5db20a73?w=800&h=600&fit=crop'}
                  alt={property.unit}
                  className="w-full h-full object-cover"
                />
                <Badge status={property.status} className="absolute top-4 right-4">
                  {property.status}
                </Badge>
              </div>
              <CardContent className="p-6">
                <h3 className="text-xl font-bold mb-2">Amber Residencia</h3>
                <p className="text-2xl font-bold text-[#8B1538] mb-1">{property.unit}</p>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Total:</span>
                    <span className="font-semibold">{formatCurrency(property.total_price)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Paid:</span>
                    <span className="font-semibold text-emerald-600">{formatCurrency(property.paid_amount)}</span>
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

        <div className="space-y-6">
          <Card data-testid="payment-schedule-card">
            <CardContent className="p-6">
              <CardTitle className="mb-4">Payment Schedule</CardTitle>
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {installments.slice(0, 3).map((installment, idx) => (
                  <div key={idx} className="bg-[#8B1538]/5 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <div>
                        <p className="font-medium">{idx + 7}th Installment</p>
                        <p className="text-sm text-muted-foreground">Due on {installment.due_date}</p>
                      </div>
                      <Badge status="pending">Pending</Badge>
                    </div>
                    <div className="flex items-center justify-between mt-3">
                      <p className="text-xl font-bold">{formatCurrency(installment.amount)}</p>
                      <Button size="sm" data-testid={`pay-now-btn-${idx}`}>
                        Pay Now
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card data-testid="payment-actions-card">
            <CardContent className="p-6">
              <CardTitle className="mb-4">Payment Actions</CardTitle>
              <div className="space-y-3">
                <Button
                  variant="secondary"
                  className="w-full justify-start"
                  data-testid="upload-payment-proof-btn"
                >
                  <Upload size={18} />
                  Upload Payment Proof
                </Button>
                <Button
                  variant="outline"
                  className="w-full justify-start"
                  onClick={() => properties[0] && handleDownloadStatement(properties[0].id)}
                  data-testid="download-statement-btn"
                >
                  <Download size={18} />
                  Download Statement
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default ClientDashboard;
