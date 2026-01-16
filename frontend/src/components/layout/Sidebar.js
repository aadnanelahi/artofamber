import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  Users, 
  Building2, 
  Home, 
  CreditCard, 
  FileText, 
  Settings,
  UserPlus,
  FolderPlus
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

const Sidebar = () => {
  const { user } = useAuth();

  const getSidebarMenu = () => {
    if (user?.role === 'super_admin') {
      return [
        { icon: LayoutDashboard, label: 'Dashboard', path: '/dashboard', testId: 'nav-dashboard' },
        { icon: Users, label: 'Users', path: '/users', testId: 'nav-users' },
        { icon: Building2, label: 'Projects', path: '/projects', testId: 'nav-projects' },
        { icon: Home, label: 'Properties', path: '/properties', testId: 'nav-properties' },
        { icon: CreditCard, label: 'Payments', path: '/payments', testId: 'nav-payments' },
        { icon: FileText, label: 'Reports', path: '/reports', testId: 'nav-reports' },
        { icon: Settings, label: 'Settings', path: '/settings', testId: 'nav-settings' },
      ];
    } else if (user?.role === 'admin') {
      return [
        { icon: LayoutDashboard, label: 'Dashboard', path: '/dashboard', testId: 'nav-dashboard' },
        { icon: Building2, label: 'Projects', path: '/projects', testId: 'nav-projects' },
        { icon: Home, label: 'Properties', path: '/properties', testId: 'nav-properties' },
        { icon: Users, label: 'Clients', path: '/clients', testId: 'nav-clients' },
        { icon: CreditCard, label: 'Payments', path: '/payments', testId: 'nav-payments' },
        { icon: FileText, label: 'Reports', path: '/reports', testId: 'nav-reports' },
        { icon: Settings, label: 'Settings', path: '/settings', testId: 'nav-settings' },
      ];
    } else {
      return [
        { icon: LayoutDashboard, label: 'Dashboard', path: '/dashboard', testId: 'nav-dashboard' },
        { icon: Home, label: 'My Properties', path: '/my-properties', testId: 'nav-my-properties' },
        { icon: CreditCard, label: 'Payments', path: '/payments', testId: 'nav-payments' },
        { icon: Settings, label: 'Profile & Settings', path: '/settings', testId: 'nav-settings' },
      ];
    }
  };

  const getQuickActions = () => {
    if (user?.role === 'super_admin') {
      return [];
    } else if (user?.role === 'admin') {
      return [
        { icon: UserPlus, label: 'Add User', path: '/users/create', testId: 'quick-add-user' },
        { icon: FolderPlus, label: 'Create Project', path: '/projects/create', testId: 'quick-create-project' },
      ];
    }
    return [];
  };

  return (
    <div className="h-screen w-64 sidebar-bg text-white flex flex-col fixed left-0 top-0 z-50">
      <div className="p-6 border-b border-white/10">
        <h1 className="text-2xl font-bold tracking-wider" style={{ fontFamily: 'Playfair Display, serif' }}>
          AMBER
        </h1>
        <p className="text-xs text-white/70 tracking-widest mt-1">DEVELOPMENTS</p>
      </div>

      <nav className="flex-1 py-6 overflow-y-auto">
        <ul className="space-y-1 px-3">
          {getSidebarMenu().map((item) => {
            const Icon = item.icon;
            return (
              <li key={item.path}>
                <NavLink
                  to={item.path}
                  data-testid={item.testId}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 ${isActive
                      ? 'bg-white/20 text-white'
                      : 'text-white/70 hover:bg-white/10 hover:text-white'
                    }`
                  }
                >
                  <Icon size={20} strokeWidth={1.5} />
                  <span className="text-sm font-medium">{item.label}</span>
                </NavLink>
              </li>
            );
          })}
        </ul>

        {getQuickActions().length > 0 && (
          <div className="mt-8 px-3">
            <p className="text-xs text-white/50 uppercase tracking-wider px-4 mb-3">Quick Actions</p>
            <ul className="space-y-2">
              {getQuickActions().map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.path}>
                    <NavLink
                      to={item.path}
                      data-testid={item.testId}
                      className="flex items-center gap-3 px-4 py-3 rounded-lg bg-[#D4AF37]/10 text-[#D4AF37] hover:bg-[#D4AF37]/20 transition-all duration-200"
                    >
                      <Icon size={18} strokeWidth={1.5} />
                      <span className="text-sm font-medium">{item.label}</span>
                    </NavLink>
                  </li>
                );
              })}
            </ul>
          </div>
        )}
      </nav>
    </div>
  );
};

export default Sidebar;
