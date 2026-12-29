# agents-skill-eval

## WebApp ready here: https://agents-skill-eval.com/

`agents-skill-eval` is two things in one repository:

- a hosted web app for evaluating skill packages from local folders or GitHub URLs
- a reusable agent skill package under `.claude/skills/skill-evaluation/`

Live site: `https://agents-skill-eval.com`

## Use the Skill Directly in Your AI Agent

The evaluator is itself a portable agent skill. You can download the full package and use it directly in any compatible agent runtime to evaluate other skills from your own workflow, no web app needed.

Download the full folder:

```
.claude/skills/skill-evaluation/
```

Keep the whole package, not just `SKILL.md`, because the skill depends on `scripts/`, `references/`, and `tests/`.

Browse and download on GitHub:

- [`.claude/skills/skill-evaluation/`](https://github.com/sasa-fajkovic/agents-skill-eval/tree/main/.claude/skills/skill-evaluation)

Install the evaluator's required YAML parser before running it:

```bash
python3 -m pip install -r .claude/skills/skill-evaluation/requirements.txt
```

The same Python evaluator (`scripts/eval.py`) is what the web app bundles and executes in production. Frontmatter is parsed with PyYAML's safe loader; YAML scalar types are validated rather than coerced to strings. Quote string fields (including names and descriptions) and metadata values that resemble numbers, dates, or booleans. For example, write `name: "2048"` and `name: "yes"`. A missing required YAML parser exits with code 3 and installation instructions; no skill evaluation is performed.

## Run with Docker

The easiest way to self-host is the prebuilt Docker image. It bundles the Go backend, frontend, Redis, and the deterministic evaluator into a single container.

```bash
docker run -p 8080:8080 ghcr.io/sasa-fajkovic/agents-skill-eval-app:latest
```

Open `http://localhost:8080` in your browser after the container starts.

### Environment Variables

All environment variables are optional. The app runs deterministic-only evaluations by default.

**AI review providers** (enable optional LLM-backed review):

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Anthropic API key. Enables Anthropic as an AI review provider. |
| `OPENAI_API_KEY` | OpenAI API key. Enables OpenAI as an AI review provider. |
| `GEMINI_API_KEY` | Google Gemini API key. Enables Gemini as a free AI review provider. |
| `GROQ_API_KEY` | Groq API key. Enables Groq as a free AI review provider. |

**Model and provider configuration:**

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_MODEL` | `claude-sonnet-4-6` | Anthropic model to use for AI review. |
| `OPENAI_MODEL` | `gpt-4.1` | OpenAI model to use for AI review. |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model to use for AI review. |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model to use for AI review. |
| `LLM_PROVIDER` | `anthropic` | Default AI review provider when multiple keys are set. |
| `ANTHROPIC_MAX_TOKENS` | `1200` | Max output tokens for Anthropic requests. |
| `OPENAI_MAX_TOKENS` | `1200` | Max output tokens for OpenAI requests. |
| `GEMINI_MAX_TOKENS` | `1200` | Max output tokens for Gemini requests. |
| `GROQ_MAX_TOKENS` | `1200` | Max output tokens for Groq requests. |
| `ANTHROPIC_BASE_URL` | Anthropic default | Override the Anthropic API endpoint. |
| `OPENAI_BASE_URL` | OpenAI default | Override the OpenAI API endpoint. |
| `GEMINI_BASE_URL` | Gemini default | Override the Gemini API endpoint. |
| `GROQ_BASE_URL` | Groq default | Override the Groq API endpoint. |

**Infrastructure:**

| Variable | Default | Description |
|---|---|---|
| `PORT` | `8080` | HTTP listen port. |
| `REDIS_ADDR` | `127.0.0.1:6379` | Redis address. Already running inside the Docker image. |
| `GITHUB_TOKEN` | — | GitHub personal access token for higher API rate limits on GitHub URL fetches. |
| `LOG_DIR` | `logs/` | Directory for structured job log files. |

**Example with AI review enabled:**

```bash
# Paid providers
docker run -p 8080:8080 \
  -e ANTHROPIC_API_KEY=sk-ant-... \
  -e OPENAI_API_KEY=sk-... \
  ghcr.io/sasa-fajkovic/agents-skill-eval-app:latest

# Free providers only
docker run -p 8080:8080 \
  -e GEMINI_API_KEY=AIza... \
  -e GROQ_API_KEY=gsk_... \
  ghcr.io/sasa-fajkovic/agents-skill-eval-app:latest
```

## How It Works

1. A user uploads a local skill folder or provides a GitHub URL.
2. The backend validates files and fetch targets before queueing work.
3. The worker runs `.claude/skills/skill-evaluation/scripts/eval.py` inside the app container.
4. The evaluator returns structured deterministic output as JSON.
5. The Go backend stores progress and result state, and optionally adds provider-backed AI review if explicitly enabled for that run.

Default behavior is deterministic-only. Uploaded skill content is not sent to third-party AI providers unless optional AI review is enabled.

## Specification and evaluator policy

The evaluator follows the [current Agent Skills specification](https://agentskills.io/specification): names have 1–64 characters with no word-count limit, descriptions have a 1024-character hard cap, and arbitrary string-to-string metadata is valid. Name validation and parent-directory comparison use Unicode NFKC normalization, following the specification's linked skills-ref validator. Names must be lowercase alphanumeric characters or single interior hyphens.

The six documented fields include experimental `allowed-tools`, a space-separated string. A valid string produces no finding; runtime support may vary. Known platform extensions produce portability warnings, while unknown top-level fields produce errors.

The recommendation to keep SKILL.md under 500 lines produces a warning, including for reference skills. Script languages depend on the runtime; preferring `.py` and `.sh` is evaluator policy, and other script extensions produce portability warnings rather than specification errors. The legacy `metadata.unsupported_script_types` output tracks the existing `.js`, `.ts`, `.go`, `.rb`, `.php`, and `.pl` policy set; it does not mean those languages are prohibited by the specification.

Missing recognized activation context is an optional evaluator heuristic, not a required phrase or additional description-length limit. Script `--help`, structured output, interactivity, security, MCP namespace, token-efficiency, and effectiveness checks (including the minimum-body-content gate) are project quality policy. Policy errors can still make an evaluation fail; a failed quality evaluation does not necessarily mean invalid Agent Skills format. The specification places no body-format restrictions on SKILL.md.

## Description triggering

The evaluator follows the [official description optimization guide](https://agentskills.io/skill-creation/optimizing-descriptions): describe user intent and activation contexts, include useful boundaries, and keep descriptions concise within the 1024-character format limit. A particular "Use when" phrase is not required.

Optional `eval_queries.json`, `train_queries.json`, and `validation_queries.json` in the skill root or `evals/` receive structural validation under rule 4.9. Each contains an array of `{"query": "realistic user prompt", "should_trigger": true}` objects. Missing files are unpenalized; malformed supplied files warn. Reports show fixture counts and explicitly mark trigger measurement as not run.

Actual trigger accuracy requires installing the skill in the target client, running varied positive and near-miss negative prompts repeatedly, and observing whether the client loads the skill. Train/validation splits help avoid overfitting. The hosted evaluator does not invoke uploaded skills or calculate empirical trigger rates. See the skill's [description guidance](.claude/skills/skill-evaluation/references/09-description-optimization.md).

## Optional output-quality evals

Optional output-quality test cases follow the [Agent Skills evaluation guide](https://agentskills.io/skill-creation/evaluating-skills). Put declarations in `evals/evals.json` with `skill_name`, an `evals` array of unique integer IDs, prompts, and expected outputs, plus optional local input `files` and `assertions`. The guide-linked skill-creator spelling `expectations` is accepted too. Input paths are relative to the skill root; CSV inputs are supported for folder uploads and GitHub packages. Browser uploads labeled `application/vnd.ms-excel` are accepted only for `.csv` files with verified UTF-8 text bytes; binary Office data and other extensions remain rejected.

A skill can score 100/100 even when a Markdown link in `SKILL.md` points to a missing template. For a test case that uses the template, add `"files": ["assets/template.md"]` to its entry in `evals/evals.json`. Rule `4.10` warns if the declared file is missing. Check Markdown links separately.

Rule `4.10` is advisory evaluator policy for invalid supplied fixtures; missing fixtures and assertions are neutral. `metadata.output_evals` exposes fixed-path validity and counts with `measurement: "not_run"`. The hosted app does not execute uploaded tasks or assertions, grade outputs, compare a baseline, or authenticate uploaded result files. Separate runtime evaluation and human review are described in the [package's output-quality guide](.claude/skills/skill-evaluation/references/10-output-quality-evals.md).

Local fixture policy limits manifests to 1 MiB of strict UTF-8 JSON with nesting depth 64 and inputs to regular files up to 5 MiB each. Paths must stay inside the selected skill root; symlinks at or within that root are rejected. Supporting file and script reads are bounded too; uninspectable potential entrypoints produce rule `1.11` warnings disclosing incomplete analysis. Output-eval content under `evals/` and parseable manifest-declared inputs, including filesystem aliases, are omitted from optional AI context; recognized trigger-query fixtures retain their separate bounded review path unless also declared as output inputs. These limits are distinct from upload transport limits and Agent Skills format requirements.

## Main Parts

- `frontend/`
  Static HTML, CSS, and JavaScript for the site UI.

- `backend/main.go`
  Go HTTP server, queue worker, upload validation, GitHub fetch logic, progress tracking, and final result assembly.

- `.claude/skills/skill-evaluation/`
  The reusable skill package and the shared deterministic evaluator.

- `docker/`
  Single-container runtime image and droplet deploy polling script.

## Local Development

Requirements:

- Go 1.26.10 or newer
- Redis
- Python 3.10 or newer with dependencies from `.claude/skills/skill-evaluation/requirements.txt`

Start locally:

```bash
make build
make start
```

Health check:

```bash
make health
```

Stop:

```bash
make stop
```

## Tests

Install prerequisites, then run everything:

```bash
python3 -m venv /tmp/agents-skill-eval-venv
source /tmp/agents-skill-eval-venv/bin/activate
python3 -m pip install -r .claude/skills/skill-evaluation/requirements.txt -r .claude/skills/skill-evaluation/tests/requirements.txt
make test
```

This covers:

- Python tests for `.claude/skills/skill-evaluation/tests`
- Go tests in `backend/`

## Deployment

Production is a single app container published to GHCR and pulled by the DigitalOcean droplet.

Current workflow:

- `.github/workflows/publish-app.yml`

Droplet behavior:

- polls GHCR every 60 seconds
- pulls the latest image
- removes the old container, starts its replacement, then checks `/health`

Runtime secrets live on the droplet, not in GitHub Actions.

Key runtime helper:

- `docker/deploy-check.sh`

## Notes

- Evaluator portability policy prefers `.sh` and `.py`; the specification permits runtime-supported languages.
- Positive MCP usage instructions are treated as deterministic failures in evaluated skills
- The homepage is focused on running evaluations; supporting product context lives on `/about` and `/faq`
