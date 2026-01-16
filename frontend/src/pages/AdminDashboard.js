import React, { useEffect, useState } from 'react';
import { Card, CardContent, CardTitle } from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { Building2, Users, DollarSign, TrendingUp } from 'lucide-react';
import { dashboardAPI, paymentsAPI } from '../lib/api';
import { formatCurrency, formatDate } from '../lib/utils';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [recentPayments, setRecentPayments] = useState([]);
  const [recentActivity, setRecentActivity] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, paymentsRes, activityRes] = await Promise.all([
          dashboardAPI.getStats(),
          paymentsAPI.getAll(),
          dashboardAPI.getRecentActivity()
        ]);
        
        setStats(statsRes.data);
        setRecentPayments(paymentsRes.data.slice(0, 5));
        setRecentActivity(activityRes.data);
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const salesData = [
    { month: 'Nov', sales: 45000 },
    { month: 'Dec', sales: 52000 },
    { month: 'Jan', sales: 65000 },
    { month: 'Feb', sales: 70000 },
    { month: 'Mar', sales: 85000 },
    { month: 'Apr', sales: 90000 },
  ];

  if (loading) {
    return <div className="flex items-center justify-center h-full">Loading...</div>;
  }

  return (
    <div className="space-y-6" data-testid="admin-dashboard">
      <div>
        <h1 className="text-3xl font-bold mb-2">Welcome to your Admin Dashboard</h1>
        <p className="text-muted-foreground">Here is the latest overview of your business.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card data-testid="admin-stat-projects">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Total Projects</p>
                <h2 className="text-3xl font-bold">{stats?.total_projects || 0}</h2>
              </div>
              <div className="w-16 h-16 bg-[#8B1538]/10 rounded-lg flex items-center justify-center">
                <Building2 size={28} className="text-[#8B1538]" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="admin-stat-clients">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Total Clients</p>
                <h2 className="text-3xl font-bold">{stats?.total_clients || 0}</h2>
              </div>
              <div className="w-16 h-16 bg-emerald-500/10 rounded-lg flex items-center justify-center">
                <Users size={28} className="text-emerald-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="admin-stat-sales">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Total Sales</p>
                <h2 className="text-3xl font-bold">{formatCurrency(stats?.total_sales || 0)}</h2>
              </div>
              <div className="w-16 h-16 bg-[#D4AF37]/10 rounded-lg flex items-center justify-center">
                <DollarSign size={28} className="text-[#D4AF37]" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card data-testid="admin-stat-outstanding">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Outstanding</p>
                <h2 className="text-3xl font-bold">{formatCurrency(stats?.outstanding_payments || 0)}</h2>
              </div>
              <div className="w-16 h-16 bg-amber-500/10 rounded-lg flex items-center justify-center">
                <TrendingUp size={28} className="text-amber-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card data-testid="sales-overview-chart">
        <CardContent className="p-6">
          <div className="flex items-center justify-between mb-6">
            <CardTitle>Sales Overview</CardTitle>
            <select className="text-sm border rounded-lg px-3 py-1.5">
              <option>Last 6 Months</option>
            </select>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={salesData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="month" stroke="#888" />
              <YAxis stroke="#888" />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="sales" stroke="#8B1538" strokeWidth={2} dot={{ fill: '#8B1538', r: 5 }} />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card data-testid="recent-activity-card">
          <CardContent className="p-6">
            <CardTitle className="mb-4">Recent Activity</CardTitle>
            <div className="space-y-4">
              {recentActivity.users?.slice(0, 3).map((user) => (
                <div key={user.id} className="flex items-start gap-3 pb-3 border-b last:border-0">
                  <img src={user.avatar || 'https://i.pravatar.cc/40'} alt={user.name} className="w-10 h-10 rounded-full" />
                  <div className="flex-1">
                    <p className="text-sm font-medium">Added new client: {user.name}</p>
                    <p className="text-xs text-muted-foreground">Admin • 5 minutes ago</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card data-testid="recent-payments-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-4">
              <CardTitle>Recent Payments</CardTitle>
              <a href="/payments" className="text-sm text-[#8B1538] hover:underline">View All →</a>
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
      </div>
    </div>
  );
};

export default AdminDashboard;
