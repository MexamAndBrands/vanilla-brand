// Origin Vanilla — the cart page (cart.html) and checkout page (checkout.html).
// All data goes through window.OVStore (js/store.js).

(function () {
  const S = () => window.OVStore;

  function esc(str) {
    return String(str == null ? "" : str).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function adjustedNotice(adjusted) {
    if (!adjusted.length) return "";
    const items = adjusted.map((a) => {
      if (a.reason === "sold-out") return `<li>${esc(a.name)} has sold out and was removed.</li>`;
      if (a.reason === "limited") return `<li>Only ${a.qty} of ${esc(a.name)} left, so we lowered the amount.</li>`;
      return "<li>An item is no longer available and was removed.</li>";
    }).join("");
    return `<div class="shop-notice" role="status"><ul>${items}</ul></div>`;
  }

  function emptyState(message) {
    return `
      <div class="shop-empty">
        <p>${message}</p>
        <a class="btn" href="index.html#categories">Shop Vanilla</a>
      </div>`;
  }

  function summaryRows(cart) {
    return `
      <dl class="order-summary__totals">
        <div><dt>Subtotal</dt><dd>${S().formatPrice(cart.subtotal)}</dd></div>
        <div><dt>Shipping</dt><dd class="order-summary__muted">Calculated later</dd></div>
      </dl>`;
  }

  /* ---------------------------------------------------------------------
     Cart page
  --------------------------------------------------------------------- */
  async function initCartPage(root) {
    let lastNotice = "";

    async function render() {
      let cart;
      try {
        cart = await S().getCart();
      } catch (e) {
        root.innerHTML = '<p class="shop-notice">Your cart could not be loaded. Please refresh the page.</p>';
        return;
      }
      const notice = adjustedNotice(cart.adjusted) || lastNotice;
      lastNotice = "";
      if (!cart.lines.length) {
        root.innerHTML = notice + emptyState("Your cart is empty.");
        return;
      }
      root.innerHTML = `
        ${notice}
        <div class="cart__layout">
          <ul class="cart__lines">
            ${cart.lines.map((l) => `
            <li class="cart-line" data-id="${esc(l.product.id)}">
              <div class="cart-line__image">${l.product.image ? `<img src="${esc(l.product.image)}" alt="">` : ""}</div>
              <div class="cart-line__info">
                <h2 class="cart-line__name">${esc(l.product.name)}</h2>
                <p class="cart-line__unit">${S().formatPrice(l.product.price)} each</p>
                ${l.qty >= l.product.stock ? `<p class="cart-line__limit">That's all we have in stock.</p>` : ""}
              </div>
              <div class="qty" role="group" aria-label="Amount of ${esc(l.product.name)}">
                <button class="qty__btn" type="button" data-step="-1" aria-label="One fewer">−</button>
                <input class="qty__input" type="number" inputmode="numeric" min="1" max="${l.product.stock}" value="${l.qty}" aria-label="Amount">
                <button class="qty__btn" type="button" data-step="1" aria-label="One more"${l.qty >= l.product.stock ? " disabled" : ""}>+</button>
              </div>
              <p class="cart-line__total">${S().formatPrice(l.lineTotal)}</p>
              <button class="cart-line__remove" type="button" data-remove>Remove</button>
            </li>`).join("")}
          </ul>
          <aside class="order-summary">
            <h2 class="order-summary__title">Summary</h2>
            ${summaryRows(cart)}
            <a class="btn order-summary__cta" href="checkout.html">Checkout</a>
            <a class="order-summary__link" href="index.html#categories">Continue shopping</a>
          </aside>
        </div>`;
    }

    root.addEventListener("click", async (e) => {
      const line = e.target.closest(".cart-line");
      if (!line) return;
      const id = line.dataset.id;
      if (e.target.closest("[data-remove]")) {
        S().removeFromCart(id);
      } else if (e.target.closest("[data-step]")) {
        const input = line.querySelector(".qty__input");
        const want = Number(input.value) + Number(e.target.closest("[data-step]").dataset.step);
        if (want < 1) S().removeFromCart(id);
        else await S().setQuantity(id, want);
      }
    });

    root.addEventListener("change", async (e) => {
      if (!e.target.matches(".qty__input")) return;
      const id = e.target.closest(".cart-line").dataset.id;
      const want = Math.floor(Number(e.target.value) || 0);
      if (want < 1) { S().removeFromCart(id); return; }
      // Set the notice first; setQuantity's change event re-renders the cart.
      const product = await S().getProduct(id);
      if (product && want > product.stock) lastNotice = `<div class="shop-notice" role="status">We only have ${product.stock} of ${esc(product.name)} in stock.</div>`;
      await S().setQuantity(id, want);
    });

    document.addEventListener("ov:cart-change", render);
    render();
  }

  /* ---------------------------------------------------------------------
     Checkout page
  --------------------------------------------------------------------- */
  const FIELDS = [
    { group: "Contact", fields: [
      { name: "fullName", label: "Full name", autocomplete: "name", required: true },
      { name: "email", label: "Email", type: "email", autocomplete: "email", required: true },
      { name: "phone", label: "Phone", type: "tel", autocomplete: "tel", required: true, hint: "In case we need to reach you about delivery." }
    ]},
    { group: "Delivery address", fields: [
      { name: "line1", label: "Address line 1", autocomplete: "address-line1", required: true },
      { name: "line2", label: "Address line 2 (optional)", autocomplete: "address-line2" },
      { name: "city", label: "Town or city", autocomplete: "address-level2", required: true, half: true },
      { name: "region", label: "County, state or region", autocomplete: "address-level1", half: true },
      { name: "postalCode", label: "Postcode / ZIP", autocomplete: "postal-code", required: true, half: true },
      { name: "country", label: "Country", autocomplete: "country-name", required: true, half: true }
    ]},
    { group: "Notes", fields: [
      { name: "notes", label: "Delivery notes (optional)", type: "textarea" }
    ]}
  ];

  function fieldHTML(f) {
    const id = "co-" + f.name;
    const attrs = `id="${id}" name="${f.name}" autocomplete="${f.autocomplete || "off"}"${f.required ? " required" : ""}`;
    const control = f.type === "textarea"
      ? `<textarea ${attrs} rows="3" maxlength="500"></textarea>`
      : `<input ${attrs} type="${f.type || "text"}" maxlength="200">`;
    return `
      <div class="field${f.half ? " field--half" : ""}">
        <label for="${id}">${f.label}</label>
        ${control}
        ${f.hint ? `<p class="field__hint">${f.hint}</p>` : ""}
        <p class="field__error" id="${id}-error" hidden></p>
      </div>`;
  }

  function fieldError(el) {
    const v = el.value.trim();
    if (el.required && !v) return "Please fill this in.";
    if (el.type === "email" && v && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return "Please enter a valid email address.";
    if (el.type === "tel" && v && v.replace(/\D/g, "").length < 7) return "Please enter a valid phone number.";
    return "";
  }

  function showError(el, msg) {
    const err = document.getElementById(el.id + "-error");
    el.setAttribute("aria-invalid", msg ? "true" : "false");
    if (msg) el.setAttribute("aria-describedby", err.id); else el.removeAttribute("aria-describedby");
    err.textContent = msg;
    err.hidden = !msg;
  }

  function orderItemsHTML(items) {
    return `
      <ul class="order-summary__items">
        ${items.map((i) => `
        <li>
          <span class="order-summary__qty">${i.qty}×</span>
          <span class="order-summary__name">${esc(i.name)}</span>
          <span class="order-summary__price">${S().formatPrice(i.total)}</span>
        </li>`).join("")}
      </ul>`;
  }

  function confirmationHTML(order) {
    const a = order.shippingAddress;
    return `
      <div class="order-confirmation">
        <span class="eyebrow">Order ${esc(order.orderId)}</span>
        <h2>Thank you, ${esc(order.customer.fullName.split(" ")[0])}</h2>
        <p>Your order details were downloaded as <strong>${esc(order.orderId)}.json</strong> and your cart has been cleared.</p>
        <p class="order-confirmation__note">Online payment isn’t available yet, so no payment was taken. Please send us the order file at <a href="mailto:mexamltd@gmail.com?subject=${encodeURIComponent("Order " + order.orderId)}">mexamltd@gmail.com</a> and we’ll confirm shipping and payment with you.</p>
        <div class="order-confirmation__grid">
          <div>
            <h3>Items</h3>
            ${orderItemsHTML(order.items.map((i) => ({ qty: i.quantity, name: i.name, total: i.lineTotal })))}
            <dl class="order-summary__totals">
              <div><dt>Subtotal</dt><dd>${S().formatPrice(order.subtotal)}</dd></div>
              <div><dt>Shipping</dt><dd class="order-summary__muted">Calculated later</dd></div>
            </dl>
          </div>
          <div>
            <h3>Delivering to</h3>
            <address>
              ${esc(order.customer.fullName)}<br>
              ${esc(a.line1)}<br>
              ${a.line2 ? esc(a.line2) + "<br>" : ""}
              ${esc(a.city)}${a.region ? ", " + esc(a.region) : ""}<br>
              ${esc(a.postalCode)}<br>
              ${esc(a.country)}
            </address>
          </div>
        </div>
        <div class="order-confirmation__actions">
          <button class="btn btn--outline" type="button" data-redownload>Download order again</button>
          <a class="btn" href="index.html#categories">Back to the shop</a>
        </div>
      </div>`;
  }

  async function initCheckoutPage(root) {
    let cart;
    try {
      cart = await S().getCart();
    } catch (e) {
      root.innerHTML = '<p class="shop-notice">Your order could not be loaded. Please refresh the page.</p>';
      return;
    }
    if (!cart.lines.length) {
      root.innerHTML = adjustedNotice(cart.adjusted) + emptyState("Your cart is empty, so there’s nothing to check out yet.");
      return;
    }

    root.innerHTML = `
      ${adjustedNotice(cart.adjusted)}
      <div class="checkout__layout">
        <form class="checkout__form" novalidate data-checkout-form>
          ${FIELDS.map((g) => `
          <fieldset class="checkout__group">
            <legend>${g.group}</legend>
            <div class="checkout__fields">${g.fields.map(fieldHTML).join("")}</div>
          </fieldset>`).join("")}
          <fieldset class="checkout__group">
            <legend>Payment</legend>
            <p class="checkout__payment-note">Online payment is coming soon. For now, placing your order downloads a file with your order details and clears your cart. Send us that file and we’ll arrange payment and shipping with you.</p>
          </fieldset>
          <p class="checkout__error" data-form-error role="alert" hidden></p>
          <button class="btn checkout__submit" type="submit">Place order</button>
          <a class="order-summary__link" href="cart.html">&larr; Back to cart</a>
        </form>
        <aside class="order-summary">
          <h2 class="order-summary__title">Your order</h2>
          ${orderItemsHTML(cart.lines.map((l) => ({ qty: l.qty, name: l.product.name, total: l.lineTotal })))}
          ${summaryRows(cart)}
        </aside>
      </div>`;

    const form = root.querySelector("[data-checkout-form]");
    const formError = root.querySelector("[data-form-error]");
    const controls = Array.from(form.querySelectorAll("input, textarea"));

    controls.forEach((el) => {
      el.addEventListener("blur", () => { if (el.value) showError(el, fieldError(el)); });
      el.addEventListener("input", () => { if (el.getAttribute("aria-invalid") === "true") showError(el, fieldError(el)); });
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      let firstBad = null;
      controls.forEach((el) => {
        const msg = fieldError(el);
        showError(el, msg);
        if (msg && !firstBad) firstBad = el;
      });
      if (firstBad) { firstBad.focus(); return; }

      const v = (n) => form.elements[n].value.trim();
      const submit = form.querySelector(".checkout__submit");
      submit.disabled = true;
      formError.hidden = true;
      try {
        // Re-check stock and prices against the catalogue right before ordering.
        const fresh = await S().getCart();
        if (fresh.adjusted.length) {
          initCheckoutPage(root);
          return;
        }
        const order = await S().placeOrder(
          { fullName: v("fullName"), email: v("email"), phone: v("phone") },
          { line1: v("line1"), line2: v("line2"), city: v("city"), region: v("region"), postalCode: v("postalCode"), country: v("country"), notes: v("notes") }
        );
        root.innerHTML = confirmationHTML(order);
        root.querySelector("[data-redownload]").addEventListener("click", () => S().downloadJSON(order, order.orderId + ".json"));
        window.scrollTo({ top: 0, behavior: "smooth" });
      } catch (err) {
        formError.textContent = err.message || "Something went wrong. Please try again.";
        formError.hidden = false;
        submit.disabled = false;
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    const cartRoot = document.querySelector("[data-cart-page]");
    const checkoutRoot = document.querySelector("[data-checkout-page]");
    if (cartRoot) initCartPage(cartRoot);
    if (checkoutRoot) initCheckoutPage(checkoutRoot);
  });
})();
