# Caching notes: when a cached value goes stale

A cache keeps a copy of a value so later reads can skip a slower lookup.
The copy helps only while it still matches the source it came from.

## Ways copies go stale

- **Time to live (TTL).** The cache trusts a copy for a set time, then asks
  the source again. Reads after a source change and before expiry can see
  old data, but the source is not asked on every read.
- **Explicit invalidation.** A write marks the old copy unusable or
  replaces it. Readers avoid stale copies only if every writer follows
  the same rule.
- **Version check.** Each stored copy carries the version it was read at.
  Before trusting the copy, a reader compares that version with the
  source's current version.

## Why a slow reply can undo a newer value

Invalidating the old copy doesn't cancel reads already on their way.
An older reply can arrive last and replace a newer price in the cache.

In our shop example, each price change increases the version number.
The cache holds version 1. Two workers fetch prices for the same item
at different times. One gets version 2 and the other gets version 3.
They share one cache entry, which stays in place during both updates.

Our proposed fix is to compare each reply's version with the cached
version and store the reply only if it's newer. We haven't specified
whether another worker can write between the comparison and the update.
