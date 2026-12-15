import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';
import type { EmpresaMembresia } from '../types';

export default function SelectEmpresaPage() {
  const { usuario, empresaActiva, empresasDisponibles, switchEmpresa, logout } = useAuth();
  const navigate = useNavigate();
  const [loadingId, setLoadingId] = useState<number | null>(null);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    if (usuario && empresaActiva) {
      navigate('/dashboard', { replace: true });
    }
  }, [usuario, empresaActiva, navigate]);

  const handleSelect = async (emp: EmpresaMembresia) => {
    setLoadingId(emp.id);
    setErrorMsg('');
    try {
      await switchEmpresa(emp.id, emp);
    } catch (err: any) {
      console.error('Error al cambiar de empresa:', err);
      setErrorMsg('No se pudo cambiar de empresa. Revisa la consola.');
    } finally {
      setLoadingId(null);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h2>Selecciona una empresa</h2>
        {empresasDisponibles.length === 0 ? (
          <p>No hay empresas disponibles. Vuelve a iniciar sesión.</p>
        ) : (
          <ul className="empresa-list">
            {empresasDisponibles.map((emp) => (
              <li key={emp.id}>
                <button onClick={() => handleSelect(emp)} disabled={loadingId === emp.id}>
                  <strong>{emp.nombre}</strong>
                  <span>Rol: {emp.rol}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
        {errorMsg && <p className="error">{errorMsg}</p>}
        <button className="btn-secondary" onClick={logout}>Cerrar sesión</button>
      </div>
    </div>
  );
}