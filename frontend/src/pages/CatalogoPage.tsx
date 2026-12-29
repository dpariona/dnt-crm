import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import api from '../api/client';

interface Categoria {
  id: number;
  nombre: string;
  descripcion: string;
  activa: boolean;
}

interface Producto {
  id: number;
  tipo: 'producto' | 'servicio';
  nombre: string;
  descripcion: string;
  precio: string;
  activo: boolean;
  categoria: number | null;
  categoria_nombre?: string;
  icono?: string;
}

function iconoProducto(p: Producto): string {
  if (p.icono && p.icono.trim()) return p.icono;
  const cat = (p.categoria_nombre || '').toLowerCase();
  if (cat.includes('odonto') || cat.includes('dental')) return 'ðŸ¦·';
  if (cat.includes('estet')) return 'âœ¨';
  if (cat.includes('software') || cat.includes('sistema')) return 'ðŸ’»';
  if (cat.includes('soporte') || cat.includes('manten')) return 'ðŸ”§';
  if (cat.includes('psic') || cat.includes('terapia')) return 'ðŸ§ ';
  return p.tipo === 'servicio' ? 'ðŸ› ï¸' : 'ðŸ“¦';
}

export default function CatalogoPage() {
  const [productos, setProductos] = useState<Producto[]>([]);
  const [categorias, setCategorias] = useState<Categoria[]>([]);
  const [loading, setLoading] = useState(true);

  const [mostrarFormProducto, setMostrarFormProducto] = useState(false);
  const [mostrarFormCategoria, setMostrarFormCategoria] = useState(false);

  const [formProducto, setFormProducto] = useState({
    tipo: 'producto',
    nombre: '',
    descripcion: '',
    precio: '0',
    categoria: '',
    icono: '',
  });

  const [formCategoria, setFormCategoria] = useState({
    nombre: '',
    descripcion: '',
  });

  const cargar = async () => {
    setLoading(true);
    try {
      const [rp, rc] = await Promise.all([
        api.get<Producto[]>('/catalog/productos/'),
        api.get<Categoria[]>('/catalog/categorias/'),
      ]);
      setProductos(rp.data);
      setCategorias(rc.data);
    } catch (err) {
      console.error('Error cargando catÃ¡logo:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
  }, []);

  const limpiarFormProducto = () => {
    setFormProducto({
      tipo: 'producto',
      nombre: '',
      descripcion: '',
      precio: '0',
      categoria: '',
      icono: '',
    });
  };

  const crearCategoria = async (e: FormEvent) => {
    e.preventDefault();
    await api.post('/catalog/categorias/', {
      nombre: formCategoria.nombre,
      descripcion: formCategoria.descripcion,
      activa: true,
    });
    setFormCategoria({ nombre: '', descripcion: '' });
    setMostrarFormCategoria(false);
    cargar();
  };

  const eliminarCategoria = async (id: number) => {
    if (!confirm('Â¿Eliminar esta categorÃ­a?')) return;
    await api.delete(`/catalog/categorias/${id}/`);
    cargar();
  };

  const crearProducto = async (e: FormEvent) => {
    e.preventDefault();
    await api.post('/catalog/productos/', {
      tipo: formProducto.tipo,
      nombre: formProducto.nombre,
      descripcion: formProducto.descripcion,
      precio: formProducto.precio || '0',
      categoria: formProducto.categoria ? Number(formProducto.categoria) : null,
      activo: true,
      icono: formProducto.icono.trim(),
    });
    limpiarFormProducto();
    setMostrarFormProducto(false);
    cargar();
  };

  const eliminarProducto = async (id: number) => {
    if (!confirm('Â¿Eliminar este Ã­tem del catÃ¡logo?')) return;
    await api.delete(`/catalog/productos/${id}/`);
    cargar();
  };

  return (
    <div>
      <div className="page-header">
        <h2>CatÃ¡logo de Productos y Servicios</h2>
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          <button
            className="btn-secondary"
            onClick={() => setMostrarFormCategoria(!mostrarFormCategoria)}
          >
            {mostrarFormCategoria ? 'Cancelar categorÃ­a' : '+ Nueva CategorÃ­a'}
          </button>
          <button
            onClick={() => {
              if (mostrarFormProducto) {
                limpiarFormProducto();
                setMostrarFormProducto(false);
              } else {
                setMostrarFormProducto(true);
              }
            }}
          >
            {mostrarFormProducto ? 'Cancelar Ã­tem' : '+ Nuevo Ãtem'}
          </button>
        </div>
      </div>

      {/* Formulario de CategorÃ­a */}
      {mostrarFormCategoria && (
        <form className="card-form" onSubmit={crearCategoria}>
          <input
            placeholder="Nombre de categorÃ­a *"
            required
            value={formCategoria.nombre}
            onChange={(e) =>
              setFormCategoria({ ...formCategoria, nombre: e.target.value })
            }
          />
          <input
            placeholder="DescripciÃ³n"
            value={formCategoria.descripcion}
            onChange={(e) =>
              setFormCategoria({ ...formCategoria, descripcion: e.target.value })
            }
          />
          <button type="submit">Guardar CategorÃ­a</button>
        </form>
      )}

      {/* Formulario de Producto/Servicio */}
      {mostrarFormProducto && (
        <form className="card-form" onSubmit={crearProducto}>
          <select
            value={formProducto.tipo}
            onChange={(e) =>
              setFormProducto({ ...formProducto, tipo: e.target.value })
            }
          >
            <option value="producto">Producto</option>
            <option value="servicio">Servicio</option>
          </select>

          <input
            placeholder="Nombre *"
            required
            value={formProducto.nombre}
            onChange={(e) =>
              setFormProducto({ ...formProducto, nombre: e.target.value })
            }
          />

          <input
            placeholder="DescripciÃ³n"
            value={formProducto.descripcion}
            onChange={(e) =>
              setFormProducto({ ...formProducto, descripcion: e.target.value })
            }
          />

          <input
            placeholder="Ãcono (ej. ðŸ¦·, ðŸ’», ðŸ§ ) â€” opcional"
            maxLength={10}
            value={formProducto.icono}
            onChange={(e) =>
              setFormProducto({ ...formProducto, icono: e.target.value })
            }
          />

          <input
            placeholder="Precio (S/)"
            type="number"
            step="0.01"
            value={formProducto.precio}
            onChange={(e) =>
              setFormProducto({ ...formProducto, precio: e.target.value })
            }
          />

          <select
            value={formProducto.categoria}
            onChange={(e) =>
              setFormProducto({ ...formProducto, categoria: e.target.value })
            }
          >
            <option value="">Sin categorÃ­a</option>
            {categorias.map((c) => (
              <option key={c.id} value={c.id}>
                {c.nombre}
              </option>
            ))}
          </select>

          <button type="submit">Guardar Ãtem</button>
        </form>
      )}

      {/* Listado de CategorÃ­as */}
      <div style={{ marginBottom: '1.5rem' }}>
        <h4 style={{ marginBottom: '0.5rem', color: '#475569' }}>
          CategorÃ­as ({categorias.length})
        </h4>
        {categorias.length === 0 ? (
          <p style={{ color: '#64748b', fontSize: '0.9rem' }}>
            No hay categorÃ­as creadas en esta empresa.
          </p>
        ) : (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {categorias.map((c) => (
              <span
                key={c.id}
                style={{
                  background: 'var(--bg-card)',
                  border: '1px solid var(--border)',
                  padding: '0.35rem 0.7rem',
                  borderRadius: '6px',
                  fontSize: '0.85rem',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                }}
              >
                <strong>{c.nombre}</strong>
                <button
                  onClick={() => eliminarCategoria(c.id)}
                  style={{
                    background: 'transparent',
                    border: 'none',
                    color: '#dc2626',
                    cursor: 'pointer',
                    fontWeight: 'bold',
                  }}
                  title="Eliminar categorÃ­a"
                >
                  Ã—
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Tabla de Productos */}
      {loading ? (
        <p>Cargando catÃ¡logo...</p>
      ) : productos.length === 0 ? (
        <p>No hay productos ni servicios en esta empresa.</p>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Tipo</th>
              <th>Nombre</th>
              <th>CategorÃ­a</th>
              <th>Precio</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {productos.map((p) => (
              <tr key={p.id}>
                <td>{p.tipo}</td>
                <td>
                  <strong>
                    <span style={{ marginRight: '.4rem', fontSize: '1.05rem' }}>
                      {iconoProducto(p)}
                    </span>
                    {p.nombre}
                  </strong>
                  {p.descripcion && (
                    <>
                      <br />
                      <small>{p.descripcion}</small>
                    </>
                  )}
                </td>
                <td>{p.categoria_nombre || '-'}</td>
                <td>S/ {Number(p.precio).toFixed(2)}</td>
                <td>
                  <button
                    className="btn-danger"
                    onClick={() => eliminarProducto(p.id)}
                  >
                    Eliminar
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

