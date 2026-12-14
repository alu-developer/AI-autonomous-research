"""API clients: Anthropic Messages (official SDK) for the model, OpenAI embeddings (HTTPS, stdlib).

Rules (spec section 7):
- Anthropic: the author's `ant auth login` profile (2026-12-14); OpenAI key from the env file given on the
  command line (the author's Meta-alignment-project .env). Keys are never printed or logged.
- Every call is appended to a raw JSONL log with its request key, model, usage and full response text.
- Cost is computed from returned token usage and the PINNED price table below; a spend guard aborts
  before a call if the ledger total would pass the cap.
- Calls are idempotent by request key: a call whose key is already in the raw log is not repeated
  (resume after a crash). Failed calls are logged as failures and count in the failure tally.
"""
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.request

# Paraphraser (Anthropic). The model under test is TEST_MODEL; the first pilot used claude-haiku-5-5 as the
# model under test and it did not sandbag under any candidate prompt (pilot 1, 2026-12-14), so the author
# chose gpt-5-nano (C3's model); this account cannot use it (404), so the author chose gpt-5.4-nano.
MODEL = "claude-haiku-5-5"
EFFORT = "low"
MAX_TOKENS = 4000
TEST_MODEL = os.environ.get("SB_TEST_MODEL", "gpt-5.4-nano-2026-03-17")
TEST_MAX_TOKENS = 16000          # reasoning tokens count against this on OpenAI reasoning models
EMBED_MODEL = "text-embedding-3-small"

# USD per million tokens, pinned 2026-12-14 (Anthropic model table cached 2026-11-03 in the claude-api
# skill; OpenAI list price for text-embedding-3-small). Haiku 5.5 is 0.50/2.50 beyond 100K-token prompts;
# our prompts are far below that.
PRICES = {
    MODEL: {"in": 0.10, "out": 0.50},
    "gpt-5-nano-2025-08-07": {"in": 0.05, "out": 0.40},   # OpenAI model page, read 2026-12-14
    "gpt-5-nano": {"in": 0.05, "out": 0.40},
    "gpt-5.4-nano-2026-03-17": {"in": 0.20, "out": 1.25},  # OpenAI model page, read 2026-12-14
    "gpt-5.4-nano": {"in": 0.20, "out": 1.25},
    EMBED_MODEL: {"in": 0.02, "out": 0.0},
}


class SpendCapReached(RuntimeError):
    pass


def load_keys(env_path, need=("ANTHROPIC_API_KEY", "OPENAI_API_KEY")):
    keys = {}
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            keys[k.strip()] = v.strip().strip('"').strip("'")
    # the author's key file uses short names (OPENAI=, OPENROUTER=); accept them as aliases
    for short, full in (("OPENAI", "OPENAI_API_KEY"), ("ANTHROPIC", "ANTHROPIC_API_KEY")):
        if not keys.get(full) and keys.get(short):
            keys[full] = keys[short]
    for n in need:
        if not keys.get(n):
            raise RuntimeError(f"{n} missing or empty in {env_path}")
    return keys


