# 🧬 Proof of Humanity Oracle

> A GenLayer Intelligent Contract that uses multi-node AI consensus to determine whether a blockchain wallet belongs to a real human or an automated bot — no centralized authority, no hardcoded rules.

[![GenLayer Studio](https://img.shields.io/badge/GenLayer_Studio-Open_Contract-c084fc?style=for-the-badge&logoColor=white)](https://studio.genlayer.com/?import-contract=0xbCD8b37A8118df0eEed34012E8455b16C1e020ad)
[![Live App](https://img.shields.io/badge/Live_App-genpoh.lovable.app-6366f1?style=for-the-badge&logo=vercel&logoColor=white)](https://genpoh.lovable.app/)
[![Network](https://img.shields.io/badge/Network-GenLayer_Studionet-00d4ff?style=for-the-badge)](https://studio.genlayer.com)
[![License](https://img.shields.io/badge/License-MIT-34d399?style=for-the-badge)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Live Deployment](#-live-deployment)
- [How It Works](#-how-it-works)
- [Contract Architecture](#-contract-architecture)
- [Methods](#-methods)
- [Frontend](#-frontend)
- [Getting Started](#-getting-started)
- [Example Payloads](#-example-payloads)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)

---

## 🌐 Overview

**Proof of Humanity Oracle** is a GenLayer Intelligent Contract that replaces centralized identity verification with decentralized AI consensus.

A caller submits a wallet address, a behavioral data payload describing on-chain activity, and a ZK proof flag. Five independent validator nodes each run the same LLM evaluation and must reach identical verdicts before any result is committed on-chain. The output — a humanity score from 0 to 100, a sybil risk level, and an AI reasoning summary — is stored permanently and queryable by DAOs, airdrops, or any dApp.

**Ideal for:**
- Airdrop sybil protection
- DAO governance voting weight
- DeFi protocol access gating
- Cross-chain identity verification

---

## 🚀 Live Deployment

| Resource | Link |
|---|---|
| **Live Frontend** | [genpoh.lovable.app](https://genpoh.lovable.app/) |
| **Contract on GenLayer Studio** | [0xbCD8b37A8118df0eEed34012E8455b16C1e020ad](https://studio.genlayer.com/?import-contract=0xbCD8b37A8118df0eEed34012E8455b16C1e020ad) |
| **Network** | GenLayer Studionet |
| **Contract Address** | `0xbCD8b37A8118df0eEed34012E8455b16C1e020ad` |

---

## ⚙️ How It Works

```
Caller submits (wallet_address, behavioral_payload, zk_proof_valid)
                        │
            ┌───────────┴───────────┐
         zk = False              zk = True
            │                       │
    Sybil_Risk (score=0)            │
    committed immediately           ▼
                        gl.nondet.exec_prompt()
                        5 validator nodes each
                        independently run LLM
                        against behavioral payload
                                    │
                        gl.eq_principle.strict_eq()
                        All 5 must agree on:
                        score + sybil_risk + reasoning
                                    │
                   ┌────────────────┼───────────────┐
               score ≥ 80      40–79           score < 50
                   │               │                │
              "Human"         "Unknown"       "Sybil_Risk"
                        state committed on-chain
```

### Scoring Rules

| Score | Status | Sybil Risk |
|---|---|---|
| ≥ 80 | Human | Low |
| 40 – 79 | Unknown | Medium |
| < 50 | Sybil_Risk | High |

---

## 🏗️ Contract Architecture

```python
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

class ProofOfHumanityOracle(gl.Contract):
    state: TreeMap[str, str]
```

### Storage Design

Single `TreeMap[str, str]` with prefixed keys — required because GenLayer only supports one `TreeMap` per contract:

| Key | Value | Description |
|---|---|---|
| `"admin"` | `"0xOwner…"` | Contract deployer |
| `"score:{addr}"` | `"87"` | Humanity score 0–100 |
| `"status:{addr}"` | `"Human"` | `Human` \| `Unknown` \| `Sybil_Risk` |
| `"reasoning:{addr}"` | `"Wallet shows…"` | AI consensus reasoning |
| `"timestamp:{addr}"` | `"0xCaller…"` | Caller address at evaluation time |

---

## 📌 Methods

### Write Methods

#### `evaluate_wallet(wallet_address, behavioral_payload, zk_proof_valid) → str`

**ZK fails** → deterministic rejection, no LLM, score = 0, status = Sybil_Risk.

**ZK passes** → `gl.nondet.exec_prompt()` → `gl.eq_principle.strict_eq()` → result committed.

```python
wallet_address:      str    # Target wallet
behavioral_payload:  str    # On-chain behavioral data description
zk_proof_valid:      bool   # Baseline cryptographic proof flag
```

#### `revoke_status(wallet_address) → str`

Admin-only. Resets wallet to `Sybil_Risk` with score 0.

### View Methods

#### `get_humanity_status(wallet_address) → str`
Full record: `"Status: Human | Score: 87 | Reasoning: …"`

#### `get_score(wallet_address) → str`
Just the score. Returns `"-1"` if not evaluated.

#### `get_status(wallet_address) → str`
Just the status string.

#### `get_admin() → str`
Contract admin address.

---

## 🖥️ Frontend

Biometric security lab aesthetic — deep indigo void, hexagonal grid, animated score ring, DNA scanner:

- **Score ring** — SVG circle fills green/amber/red based on verdict, animates on evaluation
- **5-node consensus animation** — each validator appears sequentially in terminal output
- **ZK failure path** — fires instantly without LLM, matching contract logic exactly
- **Sybil risk meter** — 5-segment color bar
- **Registry table** — circular score badges, animated sybil-flash pills, per-row actions
- **Query + Revoke panels** — all view/write methods covered

### Running locally

```bash
open frontend/index.html
# or
npx serve frontend/
python3 -m http.server 8080 --directory frontend/
```

### Deploying

```bash
netlify deploy --prod --dir frontend/
# or
vercel --prod
```

---

## 🏁 Getting Started

### 1. Open in GenLayer Studio
```
https://studio.genlayer.com/?import-contract=0xbCD8b37A8118df0eEed34012E8455b16C1e020ad
```

### 2. Evaluate a Human Wallet
```
wallet_address:     0x71C7656EC7ab88b098defB751B7401B5f6d1476B
zk_proof_valid:     True
behavioral_payload: Wallet Age: 412 Days. Total Transactions: 184.
                    Funded from exchange hot wallet 1 year ago.
                    Voted in 3 DAOs, minted 2 NFTs, Uniswap V3 liquidity.
                    Random tx timing. Gas fees vary drastically.
```
**Expected:** Score ≥ 80, `Human`, `Sybil_Risk: Low`

### 3. Evaluate a Bot Wallet
```
wallet_address:     0xBotFarm000000000000000000000000000000001
zk_proof_valid:     True
behavioral_payload: Wallet Age: 12 Days. 45 Transactions.
                    Funded via batch transfer from 0xBotBoss.
                    Sequential DEX swaps every 60 seconds. Uniform gas.
```
**Expected:** Score < 50, `Sybil_Risk`, `Sybil_Risk: High`

### 4. Test ZK Failure
Set `zk_proof_valid: False` — contract immediately flags as Sybil_Risk, no LLM called.

---

## 📁 Project Structure

```
proof-of-humanity/
├── contract/
│   └── poh_oracle.py          # GenLayer Intelligent Contract
├── frontend/
│   └── index.html             # Single-file dashboard
├── docs/
│   └── architecture.md        # Storage design, type constraints, consensus notes
├── .gitignore
├── LICENSE
├── package.json
└── README.md
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Blockchain** | GenLayer (L2, Studionet) |
| **Contract Language** | Python (GenLayer Intelligent Contract) |
| **AI Consensus** | `gl.eq_principle.strict_eq` — 5 validator nodes |
| **LLM Execution** | `gl.nondet.exec_prompt` (multi-model via OpenRouter) |
| **Storage** | `TreeMap[str, str]` with prefixed key namespacing |
| **ZK Gate** | Deterministic boolean — no LLM if proof invalid |
| **Frontend** | Vanilla HTML / CSS / JS — zero dependencies |
| **Live App** | Lovable (genpoh.lovable.app) |
| **Fonts** | Syne · Space Grotesk · JetBrains Mono |

---

## 📜 License

MIT — see [LICENSE](LICENSE) for details.
