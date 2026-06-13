# Architecture — Proof of Humanity Oracle

## Single TreeMap Pattern

GenLayer only supports one `TreeMap` initialization per contract. All state uses prefixed string keys:

```
"admin"           → owner address
"score:{addr}"    → score as string integer
"status:{addr}"   → Human | Unknown | Sybil_Risk
"reasoning:{addr}"→ AI reasoning text
"timestamp:{addr}"→ caller address at time of evaluation
```

## Two Execution Paths

### Path 1 — ZK Fails (deterministic, no LLM)
```python
if not zk_proof_valid:
    state["score:addr"]     = "0"
    state["status:addr"]    = "Sybil_Risk"
    state["reasoning:addr"] = "Failed ZK attestation."
    return "Evaluation failed: Invalid cryptographic proof."
```
No LLM call. No consensus required. Instant deterministic rejection.

### Path 2 — ZK Passes (AI consensus)
```python
def run_ai_evaluation() -> typing.Any:
    raw = gl.nondet.exec_prompt(full_prompt).replace("```json","").replace("```","")
    return json.loads(raw)   # returns parsed dict

ai_analysis = gl.eq_principle.strict_eq(run_ai_evaluation)
```
All 5 validator nodes independently run the LLM and must return identical JSON before state is committed.

## Type Constraints

| Context | Allowed | Not Allowed |
|---|---|---|
| Class-level annotations | `TreeMap[K,V]`, `u256`, `str`, `bool` | `int`, `float`, `dict`, `Address` |
| Method parameters | `str`, `u256`, `bool` | `float`, `dict`, `Address` |
| Write returns | `typing.Any` | Specific types |
| View returns | `str`, `u256`, `bool` | `dict`, `list` |

`Address` stored/compared as `str` via `str(gl.message.sender_address)`.

## Scoring Logic

```
score ≥ 80  → Human
score 50-79 → Unknown
score < 50  → Sybil_Risk

score ≥ 70  → Low risk
score 40-69 → Medium risk
score < 40  → High risk
```

All score thresholds are applied deterministically after consensus — the LLM only produces the raw score, the contract applies the rules.
