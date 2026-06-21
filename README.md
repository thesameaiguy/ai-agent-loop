# Loop Engineering — A Production-Grade Agentic Loop (free sample)

A compact, **fully tested** reference implementation of the loops that define
modern AI engineering — built to be read, understood, and forked onto your
GitHub by a software engineer moving into an AI engineering role.

> This is not a notebook demo. It's the small set of patterns a hiring manager
> looks for when deciding whether you can *ship* agents, not just call an API.

**This repo is the free sample.** It's the complete agentic-loop project — yours
to use, MIT licensed. The full pack (a second project + an interview playbook)
is linked at the bottom.

---

## The loops in here

| Loop | File | What it proves you can do |
|------|------|---------------------------|
| **Agentic loop** | `src/agent.py` | Drive `think → act (tool) → observe → repeat` with a hard step budget and explicit stop conditions. |
| **Reflection loop** | `src/reflection.py` | Make the agent grade its own answer and self-correct, with a **structured** verdict — not free-text vibes. |
| **Eval loop** | `evals/eval_runner.py` | Measure the system over a test set and report a pass rate, so "did my change help?" is a number. |

The single idea across all three: **every loop has a budget and an explicit stop
condition.** "When does it stop?" is the question that separates someone who has
shipped an agent from someone who has watched a demo.

---

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env        # add your ANTHROPIC_API_KEY

python -m examples.run_example "What is 128 * 4, then minus 12?"
python -m evals.eval_runner
```

Run the tests **without any API key** — the agent is verified against a scripted
fake model, so loop behavior (budgets, tool dispatch, reflection) is checked
deterministically:

```bash
python -m pytest -q
```

---

## Why this reads as "production," not "tutorial"

- The loop talks to an `LLMClient` interface, never the SDK — swappable
  providers, retries in one place, and offline tests.
- Tool errors are returned as data the model can reason about, not uncaught
  exceptions.
- Token usage is tracked, because an unbounded agent loop is a bug that bills
  your credit card.
- Conversation state lives in one object, so a run is testable and serializable.

Every source file carries an inline note explaining *why* the decision matters —
so the repo teaches you to defend it in an interview, not just run it.

---

## Get the full pack

This sample is the first of three pieces. The full **AI Engineer Portfolio
Pack** adds:

- **An LLM-as-judge evaluation harness** — score model outputs, run pairwise
  comparisons that resist position bias, and calibrate the judge against human
  labels (Cohen's kappa). The half of AI engineering most portfolios skip.
- **The Interview Playbook** — how to present every architecture decision in
  these projects, with the exact questions they prepare you to answer and model
  answers you can adapt.

→ **[Get the full pack here](https://thesameaiguy.gumroad.com/l/kqdzi)**

MIT licensed. Fork this sample freely — and good luck landing the role.