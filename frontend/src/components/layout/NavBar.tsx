import { NavLink } from 'react-router-dom';
import { useAuth } from '../../auth/AuthContext';

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `nav-link rounded px-3 py-2 text-sm font-medium ${
    isActive ? 'is-active' : 'text-slate-600 hover:bg-slate-100'
  }`;

export function NavBar() {
  const { logout } = useAuth();

  return (
    <nav className="med-nav flex items-center justify-between border-b border-slate-200 px-6 py-3">
      <div className="flex items-center gap-2">
        <span className="brand-lockup mr-4 text-lg font-semibold text-slate-900"><span className="brand-mark">M</span><span>MediSense<span className="brand-period">.</span><small>REPORT DESK</small></span></span>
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
        className="logout-link rounded px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100"
      >
        Logout
      </button>
    </nav>
  );
}
