# Drill 1: answer and scoring

1. 5,000 ÷ 10 = 500 requests a second.
2. One guarded update takes a place only while some are left, such as
   `SET left = left - 1 WHERE film = 7 AND left > 0`. The database refuses the
   201st buyer.
3. Hold a place longer than the payment can take, or extend it. The second press
   carries the same payment ID, so the provider recognises the repeat.

## Scoring

One point for each part, with the reason stated. **Maximum 3.**

**Required:** the answer must name what refuses the 201st buyer. Without that,
the result is "try again", whatever the total.
