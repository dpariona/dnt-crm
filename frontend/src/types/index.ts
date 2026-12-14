export interface Usuario {
  id: number;
  username: string;
  email: string;
  nombre: string;
}

export interface EmpresaMembresia {
  id: number;
  nombre: string;
  rol: string;
}

export interface LoginResponse {
  access: string;
  refresh: string;
  usuario: Usuario;
  empresas: EmpresaMembresia[];
}

export interface SwitchEmpresaResponse {
  access: string;
  refresh: string;
  mensaje: string;
}

export interface Cliente {
  id: number;
  nombre: string;
  documento: string;
  email: string;
  telefono: string;
  direccion: string;
  estado: 'activo' | 'inactivo';
  created_at: string;
}

export interface ClientePayload {
  nombre: string;
  documento?: string;
  email?: string;
  telefono?: string;
  direccion?: string;
  estado?: 'activo' | 'inactivo';
}