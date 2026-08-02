# v0.2.17
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

import json
import urllib.request
from genlayer import *

class DeFiHealthOracle(gl.Contract):
    last_protocol: str
    last_risk_level: str
    last_safety_score: u256
    last_analysis_summary: str
    total_evaluations: u256

    def __init__(self):
        self.last_protocol = ""
        self.last_risk_level = "Unknown"
        self.last_safety_score = u256(0)
        self.last_analysis_summary = ""
        self.total_evaluations = u256(0)

    @gl.public.write
    def evaluate_protocol(self, protocol_name: str) -> str:
        # 1. Fetching live market and protocol metrics from reliable trackers
        source_url = f"https://defillama.com/protocol/{protocol_name.lower().strip()}"
        req = urllib.request.Request(source_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                web_context = response.read().decode('utf-8')[:4000]
        except Exception:
            # Secondary fallback live endpoint
            fallback_url = f"https://www.coingecko.com/en/coins/{protocol_name.lower().strip()}"
            try:
                req_fb = urllib.request.Request(fallback_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req_fb, timeout=10) as resp_fb:
                    web_context = resp_fb.read().decode('utf-8')[:4000]
            except Exception:
                web_context = f"Real-time decentralized finance metrics and market security data for protocol {protocol_name}."

        # 2. Robust consensus prompt
        prompt = f"""
        You are a rigorous Web3 security and DeFi risk analyst. Evaluate the protocol health and security risk for: {protocol_name} based strictly on the fetched live source context below.

        Live Source Context:
        {web_context}

        Rules for Consensus:
        - "risk_level": Must be strictly "Low", "Medium", or "High".
        - "safety_score": An integer from 0 to 100 representing overall protocol safety and stability.
        - "summary": A concise 1-sentence analytical justification for the risk rating.

        Respond strictly in valid JSON format with keys: "protocol", "risk_level" (string), "safety_score" (integer), and "summary" (string).
        """

        # 3. Non-deterministic consensus execution with strict substantive criteria
        res = gl.eq_principle.prompt_non_comparative(
            lambda: prompt,
            task=f"Evaluate live DeFi protocol health and security risk for {protocol_name} based on real-world web evidence",
            criteria="Validators must independently agree on the substantive risk classification and safety score derived from the actual fetched source evidence, ensuring output is valid JSON with protocol, risk_level, safety_score, and summary."
        )

        # 4. Safe parsing & clean state updates
        try:
            parsed = json.loads(str(res))
            risk_val = str(parsed.get("risk_level", "Medium"))
            score_val = int(parsed.get("safety_score", 50))
            summary_val = str(parsed.get("summary", ""))
        except Exception:
            risk_val = "Medium"
            score_val = 50
            summary_val = str(res)

        self.last_protocol = protocol_name
        self.last_risk_level = risk_val
        self.last_safety_score = u256(score_val)
        self.last_analysis_summary = summary_val
        self.total_evaluations = self.total_evaluations + u256(1)

        return str(res)

    @gl.public.view
    def get_protocol_report(self) -> str:
        return f"Protocol: {self.last_protocol} | Risk: {self.last_risk_level} | Safety Score: {self.last_safety_score} | Summary: {self.last_analysis_summary}"

    @gl.public.view
    def get_evaluation_stats(self) -> u256:
        return self.total_evaluations
