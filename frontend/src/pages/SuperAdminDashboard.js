import React, { useEffect, useState } from 'react';
import { Card, CardContent, CardTitle } from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { Building2, Users, DollarSign, AlertTriangle, TrendingUp } from 'lucide-react';
import { dashboardAPI, paymentsAPI, propertiesAPI } from '../lib/api';
import { formatCurrency, formatDate } from '../lib/utils';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const SuperAdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [recentPayments, setRecentPayments] = useState([]);
  const [overduePayments, setOverduePayments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, paymentsRes, overdueRes] = await Promise.all([
          dashboardAPI.getStats(),
          paymentsAPI.getAll(),
          dashboardAPI.getOverduePayments()
        ]);
        
        setStats(statsRes.data);
        setRecentPayments(paymentsRes.data.slice(0, 5));
        setOverduePayments(overdueRes.data.slice(0, 5));
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const chartData = [
    { month: 'Jan', collections: 65000, outstanding: 25000 },
    { month: 'Feb', collections: 70000, outstanding: 30000 },
    { month: 'Mar', collections: 85000, outstanding: 28000 },
    { month: 'Apr', collections: 90000, outstanding: 35000 },
  ];

  if (loading) {
    return <div className="flex items-center justify-center h-full">Loading...</div>;
  }

  return (
    <div className="space-y-6" data-testid="super-admin-dashboard">
      <div>
        <h1 className="text-3xl font-bold mb-2">Welcome, Super Admin!</h1>
        <p className="text-muted-foreground">Here's an overview of the current status.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card data-testid="stat-card-projects">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Total Projects</p>
                <h2 className="text-3xl font-bold">{stats?.total_projects || 0}</h2>
                <p className="text-xs text-muted-foreground mt-1">
                  {stats?.ongoing_projects || 0} Ongoing / {stats?.completed_projects || 0} Completed
                </p>
              </div>
              <div className="w-16 h-16 bg-[#8B1538]/10 rounded-lg flex items-center justify-center">
                <Building2 size={28} className="text-[#8B1538]" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="stat-card-clients">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Total Clients</p>
                <h2 className="text-3xl font-bold">{stats?.total_clients || 0}</h2>
                <p className="text-xs text-emerald-600 mt-1">+25 New This Month</p>
              </div>
              <div className="w-16 h-16 bg-emerald-500/10 rounded-lg flex items-center justify-center">
                <Users size={28} className="text-emerald-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="stat-card-collected">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Collected Amount</p>
                <h2 className="text-3xl font-bold">{formatCurrency(stats?.total_sales || 0)}</h2>
                <p className="text-xs text-emerald-600 mt-1">+$30,000 this month</p>
              </div>
              <div className="w-16 h-16 bg-[#D4AF37]/10 rounded-lg flex items-center justify-center">
                <DollarSign size={28} className="text-[#D4AF37]" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="stat-card-outstanding">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Outstanding Payments</p>
                <h2 className="text-3xl font-bold">{formatCurrency(stats?.outstanding_payments || 0)}</h2>
                <p className="text-xs text-amber-600 mt-1 flex items-center gap-1">
                  <AlertTriangle size={12} />
                  10 Late payments
                </p>
              </div>
              <div className="w-16 h-16 bg-amber-500/10 rounded-lg flex items-center justify-center">
                <TrendingUp size={28} className="text-amber-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card data-testid="collections-chart-card">
        <CardContent className="p-6">
          <div className="flex items-center justify-between mb-6">
            <CardTitle>Collections vs Outstanding</CardTitle>
            <select className="text-sm border rounded-lg px-3 py-1.5">
              <option>Last 4 Months</option>
            </select>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="month" stroke="#888" />
              <YAxis stroke="#888" />
              <Tooltip />
              <Legend />
              <Bar dataKey="collections" fill="#8B1538" radius={[8, 8, 0, 0]} />
              <Bar dataKey="outstanding" fill="#D4AF37" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card data-testid="latest-payments-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-4">
              <CardTitle>Latest Payments</CardTitle>
              <a href="/payments" className="text-sm text-[#8B1538] hover:underline">
                View All →
              </a>
            </div>
            <div className="space-y-3">
              {recentPayments.map((payment) => (
                <div key={payment.id} className="flex items-center justify-between py-2 border-b last:border-0">
                  <div>
                    <p className="font-medium text-sm">Payment #{payment.installment_number}</p>
                    <p className="text-xs text-muted-foreground">{formatDate(payment.date)}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold">{formatCurrency(payment.amount)}</p>
                    <Badge status={payment.status}>{payment.status}</Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card data-testid="overdue-payments-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-4">
              <CardTitle>Overdue Payments</CardTitle>
              <a href="/payments" className="text-sm text-[#8B1538] hover:underline">
                View All →
              </a>
            </div>
            <div className="space-y-3">
              {overduePayments.length > 0 ? (
                overduePayments.map((installment, idx) => (
                  <div key={idx} className="flex items-center justify-between py-2 border-b last:border-0">
                    <div>
                      <p className="font-medium text-sm">Installment #{installment.installment_number}</p>
                      <p className="text-xs text-red-600">Due: {installment.due_date}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold">{formatCurrency(installment.amount)}</p>
                      <Badge status="overdue">OVERDUE</Badge>
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-sm text-muted-foreground text-center py-4">No overdue payments</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default SuperAdminDashboard;
