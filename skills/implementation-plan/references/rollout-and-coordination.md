# Rollout and cross-service coordination

## Cross-service work

When a change spans multiple services or repositories:

- Keep each service's implementation details inside its own service plan.
- Link to the coordinating initiative (if one exists) and related service plans
  in metadata or `Dependencies`.
- Do not duplicate another service's internal implementation steps inside this
  plan; document only the shared contract, ordering constraint, and
  compatibility boundary.

## Rollout and compatibility (conditional)

Include `Rollout and operational considerations` only when the change affects
live contracts, schemas, or deployment order:

- **Deployment order:** State which service or schema change must deploy first.
- **Compatibility window:** State how old and new versions coexist safely during
  rollout.
- **Observability:** Reference only existing logging, metrics, or error signals
  supported by the service (do not add unrequested telemetry plumbing).
- **Rollback:** State whether reverting the deployment is safe and note any
  persistence or contract constraints.
