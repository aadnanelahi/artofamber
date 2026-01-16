import React from 'react';
import { useAuth } from '../../context/AuthContext';
import { LogOut } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const Header = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getRoleDisplay = () => {
    if (user?.role === 'super_admin') return 'Super Admin';
    if (user?.role === 'admin') return 'Admin';
    return user?.name || 'Client';
  };

  return (
    <div className="h-16 bg-white/80 backdrop-blur-md border-b border-border/40 sticky top-0 z-40 flex items-center justify-end px-8 gap-4">
      <div className="flex items-center gap-4">
        <div className="text-right">
          <p className="text-sm text-muted-foreground">Welcome,</p>
          <p className="text-base font-semibold text-foreground" data-testid="user-role-greeting">{getRoleDisplay()}</p>
        </div>
        <img
          src={user?.avatar || 'https://i.pravatar.cc/150?img=1'}
          alt={user?.name}
          className="w-12 h-12 rounded-full object-cover border-2 border-[#D4AF37]"
          data-testid="user-avatar"
        />
        <button
          onClick={handleLogout}
          data-testid="logout-button"
          className="ml-2 p-2 rounded-lg hover:bg-stone-100 transition-colors"
          title="Logout"
        >
          <LogOut size={20} className="text-stone-600" />
        </button>
      </div>
    </div>
  );
};

export default Header;
