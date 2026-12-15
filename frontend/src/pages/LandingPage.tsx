import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import ChatWidget from '../components/ChatWidget';

interface LandingData {
  empresa: { nombre: string; slug: string };
  productos: {
    id: number;
    tipo: string;
    nombre: string;
    descripcion: string;
    precio: string;
    categoria: string | null;
  }[];
}

export default function LandingPage() {
  const { slug } = useParams<{ slug: string }>();
  const [data, setData] = useState<LandingData | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!slug) return;
    fetch(`/assistant/landing/${slug}`)
      .then((r) => {
        if (!r.ok) throw new Error('Empresa no encontrada');
        return r.json();
      })
      .then((d: LandingData) => setData(d))
      .catch(() => setError('No se pudo cargar la página de esta empresa.'));
  }, [slug]);

  if (error) return <div style={{ padding: '2rem' }}>{error}</div>;
  if (!data) return <div style={{ padding: '2rem' }}>Cargando catálogo...</div>;

  return (
    <div className="landing-wrapper">
      <header className="landing-header">
        <h1>{data.empresa.nombre}</h1>
        <p>Catálogo de productos y servicios</p>
      </header>

      <main className="landing-grid">
        {data.productos.length === 0 ? (
          <p>Próximamente publicaremos nuestro catálogo.</p>
        ) : (
          data.productos.map((p) => (
            <div key={p.id} className="landing-card">
              {p.categoria && <span className="landing-tag">{p.categoria}</span>}
              <h3>{p.nombre}</h3>
              <p>{p.descripcion || 'Sin descripción'}</p>
              <strong className="landing-price">S/ {Number(p.precio).toFixed(2)}</strong>
            </div>
          ))
        )}
      </main>

      {slug && (
        <ChatWidget empresaSlug={slug} empresaNombre={data.empresa.nombre} />
      )}
    </div>
  );
}