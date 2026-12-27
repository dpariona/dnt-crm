import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, NavLink } from 'react-router-dom';
import { AuthProvider, useAuth } from './auth/AuthContext';
import { ThemeProvider, useTheme } from './context/ThemeContext';
import SplashScreen from './components/SplashScreen';
import LoginPage from './pages/LoginPage';
import SelectEmpresaPage from './pages/SelectEmpresaPage';
import ClientesPage from './pages/ClientesPage';
import ProspectosPage from './pages/ProspectosPage';
import CatalogoPage from './pages/CatalogoPage';
import AsistentePage from './pages/AsistentePage';
import LandingPage from './pages/LandingPage';
import AgendaPage from './pages/AgendaPage';

function Sidebar({ onClose }: { onClose: () => void }) {
  const { usuario, empresaActiva, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `nav-item ${isActive ? 'active' : ''}`;

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-logo">D</div>
        <div>
          <h3>DNT CRM AI</h3>
          <small>Origin Nexus</small>
        </div>
      </div>

      <div className="empresa-card">
        <span className="empresa-label">Empresa activa</span>
        <strong>{empresaActiva?.nombre || 'Sin empresa'}</strong>
        <small className="empresa-rol">{empresaActiva?.rol}</small>
      </div>

      <nav className="sidebar-nav">
        <span className="nav-section-title">Gestión comercial</span>
        <NavLink to="/dashboard" className={linkClass} onClick={onClose}>
          <span className="nav-icon">👥</span> Clientes
        </NavLink>
        <NavLink to="/prospectos" className={linkClass} onClick={onClose}>
          <span className="nav-icon">📊</span> Prospectos (Embudo)
        </NavLink>
        <NavLink to="/catalogo" className={linkClass} onClick={onClose}>
          <span className="nav-icon">📦</span> Catálogo
        </NavLink>
        <NavLink to="/asistente" className={linkClass} onClick={onClose}>
          <span className="nav-icon">🤖</span> Asistente
        </NavLink>
        <NavLink to="/agenda" className={linkClass} onClick={onClose}>
          <span className="nav-icon">📅</span> Agenda
        </NavLink>
      </nav>

      <div className="sidebar-footer">
        <button className="theme-toggle" onClick={toggleTheme} title="Cambiar tema">
          {theme === 'dark' ? '☀️ Modo día' : '🌙 Modo noche'}
        </button>

        <div className="user-card">
          <div className="user-avatar">
            {(usuario?.nombre || usuario?.username || 'U').charAt(0).toUpperCase()}
          </div>
          <div className="user-info">
            <strong>{usuario?.nombre || usuario?.username}</strong>
            <small>{usuario?.email}</small>
          </div>
        </div>

        <button className="btn-logout" onClick={logout}>Cerrar sesión</button>
      </div>
    </aside>
  );
}

function PrivateLayout({ children }: { children: React.ReactNode }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { empresaActiva } = useAuth();

  return (
    <div className="layout">
      {/* Barra superior solo visible en móvil/tablet */}
      <header className="mobile-topbar">
        <button
          className="hamburger-btn"
          onClick={() => setSidebarOpen(true)}
          aria-label="Abrir menú"
        >
          ☰
        </button>
        <div className="mobile-brand">
          <strong>DNT CRM AI</strong>
          {empresaActiva && <small>{empresaActiva.nombre}</small>}
        </div>
      </header>

      {/* Overlay para cerrar el sidebar en móvil */}
      <div
        className={`sidebar-overlay ${sidebarOpen ? 'show' : ''}`}
        onClick={() => setSidebarOpen(false)}
      />

      {/* Sidebar con clase open para deslizar en móvil */}
      <div className={`sidebar-container ${sidebarOpen ? 'open' : ''}`}>
        <Sidebar onClose={() => setSidebarOpen(false)} />
      </div>

      <main className="content">{children}</main>
    </div>
  );
}

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />;
}

export default function App() {
  const [showSplash, setShowSplash] = useState(true);

  useEffect(() => {
    // Evitar que el splash vuelva a mostrarse innecesariamente en hot reloades cortos
    if (!sessionStorage.getItem('dnt_splash_shown')) {
      sessionStorage.setItem('dnt_splash_shown', '1');
    } else {
      setShowSplash(false);
    }
  }, []);

  return (
    <ThemeProvider>
      {showSplash && <SplashScreen onFinish={() => setShowSplash(false)} />}
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/select-empresa" element={<SelectEmpresaPage />} />
            <Route path="/l/:slug" element={<LandingPage />} />

            <Route path="/dashboard" element={<ProtectedRoute><PrivateLayout><ClientesPage /></PrivateLayout></ProtectedRoute>} />
            <Route path="/prospectos" element={<ProtectedRoute><PrivateLayout><ProspectosPage /></PrivateLayout></ProtectedRoute>} />
            <Route path="/catalogo" element={<ProtectedRoute><PrivateLayout><CatalogoPage /></PrivateLayout></ProtectedRoute>} />
            <Route path="/asistente" element={<ProtectedRoute><PrivateLayout><AsistentePage /></PrivateLayout></ProtectedRoute>} />
            <Route path="/agenda" element={<ProtectedRoute><PrivateLayout><AgendaPage /></PrivateLayout></ProtectedRoute>} />
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}