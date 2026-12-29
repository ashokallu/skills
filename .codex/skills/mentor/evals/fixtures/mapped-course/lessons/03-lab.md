# Lab: keep a counter when its container is replaced

Allow about 15 minutes. Use a disposable Docker setup, or follow it on paper.

The `counter` program writes to `/data/counter.txt`. The configuration below is
**wrong on purpose**. Find out why before you change it.

```yaml
services:
  counter:
    image: example/counter:1
    volumes:
      - counter-data:/var/lib/data
volumes:
  counter-data: {}
```

1. Start it, add 1, and read the counter. It says 1.
2. Replace the container and read the counter. It says 0.
3. Find the cause. Then make the change yourself.

**Check:** add 1, replace the container and read again. The counter must say 1.

**Cleanup:** `docker compose down -v` also deletes the volume and its data.
