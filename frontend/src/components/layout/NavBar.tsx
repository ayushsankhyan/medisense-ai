import { NavLink } from 'react-router-dom';
import { useAuth } from '../../auth/AuthContext';

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `rounded px-3 py-2 text-sm font-medium ${
    isActive ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-100'
  }`;

export function NavBar() {
  const { logout } = useAuth();

  return (
    <nav className="flex items-center justify-between border-b border-slate-200 px-6 py-3">
      <div className="flex items-center gap-2">
        <span className="mr-4 text-lg font-semibold text-slate-900">MediSense AI</span>
        <NavLink to="/dashboard" className={linkClass}>
          Dashboard
        </NavLink>
        <NavLink to="/reports" className={linkClass}>
          Reports
        </NavLink>
        <NavLink to="/upload" className={linkClass}>
          Upload
        </NavLink>
      </div>
      <button
        onClick={logout}
        className="rounded px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100"
      >
        Logout
      </button>
    </nav>
  );
}
