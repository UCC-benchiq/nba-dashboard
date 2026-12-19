<!--
Sync Impact Report
==================
Version change: 1.0.0 → 2.0.0
Bump rationale: MAJOR. All principles were replaced or redefined from explicit user input, and
the former "Real-Time Resilience" principle was removed (it conflicts with the static,
precomputed architecture).

Modified principles (old → new):
- I. Decision-First Design → removed (not in the adopted principle set)
- II. Data Integrity & Provenance → replaced by II. Raw Data Isolation and
  III. Versioned Data Contract
- III. Explainable Analytics → replaced by I. Pipeline Owns All Computation
- IV. Real-Time Resilience → removed (live feeds and 5-second update targets are incompatible
  with a static, precomputed site)
- V. Simplicity & Demo-Readiness → redefined as VII. Build Only What the Spec Asks

Added principles:
- IV. Static Frontend, No Server, No Secrets
- V. Tremor for Structure, frontend-design for Styling
- VI. Tested Pipeline, Gated Deploys

Added sections: none (sections retitled and rewritten to match the new principles)
- Technology & Design Constraints → Technology Stack & Repository Layout
- Development Workflow & Quality Gates → Development Workflow & Quality Gates (rewritten)

Removed sections: none

Deferred items / follow-up TODOs:
- docs/data-contract.md, data/raw/, scripts/ and the GitHub Actions workflow do not exist yet;
  the constitution requires them but they are created by feature work, not by this amendment.
- Ratification date kept at 2026-12-19 (first adoption).
-->

# BenchIQ Constitution

BenchIQ is an NBA bench decision dashboard built for a sports analytics competition.

## Core Principles

### I. Pipeline Owns All Computation

All calculations MUST happen in a Python 3.11 data pipeline. The frontend MUST only display
precomputed data.

- Metrics, aggregations, rankings, and recommendations MUST be computed in the pipeline and
  written to its output files.
- Frontend code MUST NOT derive new statistics; it is limited to presentation logic (formatting,
  sorting, filtering, and selecting what to show).

**Rationale**: One place for analytics keeps results consistent, testable in Python, and
reproducible.

### II. Raw Data Isolation

The pipeline MUST read raw input data only from `data/raw/`.

- No pipeline stage may fetch data from the network or read raw input from any other path.
- Proof-of-concept sample data MUST be produced by a separate script in `scripts/` that writes
  into `data/raw/`. That script is NOT part of the pipeline, and pipeline code MUST NOT import it
  or call it.

**Rationale**: A single, explicit input location makes runs reproducible and lets sample data be
swapped for real data without changing the pipeline.

### III. Versioned Data Contract

Pipeline output MUST follow a versioned data contract documented in `docs/data-contract.md`.

- Every output file MUST include a top-level `schema_version` field.
- Any change to output structure or field meaning MUST update `docs/data-contract.md` and the
  `schema_version` in the same change.
- The frontend MUST code against the contract, not against undocumented fields.

**Rationale**: The contract is the only interface between pipeline and frontend; versioning it
keeps the two in step.

### IV. Static Frontend, No Server, No Secrets

The frontend MUST be a React + Vite static build deployed to GitHub Pages via GitHub Actions.

- The project MUST NOT contain server code (no API servers, serverless functions, or backend
  runtime).
- The repository MUST NOT contain secrets (API keys, tokens, credentials) in any committed file.
- Everything the deployed site needs MUST be present in the static build output.

**Rationale**: A static site is free to host, simple to deploy, and has no runtime attack surface.

### V. Tremor for Structure, frontend-design for Styling

UI MUST be built from Tremor components.

- frontend-design guidance MUST be applied only through Tremor theming and the Tailwind config,
  not by replacing or restructuring Tremor components.
- On conflicts, Tremor wins on structure (components, layout, composition) and frontend-design
  wins on styling (color, typography, spacing, visual tone).

**Rationale**: Tremor gives a consistent, proven dashboard structure; scoping visual design to
theming keeps styling distinctive without forking components.

### VI. Tested Pipeline, Gated Deploys

Every pipeline stage MUST have pytest tests.

- A new or changed pipeline stage MUST NOT merge without tests that cover it.
- The GitHub Actions workflow MUST run the pytest suite before deploying, and a failing test MUST
  block deployment.

**Rationale**: The dashboard is only as trustworthy as the numbers it shows; tests are the gate
that keeps bad numbers off the published site.

### VII. Build Only What the Spec Asks

Implementation MUST be limited to what the active spec requires.

- No extra features, speculative abstractions, or "nice to have" additions beyond the spec.
- Anything not in the spec MUST be proposed by updating the spec first, not by adding it during
  implementation.

**Rationale**: A fixed competition deadline rewards a focused, finished product over a broad,
unfinished one.

## Technology Stack & Repository Layout

- **Pipeline**: Python 3.11, tested with pytest.
- **Frontend**: React + Vite, Tremor components, Tailwind CSS (theming per Principle V).
- **Hosting & CI/CD**: GitHub Pages, deployed by GitHub Actions.
- **Required locations**:
  - `data/raw/`: the only raw input for the pipeline (Principle II).
  - `scripts/`: standalone utilities such as the sample-data generator; not pipeline code.
  - `docs/data-contract.md`: the pipeline-to-frontend contract (Principle III).

## Development Workflow & Quality Gates

- **Spec-driven flow**: Features follow the Spec Kit sequence: specify → (clarify) → plan →
  tasks → implement. Each plan MUST include a Constitution Check against these principles.
- **Merge criteria**: A change merges only if the pytest suite passes, the frontend builds, and
  any output-structure change is reflected in `docs/data-contract.md` with a bumped
  `schema_version`.
- **Deploy gate**: Deployment to GitHub Pages happens only from CI after tests pass
  (Principle VI).

## Governance

- This constitution supersedes other project practices. Where a spec, plan, or task conflicts
  with it, the constitution wins until it is formally amended.
- **Amendments**: Made via `/speckit-constitution` (or a direct edit) in a pull request stating
  the change, its rationale, and its impact on in-flight specs or plans. Amendments take effect
  when merged to `main`.
- **Versioning policy** (semantic versioning):
  - MAJOR: removal or backward-incompatible redefinition of a principle or governance rule.
  - MINOR: a new principle or section, or materially expanded guidance.
  - PATCH: clarifications, wording, typo fixes, and non-semantic refinements.
- **Compliance review**: Every plan's Constitution Check and every pull request review MUST
  confirm compliance. Any justified violation MUST be recorded in the plan's Complexity Tracking
  table with the simpler alternative that was rejected and why.

**Version**: 2.0.0 | **Ratified**: 2026-12-19 | **Last Amended**: 2026-12-19
