# Origin Vanilla shop: build checklist

Copied from the Claude Doc "Origin Vanilla shop: build checklist"
(https://claude.ai/artifact/Efafh1Ffc7AQK1FpngyuQY) on 2026-12-10. The doc is
the live copy; tick steps there and update this file when it changes.

The shop moves from GitHub Pages to a Cloudflare Worker, with Supabase for data
and sign-in and Stripe for payments. Phases run in the order below: hosting,
payments, admin, then customer accounts. Tick each step as it is done.

## Stack

| Need | Service | Cost |
| --- | --- | --- |
| Hosting, deploys from `main` | Cloudflare Workers (static assets) | Free |
| Server code (payments, webhooks) | The same Cloudflare Worker | Free up to 100k requests/day |
| Database, sign-in, access rules, images | Supabase | Free tier ($25/month Pro if outgrown) |
| Card, Apple Pay, Google Pay | Stripe Checkout | About 1.5% + 20p per UK card payment |
| UK postcode checks | postcodes.io | Free |
| Order emails | Stripe receipts, or Resend | Free tier |
| Own domain (optional) | Any registrar | About £10/year |
| Sign in with Apple (optional) | Apple Developer Program | £79/year |

A free Supabase project pauses after 7 days with no activity; a scheduled ping
or the Pro plan avoids that.

## Phase 0: Move hosting

Done when the site is live on Cloudflare Workers and every push to `main`
deploys it.

- [x] Create a free Cloudflare account
- [x] Create the MexamAndBrands GitHub organization and transfer the repo to it
- [x] Add `wrangler.jsonc` and `.assetsignore` to `main`
- [x] Workers & Pages → Create application → From Git repo → `MexamAndBrands/vanilla-brand`, Worker name `vanilla-brand`
- [x] Check every page and image loads on the `*.workers.dev` address
- [x] Check a branch push gets its own preview link
- [x] Install the Claude GitHub App on MexamAndBrands and start new sessions on the moved repo
- [ ] Optional: buy a domain and point it at the Worker
- [x] Switch prices and currency from USD to GBP in `data/products.json`
- [ ] Turn off GitHub Pages once the new site is confirmed

## Phase 1: Payments and orders

Done when a customer can pay by card, Apple Pay or Google Pay with a UK
address, and the paid order is saved in the database. Until Phase 3, orders are
managed in the Supabase and Stripe dashboards.

**Database**

- [ ] Create a Supabase project (London region)
- [ ] Create a `products` table and import `data/products.json` into it
- [ ] Create an `orders` table and an `order_items` table, following `data/orders.example.json`
- [ ] Add access rules: anyone can read products; only server code can write orders
- [ ] Rewrite `js/store.js` to read products from Supabase

**Payments**

- [ ] Create a Stripe account and complete business verification
- [ ] Write a function that creates a Stripe Checkout session from database prices, never browser prices
- [ ] Limit delivery addresses to the UK (GB) in Checkout
- [ ] Turn on Apple Pay and Google Pay in Stripe and verify the site's domain
- [ ] Point the checkout page's button at that function
- [ ] Write a webhook function that, on a successful payment, marks the order paid, saves the address and lowers stock
- [ ] Check stock again at payment time and refuse sold-out items
- [ ] Add success and cancel pages
- [ ] Decide shipping prices and add them to Checkout
- [ ] Send an order confirmation email

**Launch**

- [ ] Store Stripe and Supabase secret keys in Cloudflare settings, never in the repo
- [ ] Test the whole flow with Stripe test cards, including a failed payment
- [ ] Switch to live keys and place one real order

## Phase 2: Admin

Done when an admin can sign in, edit listings and move orders from approved to
sent to delivered, and nobody else can.

- [ ] Turn on email sign-in in Supabase (admin only for now)
- [ ] Add a `profiles` table with a `role` column (`customer` or `admin`)
- [ ] Add database rules so only admins can change products and orders
- [ ] Make your own account an admin
- [ ] Build an admin page that only shows for admins
- [ ] Products: add, edit and remove listings (name, description, price, stock)
- [ ] Products: upload images to Supabase Storage
- [ ] Orders: list new paid orders, newest first
- [ ] Orders: approve an order
- [ ] Orders: add a tracking number and courier, and mark as sent (`in_delivery`)
- [ ] Orders: mark as `delivered`
- [ ] Email the customer when an order is sent, with the tracking link
- [ ] Refund or cancel an order through Stripe
- [ ] Test that a non-admin account is refused by the database, not just hidden on the page

## Phase 3: Customer accounts

Done when customers can sign up, see their past orders and tracking, and find
their cart on any device.

**Sign-in**

- [ ] Turn on email sign-up for customers (magic link or password)
- [ ] Add Sign in with Google (Google Cloud OAuth client)
- [ ] Add Sign in with Apple (needs the Apple Developer Program)
- [ ] Add sign-in, sign-up and sign-out to the site header
- [ ] Add password reset and email confirmation

**Orders and tracking**

- [ ] Link each new order to the signed-in user
- [ ] Link past guest orders to an account by matching email
- [ ] Add rules so customers only see their own orders
- [ ] Build an account page with order history
- [ ] Show each order's status and its courier tracking link
- [ ] Save delivery addresses for faster checkout

**Cart**

- [ ] Create a `carts` table tied to the user
- [ ] Save the cart to the database for signed-in users
- [ ] Merge the browser cart into the saved cart on sign-in

**Account rules**

- [ ] Let customers delete their account and data (UK GDPR)

## Legal and business (alongside all phases)

These should be in place before the first live order. Figures are approximate;
check each on GOV.UK.

- [ ] Register as a food business with your local council (free, at least 28 days before trading)
- [ ] Pay the ICO data protection fee (about £40/year)
- [ ] Write a privacy policy and cookie notice
- [ ] Write terms of sale, including the 14-day right to cancel
- [ ] Write a returns and refunds policy
- [ ] Show business name and contact address on the site
- [ ] Check product labels meet UK food labelling rules
- [ ] Register as self-employed or a company with HMRC, and keep sales records
