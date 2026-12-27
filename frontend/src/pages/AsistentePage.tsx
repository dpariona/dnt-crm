import { useEffect, useState, FormEvent } from 'react';
import api from '../api/client';

interface Intencion {
  id: number;
  nombre: string;
  palabras_clave: string;
  respuesta: string;
  tipo_accion: 'texto' | 'catalogo' | 'derivar_humano' | 'capturar_cita';
  prioridad: number;
  activa: boolean;
}

interface Mensaje {
  id: number;
  remitente: 'usuario' | 'bot';
  contenido: string;
  intencion_detectada: string;
  confianza: number | null;
  created_at: string;
}

interface Conversacion {
  id: number;
  sesion_id: string;
  canal: string;
  total_mensajes: number;
  mensajes: Mensaje[];
  created_at: string;
}

export default function AsistentePage() {
  const [tab, setTab] = useState<'intenciones' | 'conversaciones'>('intenciones');
  const [intenciones, setIntenciones] = useState<Intencion[]>([]);
  const [conversaciones, setConversaciones] = useState<Conversacion[]>([]);
  const [mostrarForm, setMostrarForm] = useState(false);
  const [editandoId, setEditandoId] = useState<number | null>(null);

  const [form, setForm] = useState({
    nombre: '',
    palabras_clave: '',
    respuesta: '',
    tipo_accion: 'texto',
    prioridad: 10,
    activa: true,
  });

  const cargar = async () => {
    const [ri, rc] = await Promise.all([
      api.get<Intencion[]>('/assistant/intenciones/'),
      api.get<Conversacion[]>('/assistant/conversaciones/'),
    ]);
    setIntenciones(ri.data);
    setConversaciones(rc.data);
  };

  useEffect(() => {
    cargar();
  }, []);

  const limpiarForm = () => {
    setForm({
      nombre: '',
      palabras_clave: '',
      respuesta: '',
      tipo_accion: 'texto',
      prioridad: 10,
      activa: true,
    });
    setEditandoId(null);
    setMostrarForm(false);
  };

  const guardar = async (e: FormEvent) => {
    e.preventDefault();
    const payload = {
      ...form,
      prioridad: Number(form.prioridad),
    };
    if (editandoId) {
      await api.put(`/assistant/intenciones/${editandoId}/`, payload);
    } else {
      await api.post('/assistant/intenciones/', payload);
    }
    limpiarForm();
    cargar();
  };

  const editar = (i: Intencion) => {
    setForm({
      nombre: i.nombre,
      palabras_clave: i.palabras_clave,
      respuesta: i.respuesta,
      tipo_accion: i.tipo_accion,
      prioridad: i.prioridad,
      activa: i.activa,
    });
    setEditandoId(i.id);
    setMostrarForm(true);
  };

  const eliminar = async (id: number) => {
    if (!confirm('¿Eliminar esta intención?')) return;
    await api.delete(`/assistant/intenciones/${id}/`);
    cargar();
  };

  return (
    <div>
      <div className="page-header">
        <h2>Asistente Conversacional (Reglas)</h2>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button
            className={tab === 'intenciones' ? '' : 'btn-secondary'}
            onClick={() => setTab('intenciones')}
          >
            Intenciones ({intenciones.length})
          </button>
          <button
            className={tab === 'conversaciones' ? '' : 'btn-secondary'}
            onClick={() => setTab('conversaciones')}
          >
            Conversaciones ({conversaciones.length})
          </button>
        </div>
      </div>

      {tab === 'intenciones' && (
        <>
          <div style={{ marginBottom: '1rem' }}>
            <button onClick={() => (mostrarForm ? limpiarForm() : setMostrarForm(true))}>
              {mostrarForm ? 'Cancelar' : '+ Nueva Intención'}
            </button>
          </div>

          {mostrarForm && (
            <form className="card-form" onSubmit={guardar}>
              <input
                placeholder="Nombre de la intención *"
                required
                value={form.nombre}
                onChange={(e) => setForm({ ...form, nombre: e.target.value })}
              />
              <select
                value={form.tipo_accion}
                onChange={(e) => setForm({ ...form, tipo_accion: e.target.value })}
              >
                <option value="texto">Responder texto</option>
                <option value="catalogo">Consultar catálogo</option>
                <option value="derivar_humano">Derivar a humano</option>
                <option value="capturar_cita">Capturar cita / lead</option>
              </select>
              <input
                placeholder="Palabras clave separadas por coma *"
                required
                value={form.palabras_clave}
                onChange={(e) => setForm({ ...form, palabras_clave: e.target.value })}
              />
              <input
                placeholder="Prioridad (ej. 20)"
                type="number"
                value={form.prioridad}
                onChange={(e) => setForm({ ...form, prioridad: Number(e.target.value) })}
              />
              <textarea
                placeholder="Respuesta. Usa {empresa} y {catalogo} *"
                required
                rows={3}
                style={{
                  gridColumn: '1 / -1',
                  padding: '.6rem',
                  borderRadius: '6px',
                  border: '1px solid #cbd5e1',
                }}
                value={form.respuesta}
                onChange={(e) => setForm({ ...form, respuesta: e.target.value })}
              />
              <button type="submit">{editandoId ? 'Actualizar' : 'Guardar'}</button>
            </form>
          )}

          <table className="data-table">
            <thead>
              <tr>
                <th>Prioridad</th>
                <th>Nombre</th>
                <th>Palabras clave</th>
                <th>Acción</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {intenciones.map((i) => (
                <tr key={i.id}>
                  <td>{i.prioridad}</td>
                  <td><strong>{i.nombre}</strong></td>
                  <td>{i.palabras_clave}</td>
                  <td>{i.tipo_accion}</td>
                  <td>{i.activa ? 'Activa' : 'Inactiva'}</td>
                  <td style={{ display: 'flex', gap: '.4rem' }}>
                    <button className="btn-secondary" onClick={() => editar(i)}>Editar</button>
                    <button className="btn-danger" onClick={() => eliminar(i.id)}>Eliminar</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {tab === 'conversaciones' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {conversaciones.length === 0 ? (
            <p>No hay conversaciones registradas todavía.</p>
          ) : (
            conversaciones.map((c) => (
              <div key={c.id} className="card-form" style={{ display: 'block' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '.75rem' }}>
                  <strong>Sesión: {c.sesion_id} ({c.canal})</strong>
                  <small>{new Date(c.created_at).toLocaleString()}</small>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '.5rem' }}>
                  {c.mensajes.map((m) => (
                    <div
                      key={m.id}
                      style={{
                        padding: '.5rem .75rem',
                        borderRadius: '8px',
                        background: m.remitente === 'usuario' ? '#dbeafe' : '#f1f5f9',
                        alignSelf: m.remitente === 'usuario' ? 'flex-end' : 'flex-start',
                        maxWidth: '75%',
                        whiteSpace: 'pre-line',
                      }}
                    >
                      <small style={{ display: 'block', color: '#64748b' }}>
                        {m.remitente === 'usuario'
                          ? 'Cliente'
                          : `Bot (${m.intencion_detectada || 'sin coincidencia'})`}
                      </small>
                      {m.contenido}
                    </div>
                  ))}
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}