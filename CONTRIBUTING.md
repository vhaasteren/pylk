# Contributing

> **📋 For detailed development workflows, see [`development-workflow.md`](development-workflow.md)**  
> **🤖 For AI/LLM workflow, see [`prompts/`](prompts/) directory**

## Getting Started (MVW)
1. Python 3.11 (virtualenv recommended)
2. `python -m venv .venv && source .venv/bin/activate`
3. `pip install -r requirements.txt` (or `pip install -e .` + dev deps listed in README)
4. `pre-commit install --hook-type pre-commit --hook-type pre-push --hook-type commit-msg`
5. Run:
   - `pre-commit run --all-files`
   - `pytest -q` (will run smoke/style tests)
   - `python run.py`

## Branching & Commits (MVW)
- Branch names: `feat/<yourname>/<slug>`, `fix/<yourname>/<slug>`, `chore/<yourname>/<slug>`
- Conventional Commits required (enforced by Commitizen on commit-msg).
  - Example: `feat(kernel): add restart action for out-of-process IPython`

## Workflow (MVW)
- Follow milestone guidelines: Maximum 300 LOC per milestone (see `prompts/shared/rules.md`)
- Include tests for non-UI logic (controllers/models).
- Pass `pre-commit` + `pytest` before pushing.
- Update CHANGELOG.md for user-facing changes.

## Resolving Merge Conflicts with AI (Full)
When conflicts happen, you can prompt your LLM:

> Resolve merge conflicts in these files:
> ```
> {conflicted_files}
> ```
> Provide the **resolved files** with a brief explanation of each change.

## AI-Assisted Development

This project uses AI-assisted development workflows. For detailed information:

- **Human Workflow**: See [`development-workflow.md`](development-workflow.md) for the complete human developer workflow
- **AI Roles**: See [`prompts/roles/`](prompts/roles/) for AI role definitions
- **Templates**: See [`prompts/templates/`](prompts/templates/) for reusable prompt templates
- **Rules**: See [`prompts/shared/rules.md`](prompts/shared/rules.md) for shared behavioral rules

### Quick AI Workflow
1. The human crafts a prompt using `prompt_engineer.md`
2. The human makes the AI execute using `feature_implementer.md`
3. The AI implements milestones with PAUSE checkpoints
4. The human verifies each milestone with `make fast`
5. The human uses AI roles for review, fixes, and commits

## Key Terms

**Signals/Slots** — Qt's event system: objects emit *signals*, other objects *connect* slots (callbacks).  
**PINT** — Pulsar timing library; Pylk is a GUI layered on PINT.  
**MVC-ish** — Pylk uses models (state), controllers (logic), and views/widgets (UI).  
**RAG** — Retrieval-Augmented Generation; use external indexed code/docs to ground LLM outputs.  
**MVW** — Minimal Viable Workflow: smallest set of tools to iterate fast.
