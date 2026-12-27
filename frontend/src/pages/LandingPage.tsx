import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import ChatWidget from '../components/ChatWidget';
import { useTheme } from '../context/ThemeContext';

interface LandingData {
  empresa: {
    nombre: string;
    slug: string;
    descripcion: string;
    telefono?: string;
    email?: string;
  };
  categorias: { id: number; nombre: string }[];
  productos: {
    id: number;
    tipo: string;
    nombre: string;
    descripcion: string;
    precio: string;
    categoria: string | null;
    icono?: string;
  }[];
}

function iconoPorDefecto(p: { icono?: string; tipo: string; categoria: string | null }) {
  if (p.icono && p.icono.trim()) return p.icono;
  const cat = (p.categoria || '').toLowerCase();
  if (cat.includes('odonto') || cat.includes('dental')) return '🦷';
  if (cat.includes('estet')) return '✨';
  if (cat.includes('software') || cat.includes('sistema')) return '💻';
  if (cat.includes('soporte') || cat.includes('manten')) return '🔧';
  if (cat.includes('psic') || cat.includes('terapia')) return '🧠';
  return p.tipo === 'servicio' ? '🛠️' : '📦';
}

export default function LandingPage() {
  const { slug } = useParams<{ slug: string }>();
  const { theme, toggleTheme } = useTheme();

  const [data, setData] = useState<LandingData | null>(null);
  const [error, setError] = useState('');
  const [filtroCategoria, setFiltroCategoria] = useState<string | null>(null);
  const [busqueda, setBusqueda] = useState('');

  useEffect(() => {
    if (!slug) return;
    setFiltroCategoria(null);
    setBusqueda('');
    fetch(`/assistant/landing/${slug}`)
      .then((r) => {
        if (!r.ok) throw new Error('Empresa no encontrada');
        return r.json();
      })
      .then((d: LandingData) => setData(d))
      .catch(() => setError('No se pudo cargar la página de esta empresa.'));
  }, [slug]);

  if (error) {
    return (
      <div className="lp-error">
        <h2>Empresa no disponible</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="lp-loading">
        <div className="lp-spinner" />
        <p>Cargando catálogo...</p>
      </div>
    );
  }

  const productosFiltrados = data.productos.filter((p) => {
    const cumpleCat = filtroCategoria ? p.categoria === filtroCategoria : true;
    const q = busqueda.trim().toLowerCase();
    const cumpleBusqueda =
      !q ||
      p.nombre.toLowerCase().includes(q) ||
      (p.descripcion || '').toLowerCase().includes(q) ||
      (p.categoria || '').toLowerCase().includes(q);
    return cumpleCat && cumpleBusqueda;
  });

  return (
    <div className="lp-page">
      {/* Barra superior */}
      <nav className="lp-nav">
        <div className="lp-nav-brand">
          <span className="lp-brand-logo">D</span>
          <span className="lp-brand-name">{data.empresa.nombre}</span>
        </div>

        <div className="lp-nav-center">
          <a href="#catalogo" className="lp-nav-link">Catálogo</a>
          <a href="#contacto" className="lp-nav-link">Contacto</a>
        </div>

        <div className="lp-nav-actions">
          <button
            type="button"
            className="lp-theme-icon-btn"
            onClick={toggleTheme}
            title="Cambiar modo día/noche"
            aria-label="Cambiar tema"
          >
            {theme === 'dark' ? '☀️' : '🌙'}
          </button>
          <a href="#catalogo" className="lp-cta-btn">
            Explorar catálogo →
          </a>
        </div>
      </nav>

      {/* Hero */}
      <header className="lp-hero">
        <div className="lp-hero-inner">
          <span className="lp-eyebrow">— {data.empresa.nombre.toUpperCase()}</span>
          <h1>
            Descubre nuestros <span className="lp-gradient-text">productos y servicios</span>
          </h1>
          <p>{data.empresa.descripcion}</p>
        </div>
      </header>

      {/* Catálogo */}
      <main id="catalogo" className="lp-main">
        <div className="lp-search-row">
          <input
            type="search"
            className="lp-search-input"
            placeholder="Buscar por servicio, producto o categoría..."
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
          />
        </div>

        <div className="lp-filters">
          <button
            type="button"
            className={`lp-filter-btn ${filtroCategoria === null ? 'active' : ''}`}
            onClick={() => setFiltroCategoria(null)}
          >
            Todos ({data.productos.length})
          </button>

          {data.categorias.map((c) => {
            const count = data.productos.filter((p) => p.categoria === c.nombre).length;
            return (
              <button
                key={c.id}
                type="button"
                className={`lp-filter-btn ${filtroCategoria === c.nombre ? 'active' : ''}`}
                onClick={() => setFiltroCategoria(c.nombre)}
              >
                {c.nombre} ({count})
              </button>
            );
          })}
        </div>

        {productosFiltrados.length === 0 ? (
          <div className="lp-empty">
            <p>No se encontraron productos o servicios con ese filtro.</p>
          </div>
        ) : (
          <div className="lp-grid">
            {productosFiltrados.map((p) => (
              <article key={p.id} className="lp-card">
                <div className="lp-card-icon-wrap">
                  <span className="lp-card-icon">{iconoPorDefecto(p)}</span>
                </div>

                <h3>{p.nombre}</h3>
                <p className="lp-card-desc">
                  {p.descripcion || 'Atención profesional y personalizada.'}
                </p>

                <div className="lp-card-meta">
                  <span className="lp-pill-price">S/ {Number(p.precio).toFixed(2)}</span>
                  {p.categoria && <span className="lp-pill-cat">{p.categoria}</span>}
                </div>
              </article>
            ))}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer id="contacto" className="lp-footer">
        <div className="lp-footer-brand">
          <strong>{data.empresa.nombre}</strong>
          <p>{data.empresa.descripcion}</p>
        </div>
        <div className="lp-footer-contact">
          {data.empresa.telefono && <span>📞 {data.empresa.telefono}</span>}
          {data.empresa.email && <span>✉️ {data.empresa.email}</span>}
        </div>
      </footer>

      {slug && <ChatWidget empresaSlug={slug} empresaNombre={data.empresa.nombre} />}
    </div>
  );
}