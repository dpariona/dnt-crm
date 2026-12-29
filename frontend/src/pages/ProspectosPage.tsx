import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import api from '../api/client';
import type { Cliente } from '../types';

interface Prospecto {
  id: number;
  nombre: string;
  email: string;
  telefono: string;
  etapa: 'nuevo' | 'contactado' | 'calificado' | 'propuesta' | 'ganado' | 'perdido';
  monto_estimado: string;
  cliente: number | null;
  created_at: string;
}

const ETAPAS: { key: Prospecto['etapa']; label: string }[] = [
  { key: 'nuevo', label: 'Nuevo' },
  { key: 'contactado', label: 'Contactado' },
  { key: 'calificado', label: 'Calificado' },
  { key: 'propuesta', label: 'Propuesta' },
  { key: 'ganado', label: 'Ganado' },
  { key: 'perdido', label: 'Perdido' },
];

export default function ProspectosPage() {
  const [prospectos, setProspectos] = useState<Prospecto[]>([]);
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [loading, setLoading] = useState(true);
  const [mostrarForm, setMostrarForm] = useState(false);
  const [form, setForm] = useState({
    nombre: '',
    email: '',
    telefono: '',
    monto_estimado: '0',
    cliente: '',
    etapa: 'nuevo',
  });

  const cargar = async () => {
    setLoading(true);
    try {
      const [resP, resC] = await Promise.all([
        api.get<Prospecto[]>('/crm/prospectos/'),
        api.get<Cliente[]>('/crm/clientes/'),
      ]);
      setProspectos(resP.data);
      setClientes(resC.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
  }, []);

  const crear = async (e: FormEvent) => {
    e.preventDefault();
    await api.post('/crm/prospectos/', {
      nombre: form.nombre,
      email: form.email,
      telefono: form.telefono,
      monto_estimado: form.monto_estimado || '0',
      cliente: form.cliente ? Number(form.cliente) : null,
      etapa: form.etapa,
    });
    setForm({ nombre: '', email: '', telefono: '', monto_estimado: '0', cliente: '', etapa: 'nuevo' });
    setMostrarForm(false);
    cargar();
  };

  const moverEtapa = async (id: number, nuevaEtapa: Prospecto['etapa']) => {
    await api.patch(`/crm/prospectos/${id}/`, { etapa: nuevaEtapa });
    cargar();
  };

  const convertirACliente = async (p: Prospecto) => {
    if (!confirm(`Â¿Convertir a "${p.nombre}" en cliente?`)) return;
    try {
      await api.post(`/crm/prospectos/${p.id}/convertir-a-cliente/`);
      cargar();
    } catch {
      alert('No se pudo convertir a cliente.');
    }
  };

  const eliminar = async (id: number) => {
    if (!confirm('Â¿Eliminar este prospecto?')) return;
    await api.delete(`/crm/prospectos/${id}/`);
    cargar();
  };

  if (loading) return <p>Cargando embudo...</p>;

  return (
    <div>
      <div className="page-header">
        <h2>Embudo Comercial (Prospectos)</h2>
        <button onClick={() => setMostrarForm(!mostrarForm)}>
          {mostrarForm ? 'Cancelar' : '+ Nuevo Prospecto'}
        </button>
      </div>

      {mostrarForm && (
        <form className="card-form" onSubmit={crear}>
          <input
            placeholder="Nombre *"
            required
            value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })}
          />
          <input
            placeholder="Email"
            type="email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
          />
          <input
            placeholder="TelÃ©fono"
            value={form.telefono}
            onChange={(e) => setForm({ ...form, telefono: e.target.value })}
          />
          <input
            placeholder="Monto estimado (S/)"
            type="number"
            step="0.01"
            value={form.monto_estimado}
            onChange={(e) => setForm({ ...form, monto_estimado: e.target.value })}
          />
          <select
            value={form.cliente}
            onChange={(e) => setForm({ ...form, cliente: e.target.value })}
          >
            <option value="">Sin cliente vinculado</option>
            {clientes.map((c) => (
              <option key={c.id} value={c.id}>{c.nombre}</option>
            ))}
          </select>
          <select
            value={form.etapa}
            onChange={(e) => setForm({ ...form, etapa: e.target.value })}
          >
            {ETAPAS.map((et) => (
              <option key={et.key} value={et.key}>{et.label}</option>
            ))}
          </select>
          <button type="submit">Guardar Prospecto</button>
        </form>
      )}

      <div className="kanban-board">
        {ETAPAS.map((etapa) => {
          const items = prospectos.filter((p) => p.etapa === etapa.key);
          return (
            <div key={etapa.key} className="kanban-column">
              <h4>
                {etapa.label} <span className="count">{items.length}</span>
              </h4>
              {items.map((p) => (
                <div key={p.id} className="kanban-card">
                  <strong>{p.nombre}</strong>
                  <small>S/ {Number(p.monto_estimado).toFixed(2)}</small>
                  {p.telefono && <small>ðŸ“ž {p.telefono}</small>}

                  <div className="kanban-actions">
                    <select
                      value={p.etapa}
                      onChange={(e) => moverEtapa(p.id, e.target.value as Prospecto['etapa'])}
                    >
                      {ETAPAS.map((et) => (
                        <option key={et.key} value={et.key}>{et.label}</option>
                      ))}
                    </select>
                    <button className="btn-danger" onClick={() => eliminar(p.id)}>Ã—</button>
                  </div>

                  {p.cliente ? (
                    <small style={{ color: '#16a34a', fontWeight: 600 }}>âœ“ Cliente vinculado</small>
                  ) : (
                    <button
                      className="btn-secondary"
                      style={{ marginTop: '.35rem', padding: '.35rem', fontSize: '.76rem' }}
                      onClick={() => convertirACliente(p)}
                    >
                      Convertir a cliente
                    </button>
                  )}
                </div>
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
}

