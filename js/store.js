// Origin Vanilla — the shop's data layer.
//
// Every page talks to the "backend" only through window.OVStore. Today the
// backend is pretend: the catalogue is data/products.json and the cart lives
// in this browser's localStorage. When the real backend exists, rewrite the
// functions in this file to call its API; the pages should not need to change.
//
// See BACKEND.md for the plan and the TODO list.

(function () {
  const PRODUCTS_URL = "data/products.json";
  const CART_KEY = "ov-cart-v1";        // [{ id, qty }] — ids and amounts only, never prices
  const LAST_ORDER_KEY = "ov-last-order-v1";

  /* ---------------------------------------------------------------------
     Catalogue
     TODO(backend): GET /api/products
  --------------------------------------------------------------------- */
  let catalogPromise = null;

  function getCatalog() {
    if (!catalogPromise) {
      catalogPromise = fetch(PRODUCTS_URL, { cache: "no-cache" })
        .then((res) => {
          if (!res.ok) throw new Error("Could not load products (" + res.status + ")");
          return res.json();
        })
        .then((data) => ({
          currency: data.currency || "GBP",
          products: (data.products || []).map((p) => ({
            ...p,
            price: Number(p.price) || 0,
            stock: Math.max(0, Math.floor(Number(p.stock) || 0))
          }))
        }))
        .catch((err) => {
          catalogPromise = null; // allow a retry
          throw err;
        });
    }
    return catalogPromise;
  }

  async function getProducts() {
    return (await getCatalog()).products;
  }

  async function getProduct(id) {
    return (await getProducts()).find((p) => p.id === id) || null;
  }

  /* ---------------------------------------------------------------------
     Money
  --------------------------------------------------------------------- */
  const toCents = (n) => Math.round(Number(n) * 100);

  let currency = "GBP";
  getCatalog().then((c) => { currency = c.currency; }).catch(() => {});

  function formatPrice(amount) {
    return new Intl.NumberFormat("en-GB", { style: "currency", currency }).format(amount);
  }

  /* ---------------------------------------------------------------------
     Cart — stored in this browser so it is still there next visit.
     TODO(backend): keep the cart server-side, keyed by a session cookie.
  --------------------------------------------------------------------- */
  function readCart() {
    try {
      const raw = JSON.parse(localStorage.getItem(CART_KEY) || "[]");
      return Array.isArray(raw)
        ? raw.filter((l) => l && typeof l.id === "string" && l.qty > 0)
             .map((l) => ({ id: l.id, qty: Math.floor(l.qty) }))
        : [];
    } catch (e) {
      return [];
    }
  }

  function writeCart(lines, silent) {
    localStorage.setItem(CART_KEY, JSON.stringify(lines));
    if (silent) return;
    document.dispatchEvent(new CustomEvent("ov:cart-change", { detail: { lines } }));
  }

  function getCartCount() {
    return readCart().reduce((n, l) => n + l.qty, 0);
  }

  // Sets an item's amount, never past what is in stock. Returns the amount
  // actually set, so the caller can tell the shopper if it was capped.
  async function setQuantity(id, qty) {
    const product = await getProduct(id);
    const lines = readCart();
    const max = product ? product.stock : 0;
    const want = Math.max(0, Math.floor(Number(qty) || 0));
    const set = Math.min(want, max);
    const i = lines.findIndex((l) => l.id === id);
    if (set === 0) {
      if (i > -1) lines.splice(i, 1);
    } else if (i > -1) {
      lines[i].qty = set;
    } else {
      lines.push({ id, qty: set });
    }
    writeCart(lines);
    return set;
  }

  async function addToCart(id, qty = 1) {
    const current = (readCart().find((l) => l.id === id) || { qty: 0 }).qty;
    const set = await setQuantity(id, current + qty);
    return { added: set - current, quantity: set };
  }

  function removeFromCart(id) {
    writeCart(readCart().filter((l) => l.id !== id));
  }

  function clearCart() {
    writeCart([]);
  }

  // The cart joined with the catalogue. Lines for products that no longer
  // exist are dropped, and amounts above the current stock are lowered;
  // `adjusted` lists what changed so the page can say so.
  async function getCart() {
    const products = await getProducts();
    const adjusted = [];
    const lines = [];
    readCart().forEach((l) => {
      const p = products.find((x) => x.id === l.id);
      if (!p) { adjusted.push({ id: l.id, reason: "unavailable" }); return; }
      if (p.stock === 0) { adjusted.push({ id: l.id, name: p.name, reason: "sold-out" }); return; }
      let qty = l.qty;
      if (qty > p.stock) { adjusted.push({ id: l.id, name: p.name, reason: "limited", qty: p.stock }); qty = p.stock; }
      lines.push({ product: p, qty, lineTotal: (toCents(p.price) * qty) / 100 });
    });
    // Saved silently: the caller is already rendering this result.
    if (adjusted.length) writeCart(lines.map((l) => ({ id: l.product.id, qty: l.qty })), true);
    const subtotal = lines.reduce((c, l) => c + toCents(l.product.price) * l.qty, 0) / 100;
    return { lines, subtotal, count: lines.reduce((n, l) => n + l.qty, 0), currency: (await getCatalog()).currency, adjusted };
  }

  /* ---------------------------------------------------------------------
     Orders
     TODO(backend): POST /api/orders after the payment is processed. The
     server stores the order with status "pending", lowers stock, and the
     seller later flags it "in_delivery" and then "delivered".
     For now the order is downloaded as a JSON file and the cart is cleared.
  --------------------------------------------------------------------- */
  function makeOrderId(date) {
    const d = date.toISOString().slice(0, 10).replace(/-/g, "");
    const rand = Math.random().toString(36).slice(2, 6).toUpperCase();
    return "OV-" + d + "-" + rand;
  }

  async function placeOrder(customer, address) {
    const cart = await getCart();
    if (!cart.lines.length) throw new Error("Your cart is empty.");
    const now = new Date();
    const order = {
      orderId: makeOrderId(now),
      createdAt: now.toISOString(),
      status: "pending",
      payment: { status: "not_taken", note: "Payments are not set up yet." },
      customer,
      shippingAddress: address,
      items: cart.lines.map((l) => ({
        productId: l.product.id,
        name: l.product.name,
        unitPrice: l.product.price,
        quantity: l.qty,
        lineTotal: l.lineTotal
      })),
      currency: cart.currency,
      subtotal: cart.subtotal,
      shipping: null,
      shippingNote: "Shipping to be calculated",
      total: null
    };

    downloadJSON(order, order.orderId + ".json");
    try { localStorage.setItem(LAST_ORDER_KEY, JSON.stringify(order)); } catch (e) {}
    clearCart();
    return order;
  }

  function getLastOrder() {
    try { return JSON.parse(localStorage.getItem(LAST_ORDER_KEY) || "null"); } catch (e) { return null; }
  }

  function downloadJSON(data, filename) {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  // Keep other open tabs in step.
  window.addEventListener("storage", (e) => {
    if (e.key === CART_KEY) {
      document.dispatchEvent(new CustomEvent("ov:cart-change", { detail: { lines: readCart() } }));
    }
  });

  window.OVStore = {
    getProducts,
    getProduct,
    formatPrice,
    getCart,
    getCartCount,
    getCartLines: readCart,
    addToCart,
    setQuantity,
    removeFromCart,
    clearCart,
    placeOrder,
    getLastOrder,
    downloadJSON
  };
})();
