import { useState, useRef, useEffect, FormEvent } from 'react';

interface ChatMessage {
  remitente: 'usuario' | 'bot';
  contenido: string;
}

interface Props {
  empresaSlug: string;
  empresaNombre: string;
  onDerivarHumano?: () => void;
}

export default function ChatWidget({ empresaSlug, empresaNombre }: Props) {
  const [abierto, setAbierto] = useState(false);
  const [mensajes, setMensajes] = useState<ChatMessage[]>([
    { remitente: 'bot', contenido: `¡Hola! Soy el asistente virtual de ${empresaNombre}. ¿En qué puedo ayudarte?` },
  ]);
  const [texto, setTexto] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [sesionId] = useState(() => {
    const guardada = sessionStorage.getItem('chat_sesion_id');
    if (guardada) return guardada;
    const nueva = 'web-' + Math.random().toString(36).slice(2, 10);
    sessionStorage.setItem('chat_sesion_id', nueva);
    return nueva;
  });

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (abierto) bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [mensajes, abierto]);

  const enviar = async (e: FormEvent) => {
    e.preventDefault();
    if (!texto.trim() || enviando) return;

    const textoUsuario = texto.trim();
    setTexto('');
    setMensajes((prev) => [...prev, { remitente: 'usuario', contenido: textoUsuario }]);
    setEnviando(true);

    try {
      const res = await fetch('/assistant/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          empresa_slug: empresaSlug,
          sesion_id: sesionId,
          mensaje: textoUsuario,
          canal: 'web',
        }),
      });
      const data = await res.json();
      setMensajes((prev) => [
        ...prev,
        { remitente: 'bot', contenido: data.respuesta || 'Sin respuesta.' },
      ]);
    } catch {
      setMensajes((prev) => [
        ...prev,
        { remitente: 'bot', contenido: 'Error de conexión con el asistente.' },
      ]);
    } finally {
      setEnviando(false);
    }
  };

  return (
    <>
      {!abierto && (
        <button className="chat-fab" onClick={() => setAbierto(true)}>
          💬 ¿Consultas?
        </button>
      )}

      {abierto && (
        <div className="chat-window">
          <div className="chat-header">
            <div>
              <strong>Asistente virtual</strong>
              <small>{empresaNombre}</small>
            </div>
            <button className="chat-close" onClick={() => setAbierto(false)}>×</button>
          </div>

          <div className="chat-messages">
            {mensajes.map((m, idx) => (
              <div key={idx} className={`chat-bubble ${m.remitente}`}>
                {m.contenido.split('\n').map((linea, i) => (
                  <span key={i}>{linea}<br /></span>
                ))}
              </div>
            ))}
            <div ref={bottomRef} />
          </div>

          <form className="chat-input-row" onSubmit={enviar}>
            <input
              placeholder="Escribe tu consulta..."
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
              disabled={enviando}
            />
            <button type="submit" disabled={enviando}>
              {enviando ? '...' : 'Enviar'}
            </button>
          </form>
        </div>
      )}
    </>
  );
}