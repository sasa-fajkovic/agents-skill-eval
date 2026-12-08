# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Two audiences, weighted equally:

- Skill authors writing their own Agent Skill (`SKILL.md` plus supporting files) who want to check it before publishing or sharing it.
- Skill adopters and teams vetting someone else's skill for quality, token cost, and security before installing it.

Both arrive with a concrete artifact in hand: a local skill folder or a GitHub URL to one.

## Product Purpose

agents-skill-eval.com evaluates Agent Skill packages against the agentskills.io specification plus a project quality policy, and returns a structured, scored report. Success is a visitor understanding in seconds what gets checked and why it matters, then running an evaluation and reading a result they can act on.

## Positioning

The hosted evaluator and the downloadable skill are the same deterministic Python evaluator (`.claude/skills/skill-evaluation/scripts/eval.py`): what the site runs, a visitor can run inside their own agent or self-host with one Docker command. Default runs are deterministic-only; uploaded content reaches a third-party AI provider only when the visitor opts in for that run.

## Operating Context

- Entry points: drop a local skill folder (5 MB max, nested paths preserved) or paste a GitHub `blob`/`tree` URL.
- A run moves through visible phases: queued, evaluator assigned, evaluator start, deterministic checks, optional AI review, finalizing, complete.
- Results: score, verdict, error and warning findings with rule IDs and reasons, downloadable JSON.
- Optional AI review providers: Groq, Gemini (free), Anthropic, OpenAI.
- Supporting pages: About (what happens during a run) and FAQ (Docker, downloading the skill, design rationale).

## Capabilities and Constraints

- Static HTML, CSS, and vanilla JavaScript in `frontend/`, served by the Go backend; no frontend build step.
- Upload/result behavior is driven by element IDs in `frontend/index.html`; redesigns keep that behavior working.
- The evaluator does not measure output quality or real trigger rates; fixtures are validated structurally and reported as not run.

## Brand Commitments

- Name: agents-skill-eval.
- Light and dark themes with a switch in the header (stored under the `agents-skill-eval-theme` localStorage key).
- Footer keeps GitHub, LinkedIn, and sasa-fajkovic.com links plus the deployed-version stamp.

## Evidence on Hand

- Real evaluator output for the project's own skill and any uploaded skill; the About page's result-format preview.
- Open-source repository and prebuilt Docker image `ghcr.io/sasa-fajkovic/agents-skill-eval-app`.
- No testimonials, user counts, customer logos, or benchmarks exist; none may be invented.

## Product Principles

1. Explain before asking: a visitor learns what is checked and why before being asked for a skill.
2. One evaluator everywhere: hosted, downloaded, and self-hosted runs produce the same report.
3. Private by default: deterministic-only unless the visitor opts in to AI review for a run.
4. Findings over scores: every number is backed by a rule ID and a reason the visitor can act on.
