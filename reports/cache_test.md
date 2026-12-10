# P4 · Cache test

The standalone deterministic demo processed 100 requests for 20 distinct inputs. It observed 20 misses and 80 hits, an 80% hit rate. The request trace used fixture responses and therefore measures no provider savings.

The integrated regression test verified identical keys for identical requests, and different keys after each independent change to model, system prompt version, source text under the same ID, access scope or generation temperature. The key hashes a JSON representation of the model, system prompt, user question, ordered context and parameters. Context order is retained in the serialized list.

Any deployment should scope caches to authorized tenants and data access, expire entries using a defined TTL, and invalidate entries after source or policy updates. Evaluate access control on a cache hit as on a fresh response. Exclude sensitive data from request logs. The three proposed live benchmarking variants start uncached so that caching cannot explain differences in latency or cost.
