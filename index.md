---
layout: null
---
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Catálogo de Dispositivos Móviles</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #f1f5f9;
      --surface: #ffffff;
      --ink: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --accent: #2563eb;
      --wa: #16a34a;
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
    }
    .hero {
      background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
      color: #fff;
      padding: 32px 16px 44px;
      position: relative;
      overflow: hidden;
    }
    .hero::after {
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(circle at 85% 20%, rgba(56, 189, 248, 0.25), transparent 50%);
      pointer-events: none;
    }
    .hero-inner {
      max-width: 1220px;
      margin: 0 auto;
      position: relative;
      z-index: 1;
    }
    .hero-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(8px);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      letter-spacing: 0.02em;
      margin-bottom: 12px;
    }
    .hero h1 {
      margin: 0 0 8px;
      font-size: clamp(1.65rem, 3.4vw, 2.5rem);
      font-weight: 800;
      letter-spacing: -0.02em;
    }
    .hero p {
      margin: 0 0 20px;
      color: rgba(241, 245, 249, 0.9);
      font-size: clamp(0.92rem, 1.5vw, 1.05rem);
      max-width: 620px;
    }
    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .search-wrap {
      position: relative;
      flex: 1 1 280px;
      max-width: 440px;
    }
    .search-wrap svg {
      position: absolute;
      left: 14px;
      top: 50%;
      transform: translateY(-50%);
      color: #64748b;
      pointer-events: none;
    }
    .search-box {
      width: 100%;
      padding: 12px 14px 12px 40px;
      border: none;
      border-radius: 12px;
      font-family: inherit;
      font-size: 0.95rem;
      background: #ffffff;
      color: var(--ink);
      box-shadow: 0 10px 25px rgba(2, 6, 23, 0.22);
      outline: none;
    }
    .sort-select {
      padding: 12px 14px;
      border: none;
      border-radius: 12px;
      font-family: inherit;
      font-size: 0.9rem;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.95);
      color: var(--ink);
      cursor: pointer;
      box-shadow: 0 10px 25px rgba(2, 6, 23, 0.18);
    }
    .main-wrap {
      max-width: 1220px;
      margin: -22px auto 36px;
      padding: 0 16px;
      position: relative;
      z-index: 2;
    }
    .chips-bar {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 12px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
      display: flex;
      gap: 8px;
      overflow-x: auto;
      scrollbar-width: none;
      margin-bottom: 18px;
    }
    .chips-bar::-webkit-scrollbar { display: none; }
    .chip {
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid var(--border);
      background: #f8fafc;
      color: #334155;
      padding: 7px 13px;
      border-radius: 999px;
      font-family: inherit;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: all .18s ease;
    }
    .chip .cnt {
      background: rgba(15, 23, 42, 0.08);
      padding: 1px 7px;
      border-radius: 999px;
      font-size: 0.74rem;
    }
    .chip:hover { border-color: #94a3b8; background: #fff; }
    .chip.active {
      background: linear-gradient(135deg, #1e3a8a, #2563eb);
      color: #fff;
      border-color: transparent;
      box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }
    .chip.active .cnt {
      background: rgba(255, 255, 255, 0.22);
      color: #fff;
    }
    .results-meta {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      font-size: 0.86rem;
      color: var(--muted);
      font-weight: 500;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(245px, 1fr));
      gap: 18px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
      transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
    }
    .card:hover {
      transform: translateY(-4px);
      border-color: #bfdbfe;
      box-shadow: 0 14px 30px rgba(15, 23, 42, 0.1);
    }
    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 14px 0;
    }
    .badge {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 9px;
      border-radius: 8px;
      letter-spacing: 0.01em;
    }
    .stock-dot {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      font-size: 0.72rem;
      font-weight: 600;
      color: #15803d;
    }
    .stock-dot::before {
      content: "";
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #22c55e;
    }
    .card-media {
      height: 175px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 14px;
      background: radial-gradient(circle at center, #f8fafc 0%, #ffffff 75%);
    }
    .card-media img {
      max-height: 100%;
      max-width: 100%;
      object-fit: contain;
      transition: transform .25s ease;
    }
    .card:hover .card-media img { transform: scale(1.04); }
    .no-img { font-size: 2.8rem; }
    .card-body {
      padding: 4px 16px 16px;
      display: flex;
      flex-direction: column;
      flex: 1;
      gap: 10px;
    }
    .model {
      margin: 0;
      font-size: 1.04rem;
      font-weight: 700;
      color: var(--ink);
      line-height: 1.3;
    }
    .specs-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .spec-pill {
      background: #f1f5f9;
      color: #1e293b;
      font-size: 0.74rem;
      font-weight: 600;
      padding: 4px 9px;
      border-radius: 7px;
    }
    .spec-pill.muted {
      color: var(--muted);
      font-weight: 500;
    }
    .price-row {
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px dashed var(--border);
      display: flex;
      align-items: baseline;
      justify-content: space-between;
    }
    .price-label {
      display: block;
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      font-weight: 600;
    }
    .price {
      font-size: 1.35rem;
      font-weight: 800;
      color: var(--ink);
      letter-spacing: -0.02em;
    }
    .price small {
      font-size: 0.75rem;
      font-weight: 600;
      color: var(--muted);
    }
    .btn-wa {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      width: 100%;
      text-decoration: none;
      background: linear-gradient(135deg, #16a34a, #15803d);
      color: #fff;
      font-weight: 700;
      font-size: 0.88rem;
      padding: 11px 14px;
      border-radius: 11px;
      box-shadow: 0 4px 12px rgba(22, 163, 74, 0.24);
      transition: transform .15s ease, box-shadow .15s ease;
    }
    .btn-wa:hover {
      transform: translateY(-1px);
      box-shadow: 0 6px 16px rgba(22, 163, 74, 0.34);
    }
    .empty-state {
      display: none;
      text-align: center;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 40px 20px;
      color: var(--muted);
    }
    .fab-wa {
      position: fixed;
      right: 16px;
      bottom: 16px;
      z-index: 50;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 48px;
      height: 48px;
      background: #16a34a;
      color: #fff;
      text-decoration: none;
      border-radius: 50%;
      box-shadow: 0 4px 14px rgba(22, 163, 74, 0.28);
      transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.25s ease;   /* ← transición de color */

      /* Entrada + Pulse */
      animation: 
        fabEntrance 0.6s cubic-bezier(0.22, 1, 0.36, 1) 0.8s both,
        fabPulse 2.8s ease-in-out 2s infinite;
    }

    .fab-wa:hover {
      transform: scale(1.08);
      background-color: #15803d;
      box-shadow: 0 6px 18px rgba(22, 163, 74, 0.38);
      animation-play-state: paused; /* se detiene el pulse al pasar el mouse */
    }

    /* Ocultamos el texto */
    .fab-wa span {
      display: none;
    }

    .fab-wa svg {
      width: 22px;
      height: 22px;
    }

    /* Animación de entrada */
    @keyframes fabEntrance {
      from {
        opacity: 0;
        transform: scale(0.4) translateY(24px);
      }
      to {
        opacity: 1;
        transform: scale(1) translateY(0);
      }
    }

    /* Pulso suave */
    @keyframes fabPulse {
      0%, 100% {
        box-shadow: 0 4px 14px rgba(22, 163, 74, 0.28);
      }
      50% {
        box-shadow: 0 4px 22px rgba(22, 163, 74, 0.5);
      }
    }
    .site-footer {
      background: #0f172a;
      color: #e2e8f0;
      padding: 36px 16px 88px;
      margin-top: 24px;
    }
    .footer-inner {
      max-width: 1220px;
      margin: 0 auto;
    }
    .footer-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 20px;
      padding-bottom: 24px;
      border-bottom: 1px solid rgba(148, 163, 184, 0.2);
    }
    .footer-col h4 {
      margin: 0 0 8px;
      font-size: 0.92rem;
      font-weight: 700;
      color: #ffffff;
    }
    .footer-col p {
      margin: 0;
      font-size: 0.84rem;
      line-height: 1.5;
      color: #94a3b8;
    }
    .footer-bottom {
      padding-top: 16px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-size: 0.8rem;
      color: #94a3b8;
    }
    .back-top {
      color: #38bdf8;
      text-decoration: none;
      font-weight: 600;
    }
    .back-top:hover { text-decoration: underline; }
    @media (max-width: 540px) {
      .hero { padding: 24px 14px 38px; }
      .grid { grid-template-columns: repeat(2, 1fr); gap: 10px; }
      .card { border-radius: 14px; }
      .card-top { padding: 9px 10px 0; }
      .stock-dot { display: none; }
      .card-media { height: 130px; padding: 10px; }
      .card-body { padding: 4px 10px 12px; gap: 7px; }
      .model { font-size: 0.9rem; }
      .spec-pill { font-size: 0.69rem; padding: 3px 7px; }
      .price { font-size: 1.12rem; }
      .btn-wa { font-size: 0.78rem; padding: 9px 8px; gap: 5px; }
      .btn-wa svg { width: 14px; height: 14px; }
    }
  </style>
</head>
<body id="top">
  <header class="hero">
    <div class="hero-inner">
      <div class="hero-pill">⚡ Equipos Nuevos · Entrega Rápida · Garantía</div>
      <h1>Catálogo de Dispositivos Móviles</h1>
      <p>Explora los modelos disponibles por marca y capacidad. Haz clic en cualquier equipo para consultar colores y coordinar tu pedido directo por WhatsApp.</p>
      <div class="toolbar">
        <div class="search-wrap">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="catSearch" class="search-box" type="search" placeholder="Buscar por marca, modelo o memoria (ej. 128 GB)...">
        </div>
        <select id="sortSelect" class="sort-select" aria-label="Ordenar productos">
          <option value="default">Ordenar: Por marca</option>
          <option value="price-asc">Precio: Menor a mayor</option>
          <option value="price-desc">Precio: Mayor a menor</option>
        </select>
      </div>
    </div>
  </header>

  <main class="main-wrap">
    <div class="chips-bar" id="brandChips">
      <button class="chip active" data-brand="ALL">Todos <span class="cnt">20</span></button>
      
      <button class="chip" data-brand="Alcatel">Alcatel <span class="cnt">1</span></button>
      
      <button class="chip" data-brand="CLOVERTEK">CLOVERTEK <span class="cnt">1</span></button>
      
      <button class="chip" data-brand="HOTWAV">HOTWAV <span class="cnt">4</span></button>
      
      <button class="chip" data-brand="INVENS">INVENS <span class="cnt">3</span></button>
      
      <button class="chip" data-brand="Motorola">Motorola <span class="cnt">1</span></button>
      
      <button class="chip" data-brand="SKY">SKY <span class="cnt">1</span></button>
      
      <button class="chip" data-brand="Samsung">Samsung <span class="cnt">4</span></button>
      
      <button class="chip" data-brand="TCL">TCL <span class="cnt">1</span></button>
      
      <button class="chip" data-brand="TECNO">TECNO <span class="cnt">1</span></button>
      
      <button class="chip" data-brand="Xiaomi / Redmi / POCO">Xiaomi / Redmi / POCO <span class="cnt">2</span></button>
      
      <button class="chip" data-brand="iTel">iTel <span class="cnt">1</span></button>
      
    </div>

    <div class="results-meta">
      <span id="visibleCount">Mostrando 20 equipos disponibles</span>
      <span>Precios en USD</span>
    </div>

    <div class="grid" id="catalogGrid">
      
      <article class="card" data-index="0" data-brand="Alcatel" data-price="113.08" data-search="alcatel alcatel 3 (3+6+64gb) 3 gb (+6 gb virtual) · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#eef2ff;color:#4338ca;">Alcatel</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/alcatel-3-3-6-64gb.webp" alt="Alcatel 3" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Alcatel 3</h3>
          <div class="specs-row">
            <span class="spec-pill">3 GB (+6 GB virtual) · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$113.08 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Alcatel%203%20%283%2B6%2B64GB%29%20%28%24113.08%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="1" data-brand="CLOVERTEK" data-price="132.49" data-search="clovertek clovertek t12 (3+32gb) 3 gb · 32 gb">
        <div class="card-top">
          <span class="badge" style="background:#f8fafc;color:#334155;">CLOVERTEK</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/clovertek-t12-3-32gb.webp" alt="CLOVERTEK T12" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">CLOVERTEK T12</h3>
          <div class="specs-row">
            <span class="spec-pill">3 GB · 32 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$132.49 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20CLOVERTEK%20T12%20%283%2B32Gb%29%20%28%24132.49%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="2" data-brand="HOTWAV" data-price="105.49" data-search="hotwav hotwav note 16 (4+64gb) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#fefce8;color:#a16207;">HOTWAV</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/hotwav-note-16-4-64gb.webp" alt="HOTWAV Note 16" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">HOTWAV Note 16</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$105.49 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20HOTWAV%20Note%2016%20%284%2B64Gb%29%20%28%24105.49%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="3" data-brand="HOTWAV" data-price="121.26" data-search="hotwav hotwav note 12 (6+128gb) 6 gb · 128 gb">
        <div class="card-top">
          <span class="badge" style="background:#fefce8;color:#a16207;">HOTWAV</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/hotwav-note-12-6-128gb.webp" alt="HOTWAV Note 12" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">HOTWAV Note 12</h3>
          <div class="specs-row">
            <span class="spec-pill">6 GB · 128 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$121.26 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20HOTWAV%20Note%2012%20%286%2B128Gb%29%20%28%24121.26%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="4" data-brand="HOTWAV" data-price="140.00" data-search="hotwav hotwav pad 15 pro (3+64gb) 3 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#fefce8;color:#a16207;">HOTWAV</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/hotwav-pad-15-pro-3-64gb.webp" alt="Hotwav Pad 15 Pro" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Hotwav Pad 15 Pro</h3>
          <div class="specs-row">
            <span class="spec-pill">3 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$140.00 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Hotwav%20Pad%2015%20Pro%20%283%2B64Gb%29%20%28%24140.00%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="5" data-brand="HOTWAV" data-price="140.71" data-search="hotwav hotwav pad 17 pro (3+64gb) 3 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#fefce8;color:#a16207;">HOTWAV</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/hotwav-pad-17-pro-3-64gb.webp" alt="Hotwav Pad 17 Pro" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Hotwav Pad 17 Pro</h3>
          <div class="specs-row">
            <span class="spec-pill">3 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$140.71 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Hotwav%20Pad%2017%20Pro%20%283%2B64Gb%29%20%28%24140.71%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="6" data-brand="INVENS" data-price="106.49" data-search="invens invens air 1 (4+64gb) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#f5f3ff;color:#6d28d9;">INVENS</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/invens-air-1-4-64gb.webp" alt="INVENS Air 1" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">INVENS Air 1</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$106.49 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20INVENS%20Air%201%20%284%2B64Gb%29%20%28%24106.49%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="7" data-brand="INVENS" data-price="120.77" data-search="invens invens air 1 (4+128gb) 4 gb · 128 gb">
        <div class="card-top">
          <span class="badge" style="background:#f5f3ff;color:#6d28d9;">INVENS</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/invens-air-1-4-128gb.webp" alt="INVENS Air 1" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">INVENS Air 1</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 128 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$120.77 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20INVENS%20Air%201%20%284%2B128Gb%29%20%28%24120.77%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="8" data-brand="INVENS" data-price="132.20" data-search="invens invens ultra s26 (4+128gb) 4 gb · 128 gb">
        <div class="card-top">
          <span class="badge" style="background:#f5f3ff;color:#6d28d9;">INVENS</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/invens-ultra-s26-4-128gb.webp" alt="INVENS Ultra S26" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">INVENS Ultra S26</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 128 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$132.20 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20INVENS%20Ultra%20S26%20%284%2B128Gb%29%20%28%24132.20%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="9" data-brand="Motorola" data-price="147.94" data-search="motorola moto g06 (4+64gb) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#eff6ff;color:#1e40af;">Motorola</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/moto-g06-4-64gb.webp" alt="Moto G06" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Moto G06</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$147.94 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Moto%20G06%20%284%2B64GB%29%20%28%24147.94%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="10" data-brand="SKY" data-price="122.71" data-search="sky sky t10 elite (4+32gb) 4 gb · 32 gb">
        <div class="card-top">
          <span class="badge" style="background:#f0fdfa;color:#0f766e;">SKY</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/sky-t10-elite-4-32gb.webp" alt="SKY T10 Elite" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">SKY T10 Elite</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 32 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$122.71 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20SKY%20T10%20Elite%20%284%2B32Gb%29%20%28%24122.71%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="11" data-brand="Samsung" data-price="149.99" data-search="samsung galaxy a06 (4+128) 4 gb · 128 gb">
        <div class="card-top">
          <span class="badge" style="background:#eff6ff;color:#1d4ed8;">Samsung</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/galaxy-a06-4-128.webp" alt="Galaxy A06" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Galaxy A06</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 128 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$149.99 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A06%20%284%2B128%29%20%28%24149.99%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="12" data-brand="Samsung" data-price="150.32" data-search="samsung galaxy a07 (4+64gb) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#eff6ff;color:#1d4ed8;">Samsung</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/galaxy-a07-4-64gb.webp" alt="Galaxy A07" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Galaxy A07</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$150.32 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A07%20%284%2B64Gb%29%20%28%24150.32%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="13" data-brand="Samsung" data-price="158.61" data-search="samsung galaxy a07s (4+64gb) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#eff6ff;color:#1d4ed8;">Samsung</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/galaxy-a07s-4-64gb.webp" alt="Galaxy A07s" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Galaxy A07s</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$158.61 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A07s%20%284%2B64Gb%29%20%28%24158.61%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="14" data-brand="Samsung" data-price="436.59" data-search="samsung galaxy a37 5g (8+256gb) 8 gb · 256 gb">
        <div class="card-top">
          <span class="badge" style="background:#eff6ff;color:#1d4ed8;">Samsung</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/galaxy-a37-5g-8-256gb.webp" alt="Galaxy A37 5G" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Galaxy A37 5G</h3>
          <div class="specs-row">
            <span class="spec-pill">8 GB · 256 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$436.59 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A37%205G%20%288%2B256GB%29%20%28%24436.59%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="15" data-brand="TCL" data-price="132.51" data-search="tcl tcl 605 (4+8+128gb) 4 gb (+8 gb virtual) · 128 gb">
        <div class="card-top">
          <span class="badge" style="background:#fef2f2;color:#b91c1c;">TCL</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/tcl-605-4-8-128gb.webp" alt="TCL 605" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">TCL 605</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB (+8 GB virtual) · 128 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$132.51 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20TCL%20605%20%284%2B8%2B128GB%29%20%28%24132.51%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="16" data-brand="TECNO" data-price="144.64" data-search="tecno tecno spark go 3 (4+64gb) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#f0f9ff;color:#0369a1;">TECNO</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/tecno-spark-go-3-4-64gb.webp" alt="TECNO Spark Go 3" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">TECNO Spark Go 3</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$144.64 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20TECNO%20Spark%20Go%203%20%284%2B64GB%29%20%28%24144.64%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="17" data-brand="Xiaomi / Redmi / POCO" data-price="143.40" data-search="xiaomi / redmi / poco redmi a7 pro (4+64) 4 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#fff7ed;color:#c2410c;">Xiaomi / Redmi / POCO</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/redmi-a7-pro-4-64.webp" alt="Redmi A7 Pro" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Redmi A7 Pro</h3>
          <div class="specs-row">
            <span class="spec-pill">4 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$143.40 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Redmi%20A7%20Pro%20%284%2B64%29%20%28%24143.40%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="18" data-brand="Xiaomi / Redmi / POCO" data-price="150.94" data-search="xiaomi / redmi / poco poco c81x (3+64gb) 3 gb · 64 gb">
        <div class="card-top">
          <span class="badge" style="background:#fff7ed;color:#c2410c;">Xiaomi / Redmi / POCO</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/poco-c81x-3-64gb.webp" alt="Poco C81X" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">Poco C81X</h3>
          <div class="specs-row">
            <span class="spec-pill">3 GB · 64 GB</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$150.94 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Poco%20C81X%20%283%2B64Gb%29%20%28%24150.94%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
      <article class="card" data-index="19" data-brand="iTel" data-price="97.92" data-search="itel itel acity a100c edición estándar">
        <div class="card-top">
          <span class="badge" style="background:#fff1f2;color:#be123c;">iTel</span>
          <span class="stock-dot">Disponible</span>
        </div>
        <div class="card-media">
          
          <img src="./assets/img/itel-acity-a100c.webp" alt="iTel Acity A100C" loading="lazy">
          
        </div>
        <div class="card-body">
          <h3 class="model">iTel Acity A100C</h3>
          <div class="specs-row">
            <span class="spec-pill">Edición Estándar</span>
            <span class="spec-pill muted">Varios colores</span>
          </div>
          <div class="price-row">
            <div>
              <span class="price-label">Precio</span>
              <div class="price">$97.92 <small>USD</small></div>
            </div>
          </div>
          <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20iTel%20Acity%20A100C%20%28%2497.92%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
            <span>Pedir por WhatsApp</span>
          </a>
        </div>
      </article>
      
    </div>

    <div class="empty-state" id="emptyState">
      <strong>No encontramos equipos con ese criterio</strong>
      <p>Prueba borrando el texto de búsqueda o selecciona "Todos" en las marcas.</p>
    </div>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-grid">
        <div class="footer-col">
          <h4>Atención y Pedidos</h4>
          <p>Atención por WhatsApp: Lun – Sáb · 9:00 AM – 7:00 PM<br>Respuesta directa por WhatsApp sin intermediarios.</p>
        </div>
        <div class="footer-col">
          <h4>Entrega y Disponibilidad</h4>
          <p>Coordinación de entrega directa y confirmación de colores al momento del pedido.</p>
        </div>
        <div class="footer-col">
          <h4>Garantía y Soporte</h4>
          <p>Equipos verificados · Consulta condiciones de garantía antes de confirmar tu compra.</p>
        </div>
      </div>
      <div class="footer-bottom">
        <span>Catálogo de Dispositivos Móviles · Precios expresados en USD</span>
        <a class="back-top" href="#top">↑ Volver arriba</a>
      </div>
    </div>
  </footer>

  <a class="fab-wa" href="https://wa.me/5352725002?text=Hola%2C%20quisiera%20consultar%20disponibilidad%20de%20equipos%20del%20cat%C3%A1logo." target="_blank" rel="noopener">
    <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/></svg>
    <span>Consultar por WhatsApp</span>
  </a>

  <script>
    (function() {
      const chips = document.querySelectorAll('#brandChips .chip');
      const search = document.getElementById('catSearch');
      const sortSelect = document.getElementById('sortSelect');
      const grid = document.getElementById('catalogGrid');
      const cards = Array.from(document.querySelectorAll('#catalogGrid .card'));
      const countLabel = document.getElementById('visibleCount');
      const emptyState = document.getElementById('emptyState');
      let activeBrand = 'ALL';

      function updateView() {
        const q = (search.value || '').trim().toLowerCase();
        const sortBy = sortSelect.value;

        const sorted = [...cards].sort((a, b) => {
          if (sortBy === 'price-asc') return parseFloat(a.dataset.price) - parseFloat(b.dataset.price);
          if (sortBy === 'price-desc') return parseFloat(b.dataset.price) - parseFloat(a.dataset.price);
          return parseInt(a.dataset.index, 10) - parseInt(b.dataset.index, 10);
        });

        let visible = 0;
        sorted.forEach(card => {
          const matchBrand = activeBrand === 'ALL' || card.dataset.brand === activeBrand;
          const matchText = !q || card.dataset.search.includes(q);
          const show = matchBrand && matchText;
          card.style.display = show ? '' : 'none';
          if (show) visible++;
          grid.appendChild(card);
        });

        countLabel.textContent = `Mostrando ${visible} ${visible === 1 ? 'equipo disponible' : 'equipos disponibles'}`;
        emptyState.style.display = visible === 0 ? 'block' : 'none';
      }

      chips.forEach(chip => {
        chip.addEventListener('click', () => {
          chips.forEach(c => c.classList.remove('active'));
          chip.classList.add('active');
          activeBrand = chip.dataset.brand;
          updateView();
        });
      });

      search.addEventListener('input', updateView);
      sortSelect.addEventListener('change', updateView);
    })();
  </script>
</body>
</html>
