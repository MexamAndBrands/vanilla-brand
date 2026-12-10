// Vanilla Brand — simple vanilla JS driving the product category
// toggle, the add-to-cart buttons, the header cart count
// and the header scroll spy. No build step, no dependencies.

(function () {
  /* ---------------------------------------------------------------------
     Product category toggle + rendering
  --------------------------------------------------------------------- */
  function escapeHTML(str) {
    return String(str).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  async function initProducts() {
    const grid = document.querySelector("[data-products-grid]");
    const toggleWrap = document.querySelector("[data-category-toggle]");
    if (!grid || !window.OVStore) return;

    let products;
    try {
      products = await window.OVStore.getProducts();
    } catch (err) {
      grid.innerHTML = '<p class="products__message">Our products could not be loaded. Please refresh the page.</p>';
      return;
    }

    // Build the category filter buttons from data: the brand bloom behind,
    // with the category's line icon on top ("All" is the bloom alone).
    if (toggleWrap && window.VANILLA_CATEGORIES) {
      const bloom = `<g class="category-toggle__bloom" transform="translate(24 28.5) scale(0.19)">${window.VANILLA_BLOOM}</g>`;
      toggleWrap.innerHTML = window.VANILLA_CATEGORIES
        .map(
          (c) => `
        <button class="category-toggle__item" data-category="${c.id}">
          <svg class="category-toggle__icon" viewBox="0 0 48 48" aria-hidden="true">
            ${bloom}
            ${c.icon ? `<g transform="translate(0 4.5)"><path class="category-toggle__halo" d="${c.icon}"/><path class="category-toggle__glyph" d="${c.icon}"/></g>` : ""}
          </svg>
          <span class="category-toggle__label">${c.label}</span>
        </button>`
        )
        .join("");
    }

    const toggles = Array.from(document.querySelectorAll(".category-toggle__item"));
    const LOW_STOCK = 5;

    function stockNote(p) {
      if (p.stock === 0) return ""; // the button already says "Sold out"
      if (p.stock <= LOW_STOCK) return `<span class="product-card__stock product-card__stock--low">Only ${p.stock} left</span>`;
      return "";
    }

    function render(category) {
      const items = category === "all" ? products : products.filter((p) => p.category === category);
      grid.innerHTML = items
        .map(
          (p) => `
        <article class="product-card${p.stock === 0 ? " is-sold-out" : ""}">
          <div class="product-card__image">${p.image ? `<img src="${escapeHTML(p.image)}" alt="${escapeHTML(p.name)}">` : "No Image"}</div>
          <div class="product-card__body">
            <h3 class="product-card__name">${escapeHTML(p.name)}</h3>
            <p class="product-card__desc">${escapeHTML(p.description)}</p>
            ${p.rating ? `
            <div class="product-card__meta">
              <span class="product-card__stars" role="img" aria-label="Rated ${p.rating} out of 5">${"★".repeat(Math.round(p.rating))}${"☆".repeat(5 - Math.round(p.rating))}</span>
              ${p.sold ? `<span class="product-card__sold">${escapeHTML(p.sold)} bought</span>` : ""}
            </div>` : ""}
            <div class="product-card__buy">
              <span class="product-card__price">${window.OVStore.formatPrice(p.price)}</span>
              ${stockNote(p)}
            </div>
            <div class="product-card__action" data-action-for="${escapeHTML(p.id)}">${actionHTML(p)}</div>
          </div>
        </article>`
        )
        .join("");
    }

    // Amount of each product already in the cart (ids and amounts only).
    function cartQty(id) {
      const line = window.OVStore.getCartLines().find((l) => l.id === id);
      return line ? line.qty : 0;
    }

    // Sold out: a plain label. Not in the cart: "Add to cart".
    // In the cart: a − amount + stepper, like on the cart page.
    function actionHTML(p) {
      if (p.stock === 0) return '<span class="btn btn--small product-card__add" aria-disabled="true">Sold out</span>';
      const qty = cartQty(p.id);
      if (!qty) return '<button class="btn btn--small product-card__add" type="button" data-step="1">Add to cart</button>';
      const name = escapeHTML(p.name);
      return `
        <div class="qty product-card__qty" role="group" aria-label="Amount of ${name} in your cart">
          <button class="qty__btn" type="button" data-step="-1" aria-label="${qty === 1 ? "Remove from cart" : "One fewer"}">−</button>
          <span class="qty__value" aria-live="polite">${qty} in cart</span>
          <button class="qty__btn" type="button" data-step="1" aria-label="One more"${qty >= p.stock ? " disabled" : ""}>+</button>
        </div>`;
    }

    function refreshActions() {
      grid.querySelectorAll("[data-action-for]").forEach((el) => {
        const p = products.find((x) => x.id === el.dataset.actionFor);
        if (p) el.innerHTML = actionHTML(p);
      });
    }

    grid.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-step]");
      const wrap = btn && btn.closest("[data-action-for]");
      if (!wrap || btn.disabled) return;
      const id = wrap.dataset.actionFor;
      const wasButton = btn.classList.contains("product-card__add");
      await window.OVStore.setQuantity(id, cartQty(id) + Number(btn.dataset.step));
      // Keep keyboard focus on the control that replaced the one pressed.
      const next = wrap.querySelector(wasButton ? '[data-step="1"]' : `[data-step="${btn.dataset.step}"]:not(:disabled)`) || wrap.querySelector("button");
      if (next) next.focus();
    });

    document.addEventListener("ov:cart-change", refreshActions);

    if (toggles.length === 0) {
      render("all");
      return;
    }

    toggles.forEach((btn) => {
      btn.addEventListener("click", () => {
        toggles.forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        render(btn.dataset.category);
      });
    });

    // Default to first category
    toggles[0].classList.add("is-active");
    render(toggles[0].dataset.category);
  }

  /* ---------------------------------------------------------------------
     Cart count in the header, on every page.
  --------------------------------------------------------------------- */
  function initCartBadge() {
    const badges = document.querySelectorAll("[data-cart-count]");
    if (!badges.length || !window.OVStore) return;
    function update() {
      const n = window.OVStore.getCartCount();
      badges.forEach((b) => {
        b.textContent = n;
        b.hidden = n === 0;
        const link = b.closest("a");
        if (link) link.setAttribute("aria-label", n ? `Cart, ${n} item${n === 1 ? "" : "s"}` : "Cart, empty");
      });
    }
    document.addEventListener("ov:cart-change", update);
    update();
  }

  /* ---------------------------------------------------------------------
     Scroll spy: puts .is-active on the header link whose section is in
     view (the one crossing a line 40% down the screen).
  --------------------------------------------------------------------- */
  function initNavSpy() {
    // Only same-page links (#section) can be tracked; other pages' links are skipped.
    const links = Array.from(document.querySelectorAll('.site-nav__link[href^="#"]'));
    const pairs = links
      .map((link) => [link, document.querySelector(link.getAttribute("href"))])
      .filter(([, section]) => section);
    if (!pairs.length) return;

    function update() {
      const line = window.innerHeight * 0.4;
      let current = null;
      pairs.forEach(([link, section]) => {
        const r = section.getBoundingClientRect();
        if (r.top <= line && r.bottom > line) current = link;
      });
      // At the very bottom the last sections can't reach the line, so pick
      // the lowest one that has come into view.
      const atBottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
      if (atBottom) {
        pairs.forEach(([link, section]) => {
          if (section.getBoundingClientRect().top < window.innerHeight * 0.75) current = link;
        });
      }
      links.forEach((l) => l.classList.toggle("is-active", l === current));
    }

    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  document.addEventListener("DOMContentLoaded", () => {
    initProducts();
    initCartBadge();
    initNavSpy();
  });
})();
