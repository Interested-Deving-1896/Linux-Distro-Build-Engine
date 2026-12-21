# Linux Distro Build Engine

An agnostic, profile-driven orchestration layer for building, validating, and handing off Linux distribution artifacts.

This repository is the standalone integration and control plane for the BDFS OS Build Engine. It composes independently maintained foundation projects through versioned adapters; it does not absorb or replace them.

## Foundation projects

| Project | Responsibility | Integration stage |
|---|---|---|
| [linux-distro-stage3](https://github.com/Interested-Deving-1896/linux-distro-stage3) | Distro-specific stage3/rootfs bootstrap through a shared multi-distro contract | Primary bootstrap backend |
| [linux-distro-prefix](https://github.com/Interested-Deving-1896/linux-distro-prefix) | Distro-agnostic Prefix construction; each target distro uses its own adapter and native bootstrap/package model | Optional distro-native environment lane |
| [linux-distro-recovery](https://github.com/Interested-Deving-1896/linux-distro-recovery) | Recovery images, UKIs, and recovery utilities | Separate recovery artifact lane |
| [linux-over-the-air](https://github.com/Interested-Deving-1896/linux-over-the-air) | OTA client/server/update engine | Post-qualification delivery lane |

## Design principles

- Keep upstream projects independently maintained and consume them through explicit adapters.
- Stage3 and Prefix are both distro-agnostic orchestration contracts with distro-specific implementations; neither may assume Gentoo is the universal target.
- A Prefix request must select a real adapter for the requested distro/release/architecture. The target selection must affect the actual construction backend and output manifest, not just labels or filenames.
- Gentoo Prefix/Portage may remain one optional adapter/profile, never the common engine or a required dependency.
- Pin every source to an immutable commit and record artifact digests and provenance.
- Resolve a target/profile into a deterministic build plan before executing anything.
- Run privileged or host-mutating bootstrap operations only in disposable, isolated workers.
- Treat recovery, signing, publication, OTA rollout, device flashing, and production activation as separate gated operations.
- Never infer that a successful stage3 build qualifies a complete OS image, recovery image, OTA update, or device.
- Keep offline planning and validation usable without network access or privileged host access.

## Architecture

See [docs/architecture.md](docs/architecture.md), [docs/request-contract.md](docs/request-contract.md), [docs/source-lock.md](docs/source-lock.md), and [docs/security-boundaries.md](docs/security-boundaries.md).

## Current implementation status

This repository is in its foundation phase. It contains the integration architecture, source-lock baseline, security boundaries, an offline request planner, and fixture-backed unit tests. The planner emits a deterministic plan only; it does not execute a live distro build, Prefix construction, recovery build, signing, artifact publication, OTA channel update, or device operation. The upstream adapters and isolated build workers are not yet implemented. The existing Prefix upstream implementation is currently Gentoo-specific and must be replaced or extended before any non-Gentoo Prefix target can be claimed.

## Relationship to BDFS and FSA

- **BDFS** owns the wider OS-build framework, artifact lifecycle, filesystem integration, and qualification model.
- **Linux Distro Build Engine** owns Linux distro build orchestration and the adapters/contracts for the four foundation projects.
- **FSA** is the intended repository lifecycle, governance, and synchronization automation layer. FSA integration must respect its authorization gate and must not imply that mirrors, releases, deployments, or protected workflows are authorized.

## License

The engine's own license and dependency compatibility policy must be finalized before redistributing or vendoring upstream code. See [docs/source-lock.md](docs/source-lock.md).
