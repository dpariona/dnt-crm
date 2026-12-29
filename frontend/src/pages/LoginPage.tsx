import { useState } from 'react';
import type { FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';

export default function LoginPage() {
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const empresas = await login(username, password);
      if (empresas.length === 0) {
        setError('Tu usuario no tiene empresas activas asignadas.');
      } else {
        navigate('/select-empresa');
      }
    } catch {
      setError('Credenciales incorrectas o usuario inactivo.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>DNT CRM AI</h1>
        <p className="subtitle">Inicia sesiÃ³n en tu plataforma</p>
        <form onSubmit={handleSubmit}>
          <label>Usuario</label>
          <input value={username} onChange={(e) => setUsername(e.target.value)} required />
          <label>ContraseÃ±a</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          {error && <p className="error">{error}</p>}
          <button type="submit" disabled={loading}>
            {loading ? 'Ingresando...' : 'Ingresar'}
          </button>
        </form>
      </div>
    </div>
  );
}

