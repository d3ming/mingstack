# Cost

External Decisions calls send the input to the provider and can incur charges.

## List price (read 2026-12-14; Gemini rows re-read 2026-12-15)

| Provider | Input | Output |
| --- | --- | --- |
| Gemini `gemini-decision-2` | $0.10 per 1M tokens (paid tier; a free tier exists) | 0 output tokens, "Not applicable" per [pricing](https://aistudio.google.com/docs/pricing) |
| Gemini `gemini-decision-1` | $0.10 per 1M tokens (paid tier; a free tier exists) | 0 output tokens, "Not applicable" per [pricing](https://aistudio.google.com/docs/pricing) |
| OpenAI `gpt-6-luna` | $0.10 per 1M tokens uncached | Not charged, per the [guide](https://developers.openai.com/api/docs/guides/decisions) |

Both Gemini rows: no context caching or Batch API; a request bills its shared
input once whatever the number of questions, and each question adds its own
instruction tokens. `scripts/decision-api` prices a model only when it is in
its `USD_PER_MILLION_INPUT` table; a newly discovered model logs `cost_usd: null`
until it is added, so add the row when a new model appears.

Other OpenAI terms from the guide and [pricing page](https://developers.openai.com/api/docs/pricing):
cache reads and writes bill at the `gpt-6-luna` caching rates, and regional
processing and long inputs (over 272K tokens) cost more. That page's standard
text table lists output for `gpt-6-luna` at $0.50, with no Decisions row; the
Decisions guide says output is not charged, and answers report 0 output tokens.
Use the returned `usage`, and separate estimates from invoices.

OpenAI's short-context caching rates for `gpt-6-luna`, per 1M tokens (pricing
page, read 2026-12-14): cached input $0.01, cache write $0.125 (30-minute) or
$0.25 (12-hour). `usage.input_tokens` already includes cached reads and cache
writes (`input_tokens_details.cached_tokens`, `cache_write_tokens`). By default
Decisions caches the shared `input` once it reaches 1,024 tokens, and the
response does not say which write duration applied, so `decision-api` logs such
a call with low and high bounds instead of one cost.

## Estimate before a batch

Count the tokens in each full request, including question definitions. Multiply
by the calls per provider and its applicable rates. Cap spend before sending
and compare estimates with metered usage on a small pilot.

Synthetic example: 1,000 requests × 2,000 input tokens = 2M tokens.
At $0.10 per million uncached input tokens, that's $0.20 per provider,
excluding cache charges or other surcharges.
