# Origin Vanilla shop: build checklist

Copied from the Claude Doc "Origin Vanilla shop: build checklist"
(https://claude.ai/artifact/Efafh1Ffc7AQK1FpngyuQY) on 2026-12-10, last synced 2026-12-11. The doc is
the live copy; tick steps there and update this file when it changes.

The shop runs on a Cloudflare Worker, with Supabase for data and sign-in and
Stripe for payments. After hosting (Phase 0), six steps run in this order:
database design, database setup, connect the website, sign-in and accounts,
admin page, then payments. The outside tasks under Start now run alongside all
of them. Tick each step as it is done.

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
- [x] Turn off GitHub Pages once the new site is confirmed

## Step 1: Database design

Done when the design is approved: every table, its columns, and who can see or
change what. It is planned around how admins will manage the shop, so later
steps add tables rather than change them.

- [ ] Write the design: users and roles (one sign-in for guests, customers and admins), categories, products, images, orders, order items and order history
- [ ] Store prices in pence (1799 = £17.99), as Stripe does
- [ ] Approve the design

## Step 2: Database setup

Done when the approved design runs on the Supabase project and the shop's
products and categories are in it.

- [ ] Create a Supabase organization and project (London region)
- [ ] Write the design as the first migration in `supabase/migrations/` and test it
- [ ] Connect the repo in Supabase (Deploy to production on, Automatic branching off), or paste the migration into SQL Editor
- [ ] Check the products and categories show in Table Editor
- [ ] Create a Storage bucket for product images and upload the current ones

## Step 3: Connect the website

Done when the shop shows products and categories from Supabase, and a price
changed in Supabase changes on the site.

- [ ] Add the Supabase project URL and publishable key to the site
- [ ] Rewrite `js/store.js` to read products from Supabase
- [ ] Build the category filters from the categories table, icons included
- [ ] Check every page works with the database
- [ ] Remove `data/products.json` once nothing uses it

## Step 4: Sign-in and accounts

Done when every visitor has a user ID, anyone can sign up and sign in, and the
database knows who is an admin. Order pages are tested with fake orders until
Step 6.

**Sign-in**

- [ ] Turn on anonymous sign-in, so each guest gets a user ID on their first visit
- [ ] Turn on bot protection (CAPTCHA) and rate limits
- [ ] Turn on email sign-up and sign-in (magic link or password)
- [ ] Add Sign in with Google (Google Cloud OAuth client)
- [ ] Add Sign in with Apple (needs the Apple Developer Program)
- [ ] Add password reset and email confirmation
- [ ] Add sign-in, sign-up and sign-out to the site header

**Accounts**

- [ ] Keep a guest's cart and orders when they sign up (same user ID)
- [ ] Save the cart to the database
- [ ] Build an account page: name, email and saved delivery addresses
- [ ] Show order history with each order's status and tracking link
- [ ] Add rules so customers only see their own orders
- [ ] Make your own account an admin
- [ ] Let customers delete their account and data (UK GDPR)

## Step 5: Admin page

Done when an admin can edit the catalogue and move orders from paid to
delivered, and the database refuses anyone else.

- [ ] Build an admin page that only admins can open
- [ ] Products: add, edit, hide and remove listings (name, description, price, stock, category)
- [ ] Products: upload images to Supabase Storage
- [ ] Categories: add, edit, reorder and hide, each with its own icon
- [ ] Orders: list paid orders, newest first
- [ ] Orders: approve, add courier and tracking number, mark as sent, mark as delivered
- [ ] Orders: show each order's history of status changes
- [ ] Email the customer when an order is sent, with the tracking link
- [ ] Test that a non-admin is refused by the database, not just hidden on the page

## Step 6: Payments

Done when a customer can pay by card, Apple Pay or Google Pay with a UK
address, and the paid order appears in the admin page and in their account.

- [ ] Write a Worker function that creates a Stripe Checkout session from database prices, never browser prices
- [ ] Limit delivery addresses to the UK (GB) in Checkout
- [ ] Turn on Apple Pay and Google Pay in Stripe and verify the site's domain
- [ ] Decide shipping prices and add them to Checkout
- [ ] Point the checkout page's button at that function
- [ ] Write a webhook that, on payment, saves the order to the user's ID, records it in the order history and lowers stock
- [ ] Check stock again at payment time and refuse sold-out items
- [ ] Add success and cancel pages
- [ ] Send an order confirmation email
- [ ] Refund or cancel an order from the admin page through Stripe
- [ ] Store Stripe and Supabase secret keys in Cloudflare settings, never in the repo
- [ ] Test the whole flow with Stripe test cards, including a failed payment
- [ ] Switch to live keys and place one real order

## Start now (alongside all steps)

These take days or weeks and need no code; all should be done before the first
live order. Figures are approximate; check each on GOV.UK.

- [ ] Create a Stripe account and complete business verification
- [ ] Register as a food business with your local council (free, at least 28 days before trading)
- [ ] Pay the ICO data protection fee (about £40/year)
- [ ] Write a privacy policy and cookie notice
- [ ] Write terms of sale, including the 14-day right to cancel
- [ ] Write a returns and refunds policy
- [ ] Show business name and contact address on the site
- [ ] Check product labels meet UK food labelling rules
- [ ] Register as self-employed or a company with HMRC, and keep sales records
