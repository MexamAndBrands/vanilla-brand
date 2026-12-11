-- Origin Vanilla shop: first database migration (initial setup).
--
-- Runs once on a new project: either automatically through the Supabase
-- GitHub connection, or by pasting it into SQL Editor -> New query -> Run.
-- Never both, and never edit this file after it has run: put later changes
-- in a new file in supabase/migrations/ with a newer timestamp.
--
-- Creates:
--   products     the catalogue (copied from data/products.json below)
--   orders       one row per order
--   order_items  the products in each order
-- Access rules (Row Level Security):
--   anyone can read products; nobody can read or write orders from the
--   browser. Only server code using the secret service_role key can.

-- ---------------------------------------------------------------- products
create table public.products (
  id          text primary key,                 -- e.g. pod-01
  category    text not null check (category in ('pods', 'extract', 'paste')),
  name        text not null,
  description text not null default '',
  price       numeric(10,2) not null check (price >= 0),   -- in GBP
  stock       integer not null default 0 check (stock >= 0),
  rating      smallint check (rating between 0 and 5),     -- placeholder until real reviews
  sold        text,                                        -- placeholder, shown as written
  image       text,                                        -- path on the site for now
  sort_order  integer not null default 0,
  active      boolean not null default true,              -- false hides it from the shop
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

insert into public.products (id, category, name, description, price, stock, rating, sold, image, sort_order) values
  ('pod-01', 'pods', 'Mexican Vanilla Beans — Glass Tube (3 beans)', 'Three plump whole vanilla beans in a luxury glass tube.', 17.99, 25, 5, '1,240', 'images/product-images/labelled/pod-01.webp', 1),
  ('pod-02', 'pods', 'Mexican Vanilla Beans — Aluminum Sleeve (3 beans)', 'Three whole vanilla beans in a sealed aluminum sleeve.', 15.99, 25, 5, '860', 'images/product-images/labelled/pod-02.webp', 2),
  ('extract-01', 'extract', 'Mexican Vanilla Extract — Amber Glass (100 ml)', 'Pure extract in an amber glass bottle with aluminum cap.', 11.99, 25, 5, '2,130', 'images/product-images/labelled/extract-01.webp', 3),
  ('extract-02', 'extract', 'Mexican Vanilla Extract — Amber Bottle (100 ml)', 'Pure extract in a lightweight amber bottle.', 9.99, 25, 5, '1,580', 'images/product-images/labelled/extract-02.webp', 4),
  ('paste-01', 'paste', 'Mexican Vanilla Paste — Amber Glass Jar (100 ml)', 'Thick paste packed with real vanilla seeds, in amber glass.', 12.99, 25, 5, '970', 'images/product-images/labelled/paste-01.webp', 5),
  ('paste-02', 'paste', 'Mexican Vanilla Paste — Squeeze Tube (100 ml)', 'Our seed-rich paste in an easy squeeze tube.', 10.99, 25, 5, '640', 'images/product-images/labelled/paste-02.webp', 6);

-- ------------------------------------------------------------------ orders
create table public.orders (
  id                 text primary key,            -- e.g. OV-20261209-K4ZQ
  created_at         timestamptz not null default now(),
  status             text not null default 'pending'
                     check (status in ('pending', 'paid', 'approved', 'in_delivery', 'delivered', 'cancelled', 'refunded')),
  stripe_session_id  text unique,
  stripe_payment_id  text,
  customer_name      text,
  customer_email     text,
  customer_phone     text,
  address_line1      text,
  address_line2      text,
  address_city       text,
  address_region     text,
  address_postcode   text,
  address_country    text default 'GB',
  delivery_notes     text,
  currency           text not null default 'GBP',
  subtotal           numeric(10,2) not null default 0,
  shipping           numeric(10,2),
  total              numeric(10,2),
  courier            text,
  tracking_number    text,
  sent_at            timestamptz,
  delivered_at       timestamptz
);

create table public.order_items (
  id          bigint generated always as identity primary key,
  order_id    text not null references public.orders(id) on delete cascade,
  product_id  text references public.products(id) on delete set null,
  name        text not null,                      -- product name at the time of the order
  unit_price  numeric(10,2) not null,
  quantity    integer not null check (quantity > 0),
  line_total  numeric(10,2) not null
);

create index order_items_order_id_idx on public.order_items(order_id);
create index orders_created_at_idx on public.orders(created_at desc);

-- ------------------------------------------------------------ access rules
alter table public.products    enable row level security;
alter table public.orders      enable row level security;
alter table public.order_items enable row level security;

-- Anyone (signed in or not) can read products that are for sale.
create policy "Anyone can read active products"
  on public.products for select
  to anon, authenticated
  using (active);

-- Let the website's public key reach the products table at all (needed if
-- "Grant API access to new tables automatically" was left off).
grant select on public.products to anon, authenticated;

-- orders and order_items get no policies on purpose: the browser can't read
-- or write them at all. The Cloudflare Worker uses the service_role key,
-- which skips these rules, to save paid orders.
