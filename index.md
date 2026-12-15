---
# layout: default
# title: Catálogo de Dispositivos Móviles
---

<style>
  .cat-wrap { max-width: 1200px; margin: 0 auto; padding: 16px; font-family: system-ui, -apple-system, sans-serif; }
  .cat-header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 16px; }
  .cat-title { margin: 0; font-size: clamp(1.4rem, 2.5vw, 2rem); color: #0f172a; }
  .cat-sub { margin: 4px 0 0; color: #475569; font-size: 0.95rem; }
  .search-box { flex: 1 1 240px; max-width: 340px; padding: 10px 14px; border: 1px solid #cbd5e1; border-radius: 10px; font-size: 0.95rem; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }
  .chip { border: 1px solid #cbd5e1; background: #fff; color: #1e293b; padding: 6px 12px; border-radius: 999px; cursor: pointer; font-size: 0.85rem; transition: .15s; }
  .chip.active, .chip:hover { background: #0f172a; color: #fff; border-color: #0f172a; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }
  .card { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 2px 8px rgba(15,23,42,.04); transition: transform .15s, box-shadow .15s; }
  .card:hover { transform: translateY(-3px); box-shadow: 0 8px 20px rgba(15,23,42,.08); }
  .card-media { background: #f8fafc; height: 165px; display: flex; align-items: center; justify-content: center; padding: 12px; }
  .card-media img { max-height: 100%; max-width: 100%; object-fit: contain; }
  .no-img { font-size: 2.5rem; }
  .card-body { padding: 14px; display: flex; flex-direction: column; flex: 1; gap: 8px; }
  .badge { align-self: flex-start; background: #eef2ff; color: #3730a3; font-size: 0.75rem; font-weight: 600; padding: 3px 8px; border-radius: 6px; }
  .model { margin: 0; font-size: 1rem; color: #0f172a; line-height: 1.3; }
  .price { margin: auto 0 4px; font-size: 1.2rem; font-weight: 700; color: #0f172a; }
  .price span { font-size: 0.75rem; font-weight: 500; color: #64748b; }
  .btn-wa { display: block; text-align: center; text-decoration: none; background: #16a34a; color: #fff; font-weight: 600; font-size: 0.9rem; padding: 9px 12px; border-radius: 9px; }
  .btn-wa:hover { background: #15803d; }
  @media (max-width: 480px) {
    .grid { grid-template-columns: repeat(2, 1fr); gap: 10px; }
    .card-media { height: 125px; }
    .card-body { padding: 10px; }
    .model { font-size: 0.9rem; }
    .btn-wa { font-size: 0.8rem; padding: 8px; }
  }
</style>

<div class="cat-wrap">
  <div class="cat-header">
    <div>
      <h1 class="cat-title">Catálogo de Dispositivos Móviles</h1>
      <p class="cat-sub">Precios en USD · Consulta colores disponibles directamente por WhatsApp</p>
    </div>
    <input id="catSearch" class="search-box" type="search" placeholder="Buscar modelo o marca...">
  </div>

  <div class="chips" id="brandChips">
    <button class="chip active" data-brand="ALL">Todos</button><button class="chip" data-brand="Alcatel">Alcatel</button><button class="chip" data-brand="BLU">BLU</button><button class="chip" data-brand="CLOVERTEK">CLOVERTEK</button><button class="chip" data-brand="HOTWAV">HOTWAV</button><button class="chip" data-brand="INVENS">INVENS</button><button class="chip" data-brand="Motorola">Motorola</button><button class="chip" data-brand="SKY">SKY</button><button class="chip" data-brand="Samsung">Samsung</button><button class="chip" data-brand="TCL">TCL</button><button class="chip" data-brand="TECNO">TECNO</button><button class="chip" data-brand="Xiaomi / Redmi / POCO">Xiaomi / Redmi / POCO</button><button class="chip" data-brand="iTel">iTel</button>
  </div>

  <div class="grid" id="catalogGrid">
    
        <article class="card" data-brand="Alcatel" data-search="alcatel alcatel 3 (3+6+64gb)">
          <div class="card-media"><img src="./assets/img/alcatel-3-3-6-64gb.png" alt="Alcatel 3 (3+6+64GB)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Alcatel</span>
            <h3 class="model">Alcatel 3 (3+6+64GB)</h3>
            <p class="price">$113.08 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Alcatel%203%20%283%2B6%2B64GB%29%20%28%24113.08%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="BLU" data-search="blu blu k2 (4+4+64)">
          <div class="card-media"><img src="./assets/img/blu-k2-4-4-64.png" alt="BLU K2 (4+4+64)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">BLU</span>
            <h3 class="model">BLU K2 (4+4+64)</h3>
            <p class="price">$111.68 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20BLU%20K2%20%284%2B4%2B64%29%20%28%24111.68%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="CLOVERTEK" data-search="clovertek clovertek t12 (3+32gb)">
          <div class="card-media"><img src="./assets/img/clovertek-t12-3-32gb.png" alt="CLOVERTEK T12 (3+32Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">CLOVERTEK</span>
            <h3 class="model">CLOVERTEK T12 (3+32Gb)</h3>
            <p class="price">$132.49 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20CLOVERTEK%20T12%20%283%2B32Gb%29%20%28%24132.49%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="HOTWAV" data-search="hotwav hotwav note 12 (6+128gb)">
          <div class="card-media"><img src="./assets/img/hotwav-note-12-6-128gb.webp" alt="HOTWAV Note 12 (6+128Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">HOTWAV</span>
            <h3 class="model">HOTWAV Note 12 (6+128Gb)</h3>
            <p class="price">$121.26 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20HOTWAV%20Note%2012%20%286%2B128Gb%29%20%28%24121.26%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="HOTWAV" data-search="hotwav hotwav pad 15 pro (3+64gb)">
          <div class="card-media"><img src="./assets/img/hotwav-pad-15-pro-3-64gb.webp" alt="Hotwav Pad 15 Pro (3+64Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">HOTWAV</span>
            <h3 class="model">Hotwav Pad 15 Pro (3+64Gb)</h3>
            <p class="price">$140.00 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Hotwav%20Pad%2015%20Pro%20%283%2B64Gb%29%20%28%24140.00%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="HOTWAV" data-search="hotwav hotwav pad 17 pro (3+64gb)">
          <div class="card-media"><img src="./assets/img/hotwav-pad-17-pro-3-64gb.webp" alt="Hotwav Pad 17 Pro (3+64Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">HOTWAV</span>
            <h3 class="model">Hotwav Pad 17 Pro (3+64Gb)</h3>
            <p class="price">$140.71 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Hotwav%20Pad%2017%20Pro%20%283%2B64Gb%29%20%28%24140.71%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="INVENS" data-search="invens invens air 1 (4+64gb)">
          <div class="card-media"><img src="./assets/img/invens-air-1-4-64gb.webp" alt="INVENS Air 1 (4+64Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">INVENS</span>
            <h3 class="model">INVENS Air 1 (4+64Gb)</h3>
            <p class="price">$106.49 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20INVENS%20Air%201%20%284%2B64Gb%29%20%28%24106.49%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="INVENS" data-search="invens invens air 1 (4+128gb)">
          <div class="card-media"><img src="./assets/img/invens-air-1-4-128gb.webp" alt="INVENS Air 1 (4+128Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">INVENS</span>
            <h3 class="model">INVENS Air 1 (4+128Gb)</h3>
            <p class="price">$120.77 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20INVENS%20Air%201%20%284%2B128Gb%29%20%28%24120.77%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="INVENS" data-search="invens invens ultra s26 (4+128gb)">
          <div class="card-media"><img src="./assets/img/invens-ultra-s26-4-128gb.webp" alt="INVENS Ultra S26 (4+128Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">INVENS</span>
            <h3 class="model">INVENS Ultra S26 (4+128Gb)</h3>
            <p class="price">$132.20 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20INVENS%20Ultra%20S26%20%284%2B128Gb%29%20%28%24132.20%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Motorola" data-search="motorola moto g06 (4+64gb)">
          <div class="card-media"><img src="./assets/img/moto-g06-4-64gb.webp" alt="Moto G06 (4+64GB)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Motorola</span>
            <h3 class="model">Moto G06 (4+64GB)</h3>
            <p class="price">$147.94 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Moto%20G06%20%284%2B64GB%29%20%28%24147.94%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="SKY" data-search="sky sky t10 elite (4+32gb)">
          <div class="card-media"><img src="./assets/img/sky-t10-elite-4-32gb.png" alt="SKY T10 Elite (4+32Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">SKY</span>
            <h3 class="model">SKY T10 Elite (4+32Gb)</h3>
            <p class="price">$122.71 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20SKY%20T10%20Elite%20%284%2B32Gb%29%20%28%24122.71%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Samsung" data-search="samsung galaxy a06 (4+128)">
          <div class="card-media"><img src="./assets/img/galaxy-a06-4-128.jpg" alt="Galaxy A06 (4+128)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Samsung</span>
            <h3 class="model">Galaxy A06 (4+128)</h3>
            <p class="price">$149.99 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A06%20%284%2B128%29%20%28%24149.99%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Samsung" data-search="samsung galaxy a07 (4+64gb)">
          <div class="card-media"><img src="./assets/img/galaxy-a07-4-64gb.png" alt="Galaxy A07 (4+64Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Samsung</span>
            <h3 class="model">Galaxy A07 (4+64Gb)</h3>
            <p class="price">$150.32 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A07%20%284%2B64Gb%29%20%28%24150.32%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Samsung" data-search="samsung galaxy a07s (4+64gb)">
          <div class="card-media"><img src="./assets/img/galaxy-a07s-4-64gb.png" alt="Galaxy A07s (4+64Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Samsung</span>
            <h3 class="model">Galaxy A07s (4+64Gb)</h3>
            <p class="price">$158.61 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A07s%20%284%2B64Gb%29%20%28%24158.61%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Samsung" data-search="samsung galaxy a37 5g (8+256gb)">
          <div class="card-media"><img src="./assets/img/galaxy-a37-5g-8-256gb.png" alt="Galaxy A37 5G (8+256GB)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Samsung</span>
            <h3 class="model">Galaxy A37 5G (8+256GB)</h3>
            <p class="price">$436.59 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Galaxy%20A37%205G%20%288%2B256GB%29%20%28%24436.59%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="TCL" data-search="tcl tcl 605 (4+8+128gb)">
          <div class="card-media"><img src="./assets/img/tcl-605-4-8-128gb.png" alt="TCL 605 (4+8+128GB)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">TCL</span>
            <h3 class="model">TCL 605 (4+8+128GB)</h3>
            <p class="price">$132.51 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20TCL%20605%20%284%2B8%2B128GB%29%20%28%24132.51%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="TECNO" data-search="tecno tecno spark go 3 (4+64gb)">
          <div class="card-media"><img src="./assets/img/tecno-spark-go-3-4-64gb.png" alt="TECNO Spark Go 3 (4+64GB)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">TECNO</span>
            <h3 class="model">TECNO Spark Go 3 (4+64GB)</h3>
            <p class="price">$144.64 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20TECNO%20Spark%20Go%203%20%284%2B64GB%29%20%28%24144.64%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Xiaomi / Redmi / POCO" data-search="xiaomi / redmi / poco redmi a7 pro (4+64)">
          <div class="card-media"><img src="./assets/img/redmi-a7-pro-4-64.webp" alt="Redmi A7 Pro (4+64)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Xiaomi / Redmi / POCO</span>
            <h3 class="model">Redmi A7 Pro (4+64)</h3>
            <p class="price">$143.40 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Redmi%20A7%20Pro%20%284%2B64%29%20%28%24143.40%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="Xiaomi / Redmi / POCO" data-search="xiaomi / redmi / poco poco c81x (3+64gb)">
          <div class="card-media"><img src="./assets/img/poco-c81x-3-64gb.jpg" alt="Poco C81X (3+64Gb)" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">Xiaomi / Redmi / POCO</span>
            <h3 class="model">Poco C81X (3+64Gb)</h3>
            <p class="price">$150.94 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20Poco%20C81X%20%283%2B64Gb%29%20%28%24150.94%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
        <article class="card" data-brand="iTel" data-search="itel itel acity a100c">
          <div class="card-media"><img src="./assets/img/itel-acity-a100c.png" alt="iTel Acity A100C" loading="lazy"></div>
          <div class="card-body">
            <span class="badge">iTel</span>
            <h3 class="model">iTel Acity A100C</h3>
            <p class="price">$97.92 <span>USD</span></p>
            <a class="btn-wa" href="https://wa.me/5352725002?text=Hola%2C%20me%20interesa%20el%20iTel%20Acity%20A100C%20%28%2497.92%29.%20%C2%BFQu%C3%A9%20colores%20tienes%20disponibles%3F" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>
  </div>
</div>

<script>
  (function() {
    const chips = document.querySelectorAll('#brandChips .chip');
    const search = document.getElementById('catSearch');
    const cards = document.querySelectorAll('#catalogGrid .card');
    let activeBrand = 'ALL';

    function filterCards() {
      const q = (search.value || '').trim().toLowerCase();
      cards.forEach(card => {
        const matchBrand = activeBrand === 'ALL' || card.dataset.brand === activeBrand;
        const matchText = !q || card.dataset.search.includes(q);
        card.style.display = (matchBrand && matchText) ? '' : 'none';
      });
    }

    chips.forEach(chip => {
      chip.addEventListener('click', () => {
        chips.forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        activeBrand = chip.dataset.brand;
        filterCards();
      });
    });

    search.addEventListener('input', filterCards);
  })();
</script>
