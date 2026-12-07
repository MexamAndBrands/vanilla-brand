// Vanilla Brand — simple vanilla JS driving the product category
// toggle and the header scroll spy. No build step, no dependencies.

(function () {
  /* ---------------------------------------------------------------------
     Loads each [data-include] mount point's HTML component from the
     components/ folder before the rest of the page initializes. Repeats
     until none are left, so components can include other components
  --------------------------------------------------------------------- */
  async function includeComponents() {
    let mounts;
    while ((mounts = Array.from(document.querySelectorAll("[data-include]"))).length) {
      await includeMounts(mounts);
    }
  }

  async function includeMounts(mounts) {
    await Promise.all(
      mounts.map(async (mount) => {
        const url = mount.getAttribute("data-include");
        try {
          const res = await fetch(url);
          if (!res.ok) throw new Error(`Failed to load ${url}`);
          mount.outerHTML = await res.text();
        } catch (err) {
          console.error(err);
          mount.removeAttribute("data-include");
          mount.innerHTML = `<p style="color:#c66">Could not load component: ${url}</p>`;
        }
      })
    );
  }

  /* ---------------------------------------------------------------------
     Product category toggle + rendering
  --------------------------------------------------------------------- */
  function initProducts() {
    const grid = document.querySelector("[data-products-grid]");
    const toggleWrap = document.querySelector("[data-category-toggle]");
    if (!grid || !window.VANILLA_PRODUCTS) return;

    // Build the category filter buttons from data: a hexagon frame with a
    // simple line icon inside.
    if (toggleWrap && window.VANILLA_CATEGORIES) {
      toggleWrap.innerHTML = window.VANILLA_CATEGORIES
        .map(
          (c) => `
        <button class="category-toggle__item" data-category="${c.id}">
          <svg class="category-toggle__icon" viewBox="0 0 48 48" aria-hidden="true">
            <path class="category-toggle__hex" d="M24 4 41.3 14v20L24 44 6.7 34V14Z"/>
            <path class="category-toggle__glyph" d="${c.icon}"/>
          </svg>
          <span class="category-toggle__label">${c.label}</span>
        </button>`
        )
        .join("");
    }

    const toggles = Array.from(document.querySelectorAll(".category-toggle__item"));
    if (toggles.length === 0) return;

    function render(category) {
      const items =
        category === "all"
          ? window.VANILLA_PRODUCTS
          : window.VANILLA_PRODUCTS.filter((p) => p.category === category);
      grid.innerHTML = items
        .map(
          (p) => `
        <article class="product-card">
          <div class="product-card__image">${p.image ? `<img src="${p.image}" alt="${p.name}">` : "No Image"}</div>
          <div class="product-card__body">
            <h3 class="product-card__name">${p.name}</h3>
            <p class="product-card__desc">${p.description}</p>
            ${p.rating ? `
            <div class="product-card__meta">
              <span class="product-card__stars" role="img" aria-label="Rated ${p.rating} out of 5">${"★".repeat(Math.round(p.rating))}${"☆".repeat(5 - Math.round(p.rating))}</span>
              ${p.sold ? `<span class="product-card__sold">${p.sold} bought</span>` : ""}
            </div>` : ""}
            <span class="product-card__price">${p.price}</span>
          </div>
        </article>`
        )
        .join("");
    }

    toggles.forEach((btn) => {
      btn.addEventListener("click", () => {
        toggles.forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        render(btn.dataset.category);
      });
    });

    // Default to first category
    if (toggles[0]) {
      toggles[0].classList.add("is-active");
      render(toggles[0].dataset.category);
    }
  }

  /* ---------------------------------------------------------------------
     Scroll spy: puts .is-active on the header link whose section is in
     view (the one crossing a line 40% down the screen).
  --------------------------------------------------------------------- */
  function initNavSpy() {
    const links = Array.from(document.querySelectorAll(".site-nav__link"));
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

  document.addEventListener("DOMContentLoaded", async () => {
    await includeComponents();

    initProducts();
    initNavSpy();
  });
})();
