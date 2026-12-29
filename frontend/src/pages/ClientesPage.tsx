import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import api from '../api/client';
import type { Cliente, ClientePayload } from '../types';

export default function ClientesPage() {
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [loading, setLoading] = useState(true);
  const [mostrarForm, setMostrarForm] = useState(false);
  const [form, setForm] = useState<ClientePayload>({
    nombre: '', documento: '', email: '', telefono: '', estado: 'activo'
  });

  const cargar = async () => {
    setLoading(true);
    const { data } = await api.get<Cliente[]>('/crm/clientes/');
    setClientes(data);
    setLoading(false);
  };

  useEffect(() => { cargar(); }, []);

  const crear = async (e: FormEvent) => {
    e.preventDefault();
    await api.post('/crm/clientes/', form);
    setForm({ nombre: '', documento: '', email: '', telefono: '', estado: 'activo' });
    setMostrarForm(false);
    cargar();
  };

  const eliminar = async (id: number) => {
    if (!confirm('Â¿Eliminar este cliente?')) return;
    await api.delete(`/crm/clientes/${id}/`);
    cargar();
  };

  return (
    <div>
      <div className="page-header">
        <h2>Clientes</h2>
        <button onClick={() => setMostrarForm(!mostrarForm)}>
          {mostrarForm ? 'Cancelar' : '+ Nuevo Cliente'}
        </button>
      </div>

      {mostrarForm && (
        <form className="card-form" onSubmit={crear}>
          <input placeholder="Nombre *" required value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
          <input placeholder="Documento (DNI/RUC)" value={form.documento || ''}
            onChange={(e) => setForm({ ...form, documento: e.target.value })} />
          <input placeholder="Email" type="email" value={form.email || ''}
            onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <input placeholder="TelÃ©fono" value={form.telefono || ''}
            onChange={(e) => setForm({ ...form, telefono: e.target.value })} />
          <button type="submit">Guardar</button>
        </form>
      )}

      {loading ? (
        <p>Cargando...</p>
      ) : clientes.length === 0 ? (
        <p>No hay clientes en esta empresa.</p>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Nombre</th><th>Documento</th><th>Email</th><th>TelÃ©fono</th><th>Estado</th><th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {clientes.map((c) => (
              <tr key={c.id}>
                <td>{c.nombre}</td>
                <td>{c.documento || '-'}</td>
                <td>{c.email || '-'}</td>
                <td>{c.telefono || '-'}</td>
                <td>{c.estado}</td>
                <td><button className="btn-danger" onClick={() => eliminar(c.id)}>Eliminar</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

