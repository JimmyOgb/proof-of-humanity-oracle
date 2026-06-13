# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *

import json
import typing


class ProofOfHumanityOracle(gl.Contract):
    # Single TreeMap — keys are prefixed strings:
    #   "admin"              -> contract deployer address
    #   "score:{addr}"       -> humanity score 0-100 (as str)
    #   "status:{addr}"      -> "Human" | "Unknown" | "Sybil_Risk"
    #   "reasoning:{addr}"   -> AI consensus reasoning text
    #   "timestamp:{addr}"   -> caller address at evaluation time
    state: TreeMap[str, str]

    def __init__(self):
        self.state = TreeMap()
        self.state["admin"] = str(gl.message.sender_address)

    # ── helpers ────────────────────────────────────────────────────────

    def _score_key(self, addr: str) -> str:
        return "score:" + addr

    def _status_key(self, addr: str) -> str:
        return "status:" + addr

    def _reasoning_key(self, addr: str) -> str:
        return "reasoning:" + addr

    def _timestamp_key(self, addr: str) -> str:
        return "timestamp:" + addr

    def _is_registered(self, addr: str) -> bool:
        return self._status_key(addr) in self.state

    # ── write methods ──────────────────────────────────────────────────

    @gl.public.write
    def evaluate_wallet(
        self,
        wallet_address: str,
        behavioral_payload: str,
        zk_proof_valid: bool,
    ) -> typing.Any:
        """
        Evaluates an address's on-chain and off-chain behavioral footprint
        via GenLayer multi-node AI consensus.

        Args:
            wallet_address:      Target wallet address to verify.
            behavioral_payload:  Text describing wallet stats — age, tx count,
                                 gas variance, protocol diversity, timing patterns.
            zk_proof_valid:      Whether baseline cryptographic attestation passed.

        Returns:
            Verification result string with score, risk level, and status.
        """

        # Step 1 — deterministic ZK check first, no LLM needed
        if not zk_proof_valid:
            self.state[self._score_key(wallet_address)]     = "0"
            self.state[self._status_key(wallet_address)]    = "Sybil_Risk"
            self.state[self._reasoning_key(wallet_address)] = (
                "Failed baseline cryptographic privacy attestation check."
            )
            self.state[self._timestamp_key(wallet_address)] = str(
                gl.message.sender_address
            )
            return "Evaluation failed: Invalid cryptographic proof."

        # Capture locals for nondet closure
        addr    = wallet_address
        payload = behavioral_payload

        # Step 2 — AI consensus across all validator nodes
        def run_ai_evaluation() -> typing.Any:
            system_prompt = (
                "You are an advanced Web3 Sybil Detection and Proof of Humanity oracle. "
                "Your job is to analyze wallet behavioral metrics and determine if the activity "
                "resembles a unique real human or an automated bot/airdrop-farming script.\n\n"
                "Guiding Principles:\n"
                "- Humans show random intervals, interact with diverse protocols "
                "(DeFi, NFTs, DAOs), and spend varying gas.\n"
                "- Bots/Sybils show identical timing patterns, rely on a single clumped "
                "funding source, or interact with contracts in strict predictable sequences.\n\n"
                "Score from 0 to 100 where 100 = definitely human, 0 = definitely bot.\n"
                "Sybil risk: 'Low' if score >= 70, 'Medium' if 40-69, 'High' if < 40.\n\n"
                "Respond with the following JSON format:\n"
                "{\n"
                '    "score": int,        // 0-100 humanity score\n'
                '    "sybil_risk": str,   // "Low", "Medium", or "High"\n'
                '    "reasoning": str     // 1-2 sentence explanation\n'
                "}\n"
                "It is mandatory that you respond only using the JSON format above, "
                "nothing else. Don't include any other words or characters, "
                "your output must be only JSON without any formatting prefix or suffix. "
                "This result should be perfectly parsable by a JSON parser without errors."
            )

            user_prompt = (
                "Analyze the following data profile for wallet address "
                + addr
                + ":\n"
                "----------------------------------------\n"
                + payload
                + "\n----------------------------------------"
            )

            full_prompt = system_prompt + "\n\n" + user_prompt

            result = (
                gl.nondet.exec_prompt(full_prompt)
                .replace("```json", "")
                .replace("```", "")
            )
            print(result)
            return json.loads(result)

        ai_analysis = gl.eq_principle.strict_eq(run_ai_evaluation)

        # Step 3 — deterministic post-processing based on consensual score
        score      = int(ai_analysis.get("score", 0))
        sybil_risk = ai_analysis.get("sybil_risk", "High")
        reasoning  = ai_analysis.get("reasoning", "")

        if score >= 80:
            assigned_status = "Human"
        elif score < 50:
            assigned_status = "Sybil_Risk"
        else:
            assigned_status = "Unknown"

        # Step 4 — commit to on-chain state
        self.state[self._score_key(wallet_address)]     = str(score)
        self.state[self._status_key(wallet_address)]    = assigned_status
        self.state[self._reasoning_key(wallet_address)] = reasoning
        self.state[self._timestamp_key(wallet_address)] = str(
            gl.message.sender_address
        )

        return (
            "Wallet "
            + wallet_address
            + " verified. Score: "
            + str(score)
            + ". Sybil Risk: "
            + sybil_risk
            + ". Status: "
            + assigned_status
            + ". Reasoning: "
            + reasoning
        )

    @gl.public.write
    def revoke_status(self, wallet_address: str) -> typing.Any:
        """
        Admin-only: revoke a wallet's humanity status and reset to Sybil_Risk.

        Args:
            wallet_address: Wallet to revoke.
        """
        if str(gl.message.sender_address) != self.state["admin"]:
            raise Exception("Only the contract admin can revoke statuses.")

        if not self._is_registered(wallet_address):
            raise Exception("Wallet has not been evaluated yet.")

        self.state[self._score_key(wallet_address)]     = "0"
        self.state[self._status_key(wallet_address)]    = "Sybil_Risk"
        self.state[self._reasoning_key(wallet_address)] = (
            "Status manually revoked by admin."
        )

        return "Status revoked for wallet: " + wallet_address

    # ── view methods ───────────────────────────────────────────────────

    @gl.public.view
    def get_humanity_status(self, wallet_address: str) -> str:
        """
        Returns the full evaluation record for a wallet.
        Consumable by DAOs, airdrop systems, or any dApp.
        """
        if not self._is_registered(wallet_address):
            return "Not evaluated."

        score     = self.state[self._score_key(wallet_address)]
        status    = self.state[self._status_key(wallet_address)]
        reasoning = self.state[self._reasoning_key(wallet_address)]

        return (
            "Status: "   + status
            + " | Score: "    + score
            + " | Reasoning: " + reasoning
        )

    @gl.public.view
    def get_score(self, wallet_address: str) -> str:
        """Returns just the numeric humanity score. Returns -1 if not evaluated."""
        if not self._is_registered(wallet_address):
            return "-1"
        return self.state[self._score_key(wallet_address)]

    @gl.public.view
    def get_status(self, wallet_address: str) -> str:
        """Returns just the status string: Human | Unknown | Sybil_Risk | Not evaluated."""
        if not self._is_registered(wallet_address):
            return "Not evaluated."
        return self.state[self._status_key(wallet_address)]

    @gl.public.view
    def get_admin(self) -> str:
        """Returns the contract admin address."""
        return self.state["admin"]
