import { useEffect, useState, FormEvent } from 'react';
import api from '../api/client';
import type { Cliente } from '../types';

interface Cita {
  id: number;
  titulo: string;
  fecha_hora_inicio: string;
  fecha_hora_fin: string;
  estado: 'pendiente' | 'confirmada' | 'atendida' | 'cancelada';
  notas: string;
  cliente: number | null;
  cliente_nombre?: string;
}

export default function AgendaPage() {
  const [citas, setCitas] = useState<Cita[]>([]);
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [mostrarForm, setMostrarForm] = useState(false);
  const [loading, setLoading] = useState(true);

  const [form, setForm] = useState({
    titulo: '',
    fecha_hora_inicio: '',
    fecha_hora_fin: '',
    estado: 'pendiente',
    notas: '',
    cliente: '',
  });

  const cargar = async () => {
    setLoading(true);
    try {
      const [rc, rcl] = await Promise.all([
        api.get<Cita[]>('/crm/citas/'),
        api.get<Cliente[]>('/crm/clientes/'),
      ]);
      setCitas(rc.data);
      setClientes(rcl.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { cargar(); }, []);

  const crear = async (e: FormEvent) => {
    e.preventDefault();
    await api.post('/crm/citas/', {
      titulo: form.titulo,
      fecha_hora_inicio: new Date(form.fecha_hora_inicio).toISOString(),
      fecha_hora_fin: new Date(form.fecha_hora_fin).toISOString(),
      estado: form.estado,
      notas: form.notas,
      cliente: form.cliente ? Number(form.cliente) : null,
    });
    setForm({ titulo: '', fecha_hora_inicio: '', fecha_hora_fin: '', estado: 'pendiente', notas: '', cliente: '' });
    setMostrarForm(false);
    cargar();
  };

  const cambiarEstado = async (id: number, estado: string) => {
    await api.patch(`/crm/citas/${id}/`, { estado });
    cargar();
  };

  const eliminar = async (id: number) => {
    if (!confirm('¿Eliminar esta cita?')) return;
    await api.delete(`/crm/citas/${id}/`);
    cargar();
  };

  const formatearFecha = (iso: string) => {
    const d = new Date(iso);
    return d.toLocaleString('es-PE', { dateStyle: 'short', timeStyle: 'short' });
  };

  return (
    <div>
      <div className="page-header">
        <h2>Agenda de Citas</h2>
        <button onClick={() => setMostrarForm(!mostrarForm)}>
          {mostrarForm ? 'Cancelar' : '+ Nueva Cita'}
        </button>
      </div>

      {mostrarForm && (
        <form className="card-form" onSubmit={crear}>
          <input placeholder="Título de la cita *" required value={form.titulo}
            onChange={(e) => setForm({ ...form, titulo: e.target.value })} />
          <input type="datetime-local" required value={form.fecha_hora_inicio}
            onChange={(e) => setForm({ ...form, fecha_hora_inicio: e.target.value })} />
          <input type="datetime-local" required value={form.fecha_hora_fin}
            onChange={(e) => setForm({ ...form, fecha_hora_fin: e.target.value })} />
          <select value={form.cliente} onChange={(e) => setForm({ ...form, cliente: e.target.value })}>
            <option value="">Sin cliente vinculado</option>
            {clientes.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
          <select value={form.estado} onChange={(e) => setForm({ ...form, estado: e.target.value })}>
            <option value="pendiente">Pendiente</option>
            <option value="confirmada">Confirmada</option>
            <option value="atendida">Atendida</option>
            <option value="cancelada">Cancelada</option>
          </select>
          <input placeholder="Notas" value={form.notas}
            onChange={(e) => setForm({ ...form, notas: e.target.value })} />
          <button type="submit">Guardar Cita</button>
        </form>
      )}

      {loading ? (
        <p>Cargando agenda...</p>
      ) : citas.length === 0 ? (
        <p>No hay citas registradas en esta empresa.</p>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Título</th>
              <th>Inicio</th>
              <th>Fin</th>
              <th>Cliente</th>
              <th>Estado</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {citas.map((c) => (
              <tr key={c.id}>
                <td><strong>{c.titulo}</strong><br /><small>{c.notas}</small></td>
                <td>{formatearFecha(c.fecha_hora_inicio)}</td>
                <td>{formatearFecha(c.fecha_hora_fin)}</td>
                <td>{c.cliente_nombre || '-'}</td>
                <td>
                  <select
                    value={c.estado}
                    onChange={(e) => cambiarEstado(c.id, e.target.value)}
                    style={{ padding: '.3rem', borderRadius: '6px', border: '1px solid var(--border)', background: 'var(--bg-page)', color: 'var(--text-main)' }}
                  >
                    <option value="pendiente">Pendiente</option>
                    <option value="confirmada">Confirmada</option>
                    <option value="atendida">Atendida</option>
                    <option value="cancelada">Cancelada</option>
                  </select>
                </td>
                <td>
                  <button className="btn-danger" onClick={() => eliminar(c.id)}>Eliminar</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}