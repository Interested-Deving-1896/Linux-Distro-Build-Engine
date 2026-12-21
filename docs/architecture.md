# Architecture

## Mission

Provide a single, distro-agnostic orchestration boundary for Linux rootfs construction and downstream artifact lanes while preserving the ownership and release lifecycle of each foundation project.

## Component ownership

1. **Planner and profile resolver (this repository):** validates requests, resolves distro/release/architecture/profile, checks capability declarations, and emits a deterministic plan.
2. **Stage3 adapter:** invokes `linux-distro-stage3` only inside a disposable worker with a constrained workspace, resource limits, explicit network policy, and no ambient host credentials.
3. **Prefix adapter:** optionally consumes a verified stage3 artifact and runs `linux-distro-prefix` with immutable bootstrap inputs. It must not fetch an unpinned mutable bootstrap script.
4. **BDFS integration:** accepts verified build outputs and provenance, then performs filesystem/image composition and wider qualification through BDFS-owned contracts.
5. **Recovery adapter:** treats `linux-distro-recovery` as a distinct artifact family with its own profiles, boot-mode validation, and license review.
6. **OTA adapter:** integrates `linux-over-the-air` only after an artifact has passed its required qualification. Build completion must never publish a channel or initiate a device update.

## Pipeline

```text
request
  -> schema validation
  -> profile and capability resolution
  -> immutable source lock verification
  -> deterministic build plan
  -> isolated stage3 worker
  -> rootfs artifact + digest + provenance
  -> optional Prefix lane
  -> BDFS composition and qualification
  -> [separate] recovery lane
  -> [separate] signing and publication gates
  -> [separate] OTA channel and device rollout gates
```

## Artifact states

The engine must distinguish at least: planned, built, digest-verified, provenance-recorded, profile-qualified, image-qualified, recovery-qualified, signed, published, OTA-staged, OTA-released, and device-deployed. State transitions require explicit evidence; no state is implied by a previous stage.

## Adapter contract

Each adapter must declare:

- adapter name and contract version;
- upstream repository and immutable commit;
- supported distro, release, architecture, and profile capabilities;
- inputs and output artifact types;
- required privileges, network access, disk, memory, CPU, and timeout;
- host side effects and cleanup behavior;
- deterministic/reproducibility limitations;
- test fixtures and qualification evidence.

Adapters return structured results and never infer success from process exit status alone. Outputs are validated, hashed, and accompanied by provenance before downstream consumption.

## Source ownership

Upstream repositories remain the source of truth for their own code and release processes. This engine stores references and adapters, not copied upstream implementations. Any future vendoring, fork consolidation, or ownership transfer requires a separate decision and license review.
