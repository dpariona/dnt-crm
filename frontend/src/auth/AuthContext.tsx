import { createContext, useContext, useState } from 'react';
import type { ReactNode } from 'react';
import api from '../api/client';
import type { LoginResponse, SwitchEmpresaResponse, Usuario, EmpresaMembresia } from '../types';

interface AuthContextType {
  usuario: Usuario | null;
  empresaActiva: EmpresaMembresia | null;
  empresasDisponibles: EmpresaMembresia[];
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<EmpresaMembresia[]>;
  switchEmpresa: (empresaId: number, empresaObj: EmpresaMembresia) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(() => {
    try {
      const raw = localStorage.getItem('usuario');
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });

  const [empresaActiva, setEmpresaActiva] = useState<EmpresaMembresia | null>(() => {
    try {
      const raw = localStorage.getItem('empresa_activa');
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });

  const [empresasDisponibles, setEmpresasDisponibles] = useState<EmpresaMembresia[]>(() => {
    try {
      const raw = localStorage.getItem('empresas_disponibles');
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  });

  const login = async (username: string, password: string) => {
    const { data } = await api.post<LoginResponse>('/auth/login/', { username, password });

    localStorage.setItem('access_token', data.access);
    localStorage.setItem('refresh_token', data.refresh);
    localStorage.setItem('usuario', JSON.stringify(data.usuario));
    localStorage.setItem('empresas_disponibles', JSON.stringify(data.empresas));
    localStorage.removeItem('empresa_activa');

    setUsuario(data.usuario);
    setEmpresaActiva(null);
    setEmpresasDisponibles(data.empresas);
    return data.empresas;
  };

  const switchEmpresa = async (empresaId: number, empresaObj: EmpresaMembresia) => {
    const { data } = await api.post<SwitchEmpresaResponse>('/auth/switch-empresa/', {
      empresa_id: empresaId,
    });

    localStorage.setItem('access_token', data.access);
    localStorage.setItem('refresh_token', data.refresh);
    localStorage.setItem('empresa_activa', JSON.stringify(empresaObj));

    setEmpresaActiva(empresaObj);
  };

  const logout = () => {
    localStorage.clear();
    setUsuario(null);
    setEmpresaActiva(null);
    setEmpresasDisponibles([]);
    window.location.href = '/login';
  };

  return (
    <AuthContext.Provider
      value={{
        usuario,
        empresaActiva,
        empresasDisponibles,
        isAuthenticated: !!usuario && !!empresaActiva,
        login,
        switchEmpresa,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth debe usarse dentro de AuthProvider');
  return ctx;
}

