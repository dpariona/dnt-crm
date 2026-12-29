import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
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

interface Faq {
  id: number;
  pregunta: string;
  palabras_clave: string;
  respuesta: string;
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

interface Tarea {
  id: number;
  tipo: 'derivacion' | 'cita' | 'seguimiento';
  titulo: string;
  descripcion: string;
  estado: 'pendiente' | 'atendida';
  conversacion: number | null;
  conversacion_sesion?: string;
  created_at: string;
}

type Tab = 'intenciones' | 'faq' | 'conversaciones' | 'tareas';

export default function AsistentePage() {
  const [tab, setTab] = useState<Tab>('intenciones');

  const [intenciones, setIntenciones] = useState<Intencion[]>([]);
  const [faqs, setFaqs] = useState<Faq[]>([]);
  const [conversaciones, setConversaciones] = useState<Conversacion[]>([]);
  const [tareas, setTareas] = useState<Tarea[]>([]);

  const [mostrarFormInt, setMostrarFormInt] = useState(false);
  const [editandoIntId, setEditandoIntId] = useState<number | null>(null);
  const [formInt, setFormInt] = useState({
    nombre: '',
    palabras_clave: '',
    respuesta: '',
    tipo_accion: 'texto',
    prioridad: 10,
    activa: true,
  });

  const [mostrarFormFaq, setMostrarFormFaq] = useState(false);
  const [editandoFaqId, setEditandoFaqId] = useState<number | null>(null);
  const [formFaq, setFormFaq] = useState({
    pregunta: '',
    palabras_clave: '',
    respuesta: '',
    prioridad: 10,
    activa: true,
  });

  const cargar = async () => {
    const [ri, rf, rc, rt] = await Promise.all([
      api.get<Intencion[]>('/assistant/intenciones/'),
      api.get<Faq[]>('/assistant/faq/'),
      api.get<Conversacion[]>('/assistant/conversaciones/'),
      api.get<Tarea[]>('/assistant/tareas/'),
    ]);
    setIntenciones(ri.data);
    setFaqs(rf.data);
    setConversaciones(rc.data);
    setTareas(rt.data);
  };

  useEffect(() => {
    cargar();
  }, []);

  const limpiarFormInt = () => {
    setFormInt({
      nombre: '',
      palabras_clave: '',
      respuesta: '',
      tipo_accion: 'texto',
      prioridad: 10,
      activa: true,
    });
    setEditandoIntId(null);
    setMostrarFormInt(false);
  };

  const guardarInt = async (e: FormEvent) => {
    e.preventDefault();
    const payload = { ...formInt, prioridad: Number(formInt.prioridad) };
    if (editandoIntId) {
      await api.put(`/assistant/intenciones/${editandoIntId}/`, payload);
    } else {
      await api.post('/assistant/intenciones/', payload);
    }
    limpiarFormInt();
    cargar();
  };

  const editarInt = (i: Intencion) => {
    setFormInt({
      nombre: i.nombre,
      palabras_clave: i.palabras_clave,
      respuesta: i.respuesta,
      tipo_accion: i.tipo_accion,
      prioridad: i.prioridad,
      activa: i.activa,
    });
    setEditandoIntId(i.id);
    setMostrarFormInt(true);
  };

  const eliminarInt = async (id: number) => {
    if (!confirm('Â¿Eliminar esta intenciÃ³n?')) return;
    await api.delete(`/assistant/intenciones/${id}/`);
    cargar();
  };

  const limpiarFormFaq = () => {
    setFormFaq({
      pregunta: '',
      palabras_clave: '',
      respuesta: '',
      prioridad: 10,
      activa: true,
    });
    setEditandoFaqId(null);
    setMostrarFormFaq(false);
  };

  const guardarFaq = async (e: FormEvent) => {
    e.preventDefault();
    const payload = { ...formFaq, prioridad: Number(formFaq.prioridad) };
    if (editandoFaqId) {
      await api.put(`/assistant/faq/${editandoFaqId}/`, payload);
    } else {
      await api.post('/assistant/faq/', payload);
    }
    limpiarFormFaq();
    cargar();
  };

  const editarFaq = (f: Faq) => {
    setFormFaq({
      pregunta: f.pregunta,
      palabras_clave: f.palabras_clave,
      respuesta: f.respuesta,
      prioridad: f.prioridad,
      activa: f.activa,
    });
    setEditandoFaqId(f.id);
    setMostrarFormFaq(true);
  };

  const eliminarFaq = async (id: number) => {
    if (!confirm('Â¿Eliminar esta pregunta frecuente?')) return;
    await api.delete(`/assistant/faq/${id}/`);
    cargar();
  };

  const cambiarEstadoTarea = async (id: number, estado: 'pendiente' | 'atendida') => {
    await api.patch(`/assistant/tareas/${id}/`, { estado });
    cargar();
  };

  return (
    <div>
      <div className="page-header">
        <h2>Asistente Conversacional (Reglas)</h2>
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          <button
            className={tab === 'intenciones' ? '' : 'btn-secondary'}
            onClick={() => setTab('intenciones')}
          >
            Intenciones ({intenciones.length})
          </button>
          <button
            className={tab === 'faq' ? '' : 'btn-secondary'}
            onClick={() => setTab('faq')}
          >
            FAQ ({faqs.length})
          </button>
          <button
            className={tab === 'conversaciones' ? '' : 'btn-secondary'}
            onClick={() => setTab('conversaciones')}
          >
            Conversaciones ({conversaciones.length})
          </button>
          <button
            className={tab === 'tareas' ? '' : 'btn-secondary'}
            onClick={() => setTab('tareas')}
          >
            Tareas ({tareas.length})
          </button>
        </div>
      </div>

      {tab === 'intenciones' && (
        <>
          <div style={{ marginBottom: '1rem' }}>
            <button onClick={() => (mostrarFormInt ? limpiarFormInt() : setMostrarFormInt(true))}>
              {mostrarFormInt ? 'Cancelar' : '+ Nueva IntenciÃ³n'}
            </button>
          </div>

          {mostrarFormInt && (
            <form className="card-form" onSubmit={guardarInt}>
              <input
                placeholder="Nombre de la intenciÃ³n *"
                required
                value={formInt.nombre}
                onChange={(e) => setFormInt({ ...formInt, nombre: e.target.value })}
              />
              <select
                value={formInt.tipo_accion}
                onChange={(e) => setFormInt({ ...formInt, tipo_accion: e.target.value })}
              >
                <option value="texto">Responder texto</option>
                <option value="catalogo">Consultar catÃ¡logo</option>
                <option value="derivar_humano">Derivar a humano</option>
                <option value="capturar_cita">Capturar cita / lead</option>
              </select>
              <input
                placeholder="Palabras clave separadas por coma *"
                required
                value={formInt.palabras_clave}
                onChange={(e) => setFormInt({ ...formInt, palabras_clave: e.target.value })}
              />
              <input
                placeholder="Prioridad (ej. 20)"
                type="number"
                value={formInt.prioridad}
                onChange={(e) => setFormInt({ ...formInt, prioridad: Number(e.target.value) })}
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
                value={formInt.respuesta}
                onChange={(e) => setFormInt({ ...formInt, respuesta: e.target.value })}
              />
              <button type="submit">{editandoIntId ? 'Actualizar' : 'Guardar'}</button>
            </form>
          )}

          <table className="data-table">
            <thead>
              <tr>
                <th>Prioridad</th>
                <th>Nombre</th>
                <th>Palabras clave</th>
                <th>AcciÃ³n</th>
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
                    <button className="btn-secondary" onClick={() => editarInt(i)}>Editar</button>
                    <button className="btn-danger" onClick={() => eliminarInt(i.id)}>Eliminar</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {tab === 'faq' && (
        <>
          <div style={{ marginBottom: '1rem' }}>
            <button onClick={() => (mostrarFormFaq ? limpiarFormFaq() : setMostrarFormFaq(true))}>
              {mostrarFormFaq ? 'Cancelar' : '+ Nueva Pregunta Frecuente'}
            </button>
          </div>

          {mostrarFormFaq && (
            <form className="card-form" onSubmit={guardarFaq}>
              <input
                placeholder="Pregunta (ej. Â¿CuÃ¡l es su horario?) *"
                required
                value={formFaq.pregunta}
                onChange={(e) => setFormFaq({ ...formFaq, pregunta: e.target.value })}
              />
              <input
                placeholder="Palabras clave separadas por coma *"
                required
                value={formFaq.palabras_clave}
                onChange={(e) => setFormFaq({ ...formFaq, palabras_clave: e.target.value })}
              />
              <input
                placeholder="Prioridad (ej. 20)"
                type="number"
                value={formFaq.prioridad}
                onChange={(e) => setFormFaq({ ...formFaq, prioridad: Number(e.target.value) })}
              />
              <textarea
                placeholder="Respuesta *"
                required
                rows={3}
                style={{
                  gridColumn: '1 / -1',
                  padding: '.6rem',
                  borderRadius: '6px',
                  border: '1px solid #cbd5e1',
                }}
                value={formFaq.respuesta}
                onChange={(e) => setFormFaq({ ...formFaq, respuesta: e.target.value })}
              />
              <button type="submit">{editandoFaqId ? 'Actualizar' : 'Guardar'}</button>
            </form>
          )}

          <table className="data-table">
            <thead>
              <tr>
                <th>Prioridad</th>
                <th>Pregunta</th>
                <th>Palabras clave</th>
                <th>Respuesta</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {faqs.map((f) => (
                <tr key={f.id}>
                  <td>{f.prioridad}</td>
                  <td><strong>{f.pregunta}</strong></td>
                  <td>{f.palabras_clave}</td>
                  <td style={{ maxWidth: '280px' }}>{f.respuesta}</td>
                  <td>{f.activa ? 'Activa' : 'Inactiva'}</td>
                  <td style={{ display: 'flex', gap: '.4rem' }}>
                    <button className="btn-secondary" onClick={() => editarFaq(f)}>Editar</button>
                    <button className="btn-danger" onClick={() => eliminarFaq(f.id)}>Eliminar</button>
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
            <p>No hay conversaciones registradas todavÃ­a.</p>
          ) : (
            conversaciones.map((c) => (
              <div key={c.id} className="card-form" style={{ display: 'block' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '.75rem' }}>
                  <strong>SesiÃ³n: {c.sesion_id} ({c.canal})</strong>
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

      {tab === 'tareas' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
          {tareas.length === 0 ? (
            <p>No hay tareas pendientes generadas por el asistente.</p>
          ) : (
            tareas.map((t) => (
              <div
                key={t.id}
                className="card-form"
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: '1rem',
                  padding: '1rem 1.25rem',
                }}
              >
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '.55rem', marginBottom: '.25rem', flexWrap: 'wrap' }}>
                    <strong>{t.titulo}</strong>
                    <span
                      style={{
                        fontSize: '.72rem',
                        padding: '.15rem .5rem',
                        borderRadius: '6px',
                        background: t.estado === 'atendida' ? '#dcfce7' : '#fef3c7',
                        color: t.estado === 'atendida' ? '#166534' : '#92400e',
                        fontWeight: 600,
                      }}
                    >
                      {t.estado}
                    </span>
                    <span style={{ fontSize: '.75rem', color: '#64748b' }}>tipo: {t.tipo}</span>
                  </div>
                  <p style={{ fontSize: '.88rem', color: '#475569' }}>{t.descripcion}</p>
                  <small style={{ color: '#94a3b8' }}>
                    {new Date(t.created_at).toLocaleString()}
                    {t.conversacion_sesion ? ` Â· SesiÃ³n ${t.conversacion_sesion}` : ''}
                  </small>
                </div>

                <select
                  value={t.estado}
                  onChange={(e) => cambiarEstadoTarea(t.id, e.target.value as 'pendiente' | 'atendida')}
                  style={{
                    padding: '.45rem .65rem',
                    borderRadius: '8px',
                    border: '1px solid var(--border)',
                    background: 'var(--bg-page)',
                    color: 'var(--text-main)',
                    fontWeight: 600,
                    fontSize: '.82rem',
                    cursor: 'pointer',
                  }}
                >
                  <option value="pendiente">Pendiente</option>
                  <option value="atendida">Atendida</option>
                </select>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

