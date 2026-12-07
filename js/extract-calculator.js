// Homemade extract page: works out how many beans a chosen amount of
// alcohol needs (about 10 g of beans per 100 ml; a bean weighs roughly 3–4 g).
(function () {
  const root = document.querySelector("[data-extract-calc]");
  if (!root) return;
  const options = Array.from(root.querySelectorAll(".calc__option"));
  const grams = root.querySelector("[data-calc-grams]");
  const beans = root.querySelector("[data-calc-beans]");

  function show(ml) {
    const g = ml / 10;
    const low = Math.max(1, Math.floor(g / 4));
    const high = Math.max(low, Math.ceil(g / 3.3));
    grams.textContent = `${g} g`;
    beans.textContent = low === high
      ? `of beans, about ${low} beans`
      : `of beans, about ${low}–${high} beans`;
    options.forEach((o) => {
      const on = Number(o.dataset.ml) === ml;
      o.classList.toggle("is-active", on);
      o.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  options.forEach((o) => o.addEventListener("click", () => show(Number(o.dataset.ml))));
})();
