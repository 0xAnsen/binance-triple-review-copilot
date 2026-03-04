#!/usr/bin/env python3
import argparse
import json
from dataclasses import dataclass
from typing import List, Dict, Any


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


@dataclass
class MarketSnapshot:
    symbol: str
    price: float
    volatility_pct: float
    orderbook_depth_usd: float
    expected_slippage_pct: float
    momentum_5m_pct: float
    momentum_1h_pct: float
    social_heat_score: float
    whale_concentration_pct: float
    audit_risk_score: float
    sell_pressure_score: float

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "MarketSnapshot":
        return MarketSnapshot(
            symbol=d["symbol"],
            price=float(d["price"]),
            volatility_pct=float(d["volatility_pct"]),
            orderbook_depth_usd=float(d["orderbook_depth_usd"]),
            expected_slippage_pct=float(d["expected_slippage_pct"]),
            momentum_5m_pct=float(d["momentum_5m_pct"]),
            momentum_1h_pct=float(d["momentum_1h_pct"]),
            social_heat_score=float(d["social_heat_score"]),
            whale_concentration_pct=float(d["whale_concentration_pct"]),
            audit_risk_score=float(d["audit_risk_score"]),
            sell_pressure_score=float(d["sell_pressure_score"]),
        )


def bull_analyst_score(m: MarketSnapshot) -> int:
    score = 50.0
    score += clamp(m.momentum_5m_pct * 3.0, -20, 20)
    score += clamp(m.momentum_1h_pct * 1.2, -20, 20)
    score += clamp((m.social_heat_score - 50) * 0.5, -15, 20)
    score -= clamp(m.sell_pressure_score * 0.2, 0, 20)
    return int(clamp(score, 0, 100))


def bear_challenger_score(m: MarketSnapshot) -> int:
    score = 20.0
    score += clamp((m.volatility_pct - 6) * 3.0, 0, 25)
    score += clamp((m.expected_slippage_pct - 0.6) * 20, 0, 25)
    score += clamp((m.whale_concentration_pct - 25) * 0.8, 0, 25)
    score += clamp(m.sell_pressure_score * 0.35, 0, 25)
    return int(clamp(score, 0, 100))


def risk_arbiter_score(m: MarketSnapshot) -> int:
    score = 0.0
    score += clamp(m.audit_risk_score * 0.8, 0, 40)
    score += clamp((m.expected_slippage_pct - 0.4) * 15, 0, 25)
    score += clamp((40 - min(m.orderbook_depth_usd / 10000, 40)) * 0.8, 0, 20)
    score += clamp((m.whale_concentration_pct - 20) * 0.7, 0, 20)
    return int(clamp(score, 0, 100))


def decide_size(risk: int, bull: int, bear: int) -> str:
    edge = bull - bear
    if risk >= 55 or edge < 8:
        return "0x"
    if risk >= 40 or edge < 15:
        return "0.25x"
    if risk >= 25 or edge < 25:
        return "0.5x"
    return "1x"


def build_verdict(m: MarketSnapshot) -> Dict[str, Any]:
    bull = bull_analyst_score(m)
    bear = bear_challenger_score(m)
    risk = risk_arbiter_score(m)
    size = decide_size(risk, bull, bear)

    decision = "GO" if size != "0x" else "NO_GO"

    entry_low = round(m.price * 0.99, 6)
    entry_high = round(m.price * 0.999, 6)

    explanations: List[str] = []
    if bull >= 65:
        explanations.append("Momentum and attention profile support upside continuation.")
    else:
        explanations.append("Momentum profile is not strong enough for aggressive entry.")

    if bear >= 50:
        explanations.append("Downside arguments are strong: volatility/slippage/sell pressure are elevated.")
    else:
        explanations.append("Downside pressure is present but not dominant.")

    if risk >= 55:
        explanations.append("Risk guardrails fail. Trade rejected.")
    elif risk >= 35:
        explanations.append("Risk is medium. Use reduced size and strict invalidation.")
    else:
        explanations.append("Risk profile is acceptable under current constraints.")

    return {
        "symbol": m.symbol,
        "decision": decision,
        "size": size,
        "entry_range": f"{entry_low} - {entry_high}",
        "invalidation": "momentum_5m_pct < -1.5 or sell_pressure_score > 60",
        "exit_triggers": [
            "take_profit_1 at +6%",
            "take_profit_2 at +12%",
            "hard_stop at -4%",
        ],
        "bull_score": bull,
        "bear_score": bear,
        "risk_score": risk,
        "explanations": explanations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Binance Triple-Review Copilot")
    parser.add_argument("--input", required=True, help="Path to input JSON")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        raw = json.load(f)

    market = MarketSnapshot.from_dict(raw)
    verdict = build_verdict(market)
    print(json.dumps(verdict, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
