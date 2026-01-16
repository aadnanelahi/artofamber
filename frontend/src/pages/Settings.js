import React from 'react';
import { Card, CardContent } from '../components/ui/Card';
import { useAuth } from '../context/AuthContext';

const Settings = () => {
  const { user } = useAuth();

  return (
    <div className="space-y-6" data-testid="settings-page">
      <div>
        <h1 className="text-3xl font-bold">Settings</h1>
        <p className="text-muted-foreground">Manage your account settings</p>
      </div>

      <Card>
        <CardContent className="p-6">
          <h3 className="text-lg font-semibold mb-4">Profile Information</h3>
          <div className="space-y-4">
            <div className="flex items-center gap-4">
              <img src={user?.avatar || 'https://i.pravatar.cc/100'} alt={user?.name} className="w-20 h-20 rounded-full" />
              <div>
                <p className="font-semibold text-lg">{user?.name}</p>
                <p className="text-sm text-muted-foreground">{user?.email}</p>
                <p className="text-xs text-muted-foreground mt-1">Role: {user?.role?.replace('_', ' ')}</p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-6">
          <h3 className="text-lg font-semibold mb-4">Change Password</h3>
          <p className="text-sm text-muted-foreground">Update your password to keep your account secure</p>
        </CardContent>
      </Card>
    </div>
  );
};

export default Settings;
