# The coordinator's prediction, written before any candidate compiler exists (2026-12-09)

- Gate: all five pass. Most at risk: K3 (a query vocabulary may slide into domain words) and K4 (arbitrary Python can hide work from the count).
- Criterion 1 (syntax): K3 best, then K2, K4, K1, K0. Haiku passes: K3 about 12 of 16, K2 about 10, K4 about 9, K1 about 7, K0 about 4.
- Criterion 2 (performance): K0 and K1 best (hand-placed instructions), K2 close, K3 and K4 worst (general readers where a direct read would do).
- Criterion 3 (use and scaling): experts pass 16 of 16 in K0, K1, K2 and K4; K3 passes 12 to 14 (T51, X1 and T58 do not fit a query vocabulary well).
  Scaling: only a candidate with chunks passes n above 24; I expect at most K4 and K3 to implement chunks, and reach n = 40 or 80, not 160.
- Criterion 5 (issues): K0, K1, K2, K4 at 13 of 13 by experts; K3 at 11 or 12.
- **Winner: K2**, with K3 second: K3 wins syntax, loses on what it cannot express.
- What would surprise me: K0's expert failing a task (the assembly being too long to get right), or K3 expressing all sixteen.
