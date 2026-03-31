import { useAuth } from '../contexts/AuthContext';


export default function Header() {
  const { user, logout } = useAuth();

  return (
    <header className="header">
      <div className="header-brand">
        <span className="header-logo">✓</span>
        <span className="header-title">TaskFlow</span>
      </div>
      <div className="header-user">
        <span className="header-email">{user?.email}</span>
        <button id="logout-btn" className="btn-ghost" onClick={logout}>
          Sign Out
        </button>
      </div>
    </header>
  );
}
