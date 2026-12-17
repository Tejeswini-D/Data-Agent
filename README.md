## Evaluation

20 questions on a 12-row sample dataset, first attempt only (no retries).

| Version | Change | Score |
|---|---|---|
| v1 | Column names only | 17/20 |
| v2 | Added sample rows, text values and missing-value  rule | 19/20


### What failed in v1
- Average revenue per unit for Bags: answered CANNOT
- Books' share of revenue: returned 0
- West region in March: returned 0 for a blank value

### what failed in v2
- The average revenue for a specific region were recorded wrong hence, incorrect answer.

### Limitations
- Small dataset and question set
- The prompt was tuned on these same questions