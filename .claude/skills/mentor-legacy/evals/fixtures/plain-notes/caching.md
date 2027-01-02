# Caching

We keep product pages in memory for 60 seconds. This cut database reads a lot.
When a price changes, some customers still see the old price until the 60 seconds
are over. At checkout we read the price from the database.
