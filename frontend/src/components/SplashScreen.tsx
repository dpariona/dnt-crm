import { useEffect, useState } from 'react';

export default function SplashScreen({ onFinish }: { onFinish: () => void }) {
  const [fading, setFading] = useState(false);

  useEffect(() => {
    const fadeTimer = setTimeout(() => setFading(true), 1100);
    const finishTimer = setTimeout(() => onFinish(), 1500);
    return () => {
      clearTimeout(fadeTimer);
      clearTimeout(finishTimer);
    };
  }, [onFinish]);

  return (
    <div className={`splash-screen ${fading ? 'fade-out' : ''}`}>
      <div className="splash-content">
        <div className="splash-logo">D</div>
        <h1>DNT CRM AI</h1>
        <p>ORIGIN NEXUS</p>
        <div className="splash-loader">
          <span />
        </div>
      </div>
    </div>
  );
}