# Spec Delta

## Purpose

Define a reproducible local environment and shared technical contracts so feature teams and independent evaluators execute the same application, seed, tests, and acceptance flow.

## ADDED Requirements

### Requirement: Clean-clone lifecycle commands
The project SHALL provide documented commands that build and start the complete environment, stop every project service and release its ports, and run all gates with a failing exit code on any failure.

#### Scenario: Start from a clean clone
- **WHEN** an evaluator runs the documented start command in a clean clone with Docker available
- **THEN** the database is ready, migrations and seed have run, the web service and its health check are reachable without a host Python installation, and partner API routes remain the responsibility of F06

#### Scenario: Stop the environment
- **WHEN** an evaluator runs the documented stop command
- **THEN** project containers stop and project ports no longer respond

### Requirement: Repeatable seeded environment
The project SHALL provide a rerunnable seed that creates two organizers, one participant, and a local partner API key without duplicating or corrupting records.

#### Scenario: Seed twice
- **WHEN** the seed is run twice against the same environment
- **THEN** the same local identities and partner credential remain usable without duplicate accounts

### Requirement: Shared integration contracts
The project SHALL document stable contracts for actors, event and ticket identifiers, ticket and event states, money in integer cents, purchase creation, payment dispatch, and status transitions before dependent features are implemented.

#### Scenario: Parallel feature starts
- **WHEN** two feature branches begin in the same wave
- **THEN** their implementers can use the published contracts without independently redefining shared fields, states, or service boundaries

### Requirement: Container-only runtime and verification
The project SHALL run application runtimes, dependencies, migrations, seeds, lint, and automated tests in Docker containers, while supporting the evaluator's Linux or macOS Docker environment.

#### Scenario: Run gates without host Python
- **WHEN** the evaluator invokes the documented gates command on a supported host with Docker and Git
- **THEN** lint and tests execute in containers and the command exits nonzero if any gate fails

### Requirement: Project entrypoint for agents
The repository SHALL provide a root AGENTS.md that maps features and artifacts and states operating commands, handoff responsibilities, scope limits, and evidence rules.

#### Scenario: New agent joins
- **WHEN** an implementer or evaluator opens the repository
- **THEN** AGENTS.md identifies the relevant feature artifacts, commands, contracts, and role restrictions

### Requirement: Delivery documentation map
The README SHALL document clean-clone start/stop/gates commands, product/API addresses, local seed credentials, feature artifact locations, architecture decisions, and actual parallel-wave PR links.

#### Scenario: Evaluator follows README
- **WHEN** an evaluator uses only the README from a clean clone
- **THEN** all required commands and artifact locations are discoverable, and PR/credential sections contain only real links and local fake credentials

### Requirement: Project state and independent evaluation records
The project state file SHALL reflect real feature lifecycle and latest evaluation metadata; independent reports SHALL record evidence by contract item and remain unchanged after their creating commit.

#### Scenario: Feature has not yet been evaluated
- **WHEN** project state is initialized before implementation
- **THEN** evaluation fields are null and no feature is falsely marked approved or completed

#### Scenario: Evaluation is committed
- **WHEN** an independent evaluator finishes a feature contract
- **THEN** each item has actual evidence and verdict, and later corrections create a new report file rather than altering the committed one
