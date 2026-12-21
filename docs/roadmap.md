# Roadmap

Proposals, not promises. Prioritize based on actual issue reports.

- [x] Perform an initial [independent real-world catalog evaluation](real-world.md).
- [ ] Expand evaluation to other projects and verify framework-specific findings.
- [ ] Research framework-specific ICU and plural compatibility; write fixtures
  before expanding syntax.
- [ ] Add configurable ignored paths and namespace mapping if requested.
- [ ] Consider a SARIF output mode for native CI code scanning.
- [ ] Document integrations from users who consent to being referenced.

## Maintainer process

Triage genuine issues by reproducibility and severity. File issues only for
specific known gaps or reproducible bugs. Review genuine contributions in
public PRs, write regression tests for bugs and tag releases when actual
changes warrant them. Record adoption evidence only when independently
verifiable (e.g. dependent repos, package downloads, or user-provided links).
