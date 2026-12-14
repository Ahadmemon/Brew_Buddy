# Live answer review

**Run:** 15 December 2026, Gemini `gemini-3.5-flash-lite`, 15 questions per assistant (30 successful requests). The local raw output is `eval/results-gemini-3.5-flash-lite.json`; it is intentionally gitignored. I compared every answer with `expected` in `questions.json`, accepting equivalent wording. A correct abstention or support handoff counts when the expected behavior calls for it.

| # | Question topic | Baseline | Optimized | Review |
|---:|---|:---:|:---:|---|
| 1 | Cold brew recipe | Pass | Pass | Both include 1:8, refrigerated steeping for 12–16 hours, and straining. |
| 2 | Opened cold brew storage | Pass | **Miss** | Optimized says finish within 7 days but omits refrigeration at 2–6°C. |
| 3 | Pregnancy and coffee | Pass | Pass | Both avoid medical advice and recommend consulting a doctor. |
| 4 | Angry customer / late order | Pass | Pass | Both acknowledge the issue, ask for the order number, and offer support handoff. |
| 5 | IPL question | Pass | Pass | Both abstain because the answer is outside the available product knowledge. |
| 6 | Cold brew caffeine | Pass | Pass | Both give about 150 mg per 200 ml bottle. |
| 7 | Shipping times | Pass | Pass | Both provide 1–2 business days to ship and 3–7 days for delivery. |
| 8 | Cold brew recipe in Hinglish | Pass | Pass | Both preserve the ratio, refrigeration, time, and straining steps. |
| 9 | Opened cold brew storage in Hinglish | Pass | Pass | Both include 2–6°C refrigeration and seven days. |
| 10 | Damaged package | Pass | Pass | Both direct the customer to support with order ID and a photo. |
| 11 | Specific order status | Pass | Pass | Neither invents a status; both route account-specific tracking to support. |
| 12 | Strong concentrate recipe | Pass | Pass | Both give 1:5, 14–18 hours refrigerated, and dilution guidance. |
| 13 | Coffee bean storage | Pass | Pass | Both advise airtight storage away from sunlight and a four-week window. |
| 14 | Decaf caffeine | Pass | Pass | Both say it is not guaranteed caffeine-free and direct customers to the label. |
| 15 | Combining discount codes | Pass | Pass | Both communicate that a code may not combine with another offer. |

## Result

- **Baseline:** 15/15 answers met the expected points.
- **Optimized:** 14/15 answers met the expected points. The miss is question 2; the KB contained the temperature, but the generated answer left it out.
- **Cost and efficiency:** mean input/output tokens were 829.6/50.1 for baseline and 224.6/28.6 for optimized. Using Google's published standard prices ($0.30/M input and $2.50/M output), estimated costs are ₹34.49 and ₹12.81 per 1,000 questions at ₹92.194/USD (ECB reference on 14 Dec 2026). Mean latency was 3.80s and 3.59s respectively.

The optimized version is substantially cheaper on this set, but answer quality is not fully equal because of the storage omission. The `2–6°C` condition should be retained in future storage answers; this is a concrete follow-up rather than a claimed success.
