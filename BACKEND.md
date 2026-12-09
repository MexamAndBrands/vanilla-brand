# Shop backend: where it stands and what comes next

The site is static (GitHub Pages), so the "backend" is pretend for now.
Every page reaches the shop's data only through `js/store.js`
(`window.OVStore`). When a real backend exists, rewrite the functions in that
one file to call its API; the pages should not need to change.

## What works today

| Piece | Now (static) | Later (real backend) |
| --- | --- | --- |
| Product listings, prices, stock | `data/products.json`, edited by hand and pushed | Database, edited from the seller page |
| Cart | Saved in the shopper's browser (localStorage), so it is still there when they come back. Amounts can't go past `stock`. | Kept on the server, tied to a session cookie |
| Checkout | Contact and delivery address form. Placing the order downloads `OV-YYYYMMDD-XXXX.json` with the products, amounts and address, then clears the cart. No payment is taken. | Payment, then the order is saved with status `pending` |
| Orders | `data/orders.example.json` shows the shape of a stored order | Orders table; seller sets `in_delivery`, then `delivered` |

### Editing products

Open `data/products.json`. Each product has:

- `id`: unique and never changed (carts and orders refer to it)
- `category`: `pods`, `extract` or `paste` (the filter buttons come from `js/data/categories.data.js`)
- `name`, `description`, `image`
- `price`: a number, per unit, in the file's `currency`
- `stock`: how many are left. `0` shows **Sold out**; 5 or fewer shows **Only N left**.
- `rating`, `sold`: placeholders until there are real reviews and orders

Note: on a static site, stock does not go down when someone checks out. Each
visitor reads the same file, so lower `stock` by hand after you send an order.

`fetch()` can't read JSON from a page opened as a `file://`, so to try the shop
locally run a small server from the repository folder, such as
`python3 -m http.server`, and open http://localhost:8000.

## TODO

### Backend
- [ ] API: `GET /api/products`, cart endpoints, `POST /api/orders`
- [ ] Keep the cart on the server, tied to a cookie, instead of localStorage
- [ ] Take payment at checkout. Save the order only once the payment is processed.
- [ ] Lower stock when an order is paid. Check stock again at payment time.
- [ ] Order status: `pending` → `in_delivery` → `delivered`, set by hand by the seller
- [ ] Shipping cost (shown as "Calculated later" for now)
- [ ] Order confirmation email to the customer

### Seller (admin) page
- [ ] The seller interface can simply be a page on this site that only certain
      accounts can open. It would let the seller:
  - add, edit and remove product listings (name, description, images, price, stock)
  - see orders and flag them `in_delivery` and then `delivered`
- [ ] This needs user accounts: sign-in, plus a role (such as `admin`) that the
      backend checks on every seller request. The page itself only hides the
      controls; the backend must enforce access.
