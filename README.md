# Binance Triple-Review Copilot

A practical pre-trade decision engine for Binance-style workflows.

Instead of a one-shot buy signal, this project runs a 3-role review for each candidate trade:

1. Bull Analyst (upside thesis)
2. Bear Challenger (downside thesis)
3. Risk Arbiter (final guardrails)

It outputs one structured verdict card:

- `decision`: `GO` or `NO_GO`
- `size`: `0.25x`, `0.5x`, `1x`, or `0x`
- `entry_range`
- `invalidation`
- `exit_triggers`
- `explanations`

## Why this is useful

Most users do not fail because of missing signals. They fail on execution quality:

- FOMO entries
- slippage surprises
- oversized positions
- missing invalidation exits

This copilot enforces a debate-before-execute workflow.

## Quick Start

```bash
python3 src/triple_review_copilot.py --input examples/sample_bull.json
python3 src/triple_review_copilot.py --input examples/sample_bear.json
```

## Input Format

```json
{
  "symbol": "TOKENUSDT",
  "price": 1.24,
  "volatility_pct": 8.2,
  "orderbook_depth_usd": 260000,
  "expected_slippage_pct": 0.7,
  "momentum_5m_pct": 3.4,
  "momentum_1h_pct": 9.8,
  "social_heat_score": 74,
  "whale_concentration_pct": 28,
  "audit_risk_score": 18,
  "sell_pressure_score": 32
}
```

## Output Example

```json
{
  "symbol": "TOKENUSDT",
  "decision": "GO",
  "size": "0.5x",
  "entry_range": "1.2276 - 1.2399",
  "invalidation": "momentum_5m_pct < -1.5 or sell_pressure_score > 60",
  "exit_triggers": [
    "take_profit_1 at +6%",
    "take_profit_2 at +12%",
    "hard_stop at -4%"
  ],
  "bull_score": 78,
  "bear_score": 31,
  "risk_score": 24,
  "explanations": [
    "Momentum and social heat support continuation.",
    "Risk is controlled under current depth/slippage profile."
  ]
}
```

## Hackathon Positioning

- Binance theme: pre-trade optimizer for Binance users
- Innovation: 3-role adversarial review before execution
- Practicality: direct, structured verdict for real decisions

## Visuals

- Workflow: `assets/workflow.png`
- Overview page 1: `assets/overview-page1.png`
- Overview page 2: `assets/overview-page2.png`

## Safety Notes

This tool is decision support only, not financial advice. Do not grant full API permissions to automation agents.
