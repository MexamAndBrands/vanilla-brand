# Supabase (database)

The shop's database lives in Supabase. This folder holds its design, not its data.

- `migrations/`: every change to the database's structure (tables, columns, access rules),
  one file per change, run in name order. Supabase records which ones have run.
- `config.jsonc`: settings for the Supabase command-line tool (local testing only).

## Changing the database

1. Add a new file, `migrations/YYYYMMDDHHMMSS_what_it_does.sql`, with a newer timestamp than
   the others.
2. Never edit a migration after it has run on the live database; add another one instead.
3. Push it. With the Supabase GitHub connection on, it runs when it reaches `main`.
   Without it, paste the new file into SQL Editor and run it.

Products, prices, stock and orders are data: change them in the admin page or the Table
Editor, not here. Secret keys never go in this folder.
