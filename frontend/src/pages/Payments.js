import React, { useEffect, useState } from 'react';
import { Card, CardContent } from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { paymentsAPI } from '../lib/api';
import { formatCurrency, formatDate } from '../lib/utils';
import { toast } from 'sonner';

const Payments = () => {
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPayments();
  }, []);

  const fetchPayments = async () => {
    try {
      const response = await paymentsAPI.getAll();
      setPayments(response.data);
    } catch (error) {
      toast.error('Failed to fetch payments');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="space-y-6" data-testid="payments-page">
      <div>
        <h1 className="text-3xl font-bold">Payments</h1>
        <p className="text-muted-foreground">Track all payment transactions</p>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="overflow-x-auto">
            <table className="w-full" data-testid="payments-table">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-3 px-4 font-semibold">Installment #</th>
                  <th className="text-left py-3 px-4 font-semibold">Amount</th>
                  <th className="text-left py-3 px-4 font-semibold">Date</th>
                  <th className="text-left py-3 px-4 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                {payments.map((payment) => (
                  <tr key={payment.id} className="border-b last:border-0" data-testid={`payment-row-${payment.id}`}>
                    <td className="py-3 px-4 font-medium">#{payment.installment_number}</td>
                    <td className="py-3 px-4 font-semibold">{formatCurrency(payment.amount)}</td>
                    <td className="py-3 px-4 text-muted-foreground">{formatDate(payment.date)}</td>
                    <td className="py-3 px-4">
                      <Badge status={payment.status}>{payment.status}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Payments;
