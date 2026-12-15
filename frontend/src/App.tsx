import { BrowserRouter, Routes, Route, Navigate, Link } from 'react-router-dom';
import { AuthProvider, useAuth } from './auth/AuthContext';
import LoginPage from './pages/LoginPage';
import SelectEmpresaPage from './pages/SelectEmpresaPage';
import ClientesPage from './pages/ClientesPage';
import ProspectosPage from './pages/ProspectosPage';
import CatalogoPage from './pages/CatalogoPage';
import LandingPage from './pages/LandingPage';


function PrivateLayout({ children }: { children: React.ReactNode }) {
  const { usuario, empresaActiva, logout } = useAuth();
  return (
    <div className="layout">
      <aside className="sidebar">
        <h3>DNT CRM AI</h3>
        <p className="empresa-badge">{empresaActiva?.nombre}</p>
        <nav>
          <Link to="/dashboard">Clientes</Link>
          <Link to="/prospectos">Prospectos (Embudo)</Link>
          <Link to="/catalogo">Catálogo</Link>
        </nav>
        <div className="user-box">
          <span>{usuario?.nombre || usuario?.username}</span>
          <button className="btn-secondary" onClick={logout}>Salir</button>
        </div>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/select-empresa" element={<SelectEmpresaPage />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <PrivateLayout><ClientesPage /></PrivateLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/prospectos"
            element={
              <ProtectedRoute>
                <PrivateLayout><ProspectosPage /></PrivateLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/catalogo"
            element={
              <ProtectedRoute>
                <PrivateLayout><CatalogoPage /></PrivateLayout>
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/login" replace />} />
       
         <Route path="/l/:slug" element={<LandingPage />} />

        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}