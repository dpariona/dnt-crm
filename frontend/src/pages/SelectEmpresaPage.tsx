import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';
import type { EmpresaMembresia } from '../types';

export default function SelectEmpresaPage() {
  const { empresasDisponibles, switchEmpresa, logout } = useAuth();
  const navigate = useNavigate();
  const [loadingId, setLoadingId] = useState<number | null>(null);

  const handleSelect = async (emp: EmpresaMembresia) => {
    setLoadingId(emp.id);
    try {
      await switchEmpresa(emp.id, emp);
      navigate('/dashboard');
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
        <button className="btn-secondary" onClick={logout}>Cerrar sesión</button>
      </div>
    </div>
  );
}