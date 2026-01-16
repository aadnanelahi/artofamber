import React from 'react';
import { Card, CardContent } from '../components/ui/Card';

const Reports = () => {
  return (
    <div className="space-y-6" data-testid="reports-page">
      <div>
        <h1 className="text-3xl font-bold">Reports</h1>
        <p className="text-muted-foreground">Generate and view business reports</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card>
          <CardContent className="p-6">
            <h3 className="text-lg font-semibold mb-2">Sales Report</h3>
            <p className="text-sm text-muted-foreground mb-4">View total sales and revenue</p>
            <button className="text-sm text-[#8B1538] hover:underline">Generate Report →</button>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <h3 className="text-lg font-semibold mb-2">Payment Report</h3>
            <p className="text-sm text-muted-foreground mb-4">Track payment history</p>
            <button className="text-sm text-[#8B1538] hover:underline">Generate Report →</button>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <h3 className="text-lg font-semibold mb-2">Outstanding Report</h3>
            <p className="text-sm text-muted-foreground mb-4">View pending payments</p>
            <button className="text-sm text-[#8B1538] hover:underline">Generate Report →</button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Reports;
