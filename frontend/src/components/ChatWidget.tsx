import { useState, useRef, useEffect } from 'react';
import type { FormEvent } from 'react';

interface ChatMessage {
  remitente: 'usuario' | 'bot';
  contenido: string;
  opciones?: string[];
  whatsapp_url?: string;
}

interface Props {
  empresaSlug: string;
  empresaNombre: string;
}

export default function ChatWidget({ empresaSlug, empresaNombre }: Props) {
  const [abierto, setAbierto] = useState(false);
  const [mensajes, setMensajes] = useState<ChatMessage[]>([
    {
      remitente: 'bot',
      contenido: `Â¡Hola! Soy el asistente virtual de ${empresaNombre}. Â¿En quÃ© puedo ayudarte?`,
      opciones: ['Ver catÃ¡logo', 'Agendar cita', 'Hablar con asesor'],
    },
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

  const enviarTexto = async (textoUsuario: string) => {
    const limpio = textoUsuario.trim();
    if (!limpio || enviando) return;

    setTexto('');
    setMensajes((prev) => [...prev, { remitente: 'usuario', contenido: limpio }]);
    setEnviando(true);

    try {
      const res = await fetch('/api/v1/assistant/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          empresa_slug: empresaSlug,
          sesion_id: sesionId,
          mensaje: limpio,
          canal: 'web',
        }),
      });
      const data = await res.json();
      setMensajes((prev) => [
        ...prev,
        {
          remitente: 'bot',
          contenido: data.respuesta || 'Sin respuesta.',
          opciones: data.opciones || [],
          whatsapp_url: data.whatsapp_url || undefined,
        },
      ]);
    } catch {
      setMensajes((prev) => [
        ...prev,
        { remitente: 'bot', contenido: 'Error de conexiÃ³n con el asistente.' },
      ]);
    } finally {
      setEnviando(false);
    }
  };

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    enviarTexto(texto);
  };

  return (
    <>
      {!abierto && (
        <button className="chat-fab" onClick={() => setAbierto(true)}>
          ðŸ’¬ Â¿Consultas?
        </button>
      )}

      {abierto && (
        <div className="chat-window">
          <div className="chat-header">
            <div>
              <strong>Asistente virtual</strong>
              <small>{empresaNombre}</small>
            </div>
            <button className="chat-close" onClick={() => setAbierto(false)}>Ã—</button>
          </div>

          <div className="chat-messages">
            {mensajes.map((m, idx) => (
              <div key={idx} className={`chat-bubble ${m.remitente}`}>
                <div className="chat-text">
                  {m.contenido.split('\n').map((linea, i) => (
                    <span key={i}>{linea}<br /></span>
                  ))}
                </div>

                {m.remitente === 'bot' && m.whatsapp_url && (
                  <div className="chat-quick-replies">
                    <a
                      href={m.whatsapp_url}
                      target="_blank"
                      rel="noreferrer"
                      className="chat-quick-btn"
                      style={{ textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}
                    >
                      ðŸ“² Enviar por WhatsApp
                    </a>
                  </div>
                )}

                {m.remitente === 'bot' && m.opciones && m.opciones.length > 0 && (
                  <div className="chat-quick-replies">
                    {m.opciones.map((op, j) => (
                      <button
                        key={j}
                        type="button"
                        className="chat-quick-btn"
                        onClick={() => enviarTexto(op)}
                        disabled={enviando}
                      >
                        {op}
                      </button>
                    ))}
                  </div>
                )}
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

