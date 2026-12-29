import { useEffect, useRef, useState } from "react";

export const SITE_KEY: string = import.meta.env.VITE_TURNSTILE_SITE_KEY ?? "";
const SRC = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
declare global { interface Window { turnstile?: { render(el: HTMLElement, options: object): string; remove(id: string): void } } }

export default function Turnstile({ onToken }: { onToken: (token: string) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (!document.querySelector(`script[src="${SRC}"]`))
      document.head.appendChild(Object.assign(document.createElement("script"), { src: SRC, async: true }));
    let id = "", tries = 0;
    const timer = window.setInterval(() => {
      if (window.turnstile && box.current) {
        window.clearInterval(timer);
        id = window.turnstile.render(box.current, {
          sitekey: SITE_KEY, callback: onToken,
          "expired-callback": () => onToken(""), "error-callback": () => onToken(""),
        });
      } else if (++tries > 50) { window.clearInterval(timer); setFailed(true); }
    }, 200);
    return () => { window.clearInterval(timer); if (id) window.turnstile?.remove(id); };
  }, [onToken]);
  return <div className="mt-3"><div ref={box} />{failed && <p className="text-danger">The security check didn’t load. Refresh, or open this link in Chrome or Safari.</p>}</div>;
}