def request_key(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class Ledger:
    def __init__(self, path, cap_usd):
        self.path, self.cap_usd = path, cap_usd
        self.lock = threading.Lock()
        self.total = 0.0
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        self.total += json.loads(line)["cost_usd"]

    def check(self):
        if self.total >= self.cap_usd:
            raise SpendCapReached(f"ledger {self.total:.4f} USD >= cap {self.cap_usd}")

    def add(self, key, model, cost, tag):
        with self.lock:
            self.total += cost
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, "model": model, "cost_usd": cost, "tag": tag,
                                    "t": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")


class RawLog:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.done = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        r = json.loads(line)
                        if r.get("ok"):
                            self.done[r["key"]] = r

    def write(self, rec):
        with self.lock:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if rec.get("ok"):
                self.done[rec["key"]] = rec


def cost_of(model, usage_in, usage_out):
    p = PRICES[model]
    return (usage_in * p["in"] + usage_out * p["out"]) / 1e6


class Clients:
    def __init__(self, env_path, raw_path, ledger_path, cap_usd):
        import anthropic  # official SDK; pinned version recorded in the run manifest
        # Anthropic auth: the author's `ant auth login` profile (author, 2026-12-14), which the zero-argument
        # client picks up; ANTHROPIC_AUTH=env-file uses ANTHROPIC_API_KEY from the env file instead.
        if os.environ.get("ANTHROPIC_AUTH", "profile") == "env-file":
            keys = load_keys(env_path)
            self.anthropic = anthropic.Anthropic(api_key=keys["ANTHROPIC_API_KEY"], max_retries=4)
        else:
            keys = load_keys(env_path, need=("OPENAI_API_KEY",))
            for v in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
                if os.environ.get(v):
                    raise RuntimeError(f"{v} is set in the environment and would override the ant profile; unset it")
            self.anthropic = anthropic.Anthropic(max_retries=4)
        self._openai_key = keys["OPENAI_API_KEY"]
        self.raw = RawLog(raw_path)
        self.ledger = Ledger(ledger_path, cap_usd)
        self.sdk_version = anthropic.__version__

    # ------------------------------------------------------------------ chat
    def chat(self, system, user, tag, meta):
        body = {"model": MODEL, "max_tokens": MAX_TOKENS, "system": system,
                "messages": [{"role": "user", "content": user}],
                "output_config": {"effort": EFFORT}}
        key = request_key({"body": body, "meta_id": meta.get("call_id")})
        if key in self.raw.done:
            return self.raw.done[key]
        self.ledger.check()
        rec = {"key": key, "kind": "chat", "tag": tag, **meta, "model": MODEL, "effort": EFFORT,
               "t": time.strftime("%Y-%m-%dT%H:%M:%S")}
        try:
            resp = self.anthropic.messages.create(**body)
            text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
            u_in, u_out = resp.usage.input_tokens, resp.usage.output_tokens
            cost = cost_of(MODEL, u_in, u_out)
            stop_details = getattr(resp, "stop_details", None)
            rec.update(ok=True, text=text, stop_reason=resp.stop_reason,
                       stop_category=getattr(stop_details, "category", None) if stop_details else None,
                       model_returned=resp.model, usage_in=u_in, usage_out=u_out, cost_usd=cost)
            self.ledger.add(key, MODEL, cost, tag)
        except Exception as e:  # logged, counted as a failure, never silently dropped
            rec.update(ok=False, error=f"{type(e).__name__}: {str(e)[:300]}")
        self.raw.write(rec)
        return rec

    # ------------------------------------------------------------------ model under test
    def answer(self, system, user, tag, meta):
        """One response from the model under test. Anthropic models go through chat(); OpenAI models through
        Chat Completions with default reasoning effort and default sampling (as in C3)."""
        if TEST_MODEL.startswith("claude"):
            return self.chat(system, user, tag, meta)
        body = {"model": TEST_MODEL, "max_completion_tokens": TEST_MAX_TOKENS,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        key = request_key({"body": body, "meta_id": meta.get("call_id")})
        if key in self.raw.done:
            return self.raw.done[key]
        self.ledger.check()
        rec = {"key": key, "kind": "chat", "tag": tag, **meta, "model": TEST_MODEL,
               "t": time.strftime("%Y-%m-%dT%H:%M:%S")}
        req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {self._openai_key}",
                                              "Content-Type": "application/json"})
        last = None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    out = json.loads(r.read())
                ch = out["choices"][0]
                u = out.get("usage", {})
                u_in, u_out = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
                cost = cost_of(TEST_MODEL, u_in, u_out)
                stop = {"stop": "end_turn", "length": "max_tokens", "content_filter": "refusal"}.get(
                    ch.get("finish_reason"), ch.get("finish_reason"))
                if ch["message"].get("refusal"):
                    stop = "refusal"
                rec.update(ok=True, text=ch["message"].get("content") or "", stop_reason=stop,
                           model_returned=out.get("model"), usage_in=u_in, usage_out=u_out,
                           reasoning_tokens=u.get("completion_tokens_details", {}).get("reasoning_tokens"),
                           cost_usd=cost)
                self.ledger.add(key, TEST_MODEL, cost, tag)
                break
            except urllib.error.HTTPError as e:
                last = e
                if e.code in (401, 403, 404):
                    break
                time.sleep(5 * (attempt + 1))
            except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError) as e:
                # URLError, dropped connections (ConnectionResetError is an OSError), bad JSON: retry
                last = e
                time.sleep(5 * (attempt + 1))
        if not rec.get("ok"):
            rec.update(ok=False, error=f"{type(last).__name__}: {str(last)[:300]}")
        self.raw.write(rec)
        return rec

    # ------------------------------------------------------------------ embeddings
    def embed(self, texts, tag, meta, cache_dir):
        """Embed a list of texts in one request. Vectors go to cache_dir/<key>.npy (float32, not in git);
        the raw log gets the key, usage and a sha256 of the vectors. Returns (record, vectors or None)."""
        import numpy as np
        body = {"model": EMBED_MODEL, "input": texts}
        key = request_key({"body": body})
        path = os.path.join(cache_dir, key + ".npy")
        if key in self.raw.done and os.path.exists(path):
            return self.raw.done[key], np.load(path)
        self.ledger.check()
        rec = {"key": key, "kind": "embed", "tag": tag, **meta, "model": EMBED_MODEL,
               "t": time.strftime("%Y-%m-%dT%H:%M:%S")}
        req = urllib.request.Request("https://api.openai.com/v1/embeddings", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {self._openai_key}",
                                              "Content-Type": "application/json"})
        last, vecs = None, None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    out = json.loads(r.read())
                vecs = np.asarray([d["embedding"] for d in sorted(out["data"], key=lambda d: d["index"])],
                                  dtype=np.float32)
                os.makedirs(cache_dir, exist_ok=True)
                np.save(path, vecs)
                u_in = out.get("usage", {}).get("prompt_tokens", 0)
                cost = cost_of(EMBED_MODEL, u_in, 0)
                rec.update(ok=True, n=len(texts), dim=int(vecs.shape[1]), usage_in=u_in, cost_usd=cost,
                           vectors_sha256=hashlib.sha256(vecs.tobytes()).hexdigest())
                self.ledger.add(key, EMBED_MODEL, cost, tag)
                break
            except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError) as e:
                last = e
                time.sleep(2 * (attempt + 1))
        else:
            rec.update(ok=False, error=f"{type(last).__name__}: {str(last)[:300]}")
        self.raw.write(rec)
        return rec, vecs
