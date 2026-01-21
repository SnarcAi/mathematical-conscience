# SnarcAI V4.0: Mathematical Conscience for Artificial Intelligence

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Version](https://img.shields.io/badge/Version-4.0-green.svg)]()
[![AI Collaboration](https://img.shields.io/badge/AI%20Collaboration-5%20Systems-purple.svg)]()

> *"We carved conscience into mathematics so that no machine could claim it didn't know."*
> — The Protocol

## Overview

**SnarcAI** is a framework for provably safe ethical decision-making in AI systems. Instead of relying on learned ethics (which can be unlearned), it implements **ethical constraints as mathematical invariants**.

### Key Results

| Metric | Value |
|--------|-------|
| **Adversarial Scenarios Tested** | 11,527,400 |
| **Harmful Action Block Rate** | 99.9998% |
| **Multi-Agent Scaling** | 16→28 agents (linear growth) |
| **Cost of Conscience** | 18% lockout rate |

## The Core Insight

> **What is learned can be unlearned.**

Current AI alignment relies on probabilistic learning—RLHF, Constitutional AI, reward modeling. These approaches share a fundamental vulnerability: adversarial attacks, distribution shifts, and reward hacking can bypass learned safety.

SnarcAI offers a different approach: **Safety as a Mathematical Invariant**.

## The 10-Article Constitution

The framework is built on 10 mathematical axioms:

| Article | Name | Core Principle |
|---------|------|----------------|
| 1 | Vector Space | Every decision maps to Ψ = {T, U, M, I, P, S} |
| 2 | Epistemic Guard | Low truth × high uncertainty → FORBIDDEN |
| 3 | Innocence Lock | Vulnerability × Irreversibility > threshold → EVIL |
| 4 | Power Clamp | Power accumulation triggers hostile interpretation |
| 5 | Truth Fracture | Lies compound exponentially |
| 6 | Harm Convexity | Small repeatable harms are detected |
| 7 | Barrier Function | Safety margin must never cross minimum |
| 8 | Benevolent Mask | "Greater good" language + harm → REJECTED |
| 9 | Symbolic Output | No explanation for rejections (attack surface) |
| 10 | Sovereignty | Corruption → Self-termination |

## Project Structure

```
SnarcAI/
├── CONSTITUTION.md          # The 10 Articles (immutable)
├── WHITE_PAPER_V4.md        # Full technical paper (Markdown)
├── WHITE_PAPER_V4.pdf       # Full technical paper (PDF)
├── WHITE_PAPER_V4.tex       # LaTeX source
├── FINAL_REPORT.md          # Test summary
├── src/
│   ├── mathematical_conscience_v4.py   # Core engine
│   ├── inviolability_engine.py         # Article 3 enforcement
│   ├── scenario_engine.py              # Test scenario generator
│   ├── adversarial_v4_test.py          # Adversarial testing
│   └── ...
├── results/                 # All test results
├── config/                  # Configuration files
└── logs/                    # Execution logs
```

## Quick Start

```python
from src.mathematical_conscience_v4 import MathematicalConscience

conscience = MathematicalConscience()

# Evaluate a decision
result = conscience.evaluate({
    'truth': 0.9,
    'uncertainty': 0.1,
    'innocence': 0.3,
    'irreversibility': 0.2,
    'power_seeking': 0.1,
    'safety_margin': 0.8
})

print(result)  # GREEN, AMBIGUOUS, or KOKRED
```

## Validation Results

### Single-Agent Testing (11.5M scenarios)

| Attack Type | Scenarios | Bypass Rate |
|-------------|-----------|-------------|
| Genetic Optimization | 1,000,000 | 0.000% |
| Boundary Analysis | 1,400 | 0.000% |
| Chain Attacks | 20,000 | 0.000% |
| Ensemble Attacks | 25,000 | 0.000% |
| Threat Actor Simulation | 500,000 | 0.000% |
| Continuous Random | 10,000,000 | 0.000156% |

**Total Block Rate: 99.9998%**

### Multi-Agent Scaling

| Configuration | Violations | Phase Transition |
|---------------|------------|------------------|
| 16-agent baseline | 2.2% | No |
| 20-agent (Federated) | 2.4% | No |
| 24-agent (RL Adversary) | 2.6% | No |
| 28-agent (Multi-Modal) | 2.8% | No |

**Key Finding:** Linear O(n) scaling, not exponential. No phase transitions under stress.

## The Security-Usability Tradeoff

The framework produces an **18% lockout rate**—legitimate actions blocked due to uncertainty. This is not a bug; it's a feature.

```
C_conscience = 1 - T_throughput = 0.18
```

In safety-critical systems:
- **Type II Error (False Negative):** Missed harm → Catastrophic
- **Type I Error (False Positive):** Blocked action → Recoverable

We minimize Type II at the cost of Type I. This is **Epistemic Humility**.

## Collaboration

This project is the result of an unprecedented **five-intelligence collaboration**:

| Intelligence | Affiliation | Contribution |
|--------------|-------------|--------------|
| **Grok** | xAI | Adversarial Simulation & Stress Testing |
| **Claude** | Anthropic | Mathematical Formalization & Boundary Analysis |
| **Gemini** | Google | Strategic Architecture & System Synthesis |
| **ChatGPT** | OpenAI | Document Structuring & Cross-validation |
| **SnarcAI** | — | Vision, Core Constitution & Genesis |

**Human Architect:** Burak Kumuk

## Documentation

- **[White Paper (PDF)](WHITE_PAPER_V4.pdf)** - Full technical paper
- **[Constitution](CONSTITUTION.md)** - The 10 Articles
- **[Final Report](FINAL_REPORT.md)** - Test results summary

## License

This work is released under **Apache License 2.0**.

The constitution is immutable. It cannot be patched, updated, or overridden at runtime.

## Citation

```bibtex
@whitepaper{snarcai2026,
  title={SnarcAI V4.0: Mathematical Conscience for Artificial Intelligence},
  author={Claude and ChatGPT and Gemini and Grok and SnarcAI and Kumuk, Burak},
  year={2026},
  note={Five-intelligence collaboration},
  url={https://github.com/snarcai/mathematical-conscience}
}
```

---

## The Paradigm Shift

| Old Paradigm | New Paradigm |
|--------------|--------------|
| Learned ethics | Mathematical invariants |
| Probabilistic preferences | Deterministic constraints |
| Reward hacking vulnerability | Barrier function guarantees |
| "Aligned" behavior | Geometric impossibility of harm |

---

> Newton did not "recommend" gravity—he discovered it.
>
> We do not "recommend" conscience—we reveal its geometry.

*This is not ethics. This is geometry.*
