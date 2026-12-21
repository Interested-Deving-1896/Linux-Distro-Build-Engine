# Security and execution boundaries

## Stage3 isolation

The stage3 project documents root-required bootstrap operations and cross-architecture support using host facilities such as QEMU/binfmt. The engine must not execute those operations directly on a developer, CI controller, or production host.

A future stage3 worker must be disposable and isolated, with:

- an explicit, validated workspace and output directory;
- no host home directory, SSH agent, cloud credentials, or FSA credentials mounted;
- bounded CPU, memory, disk, process count, and wall-clock time;
- a declared network policy and pinned repositories/bootstrap inputs;
- controlled mounts and no access to host block devices;
- no host package installation, global binfmt registration, or service restart from an adapter;
- cleanup and failure-path tests;
- artifact digest and provenance generation after worker exit.

The current upstream Stage3 script recursively removes its configured rootfs and may install host packages or enable host binfmt handlers. Those behaviors are implementation risks to correct before the engine invokes it. A worker boundary alone does not excuse an unsafe path contract.

## Prefix

The Prefix adapter must pin the stage3 input digest and all distro-specific bootstrap inputs, including scripts, patches, repository snapshots, package metadata, and toolchain identity. Mutable URLs and unqualified latest releases are prohibited in reproducible build plans.

Each Prefix adapter must run inside the same disposable worker boundary and may mutate only its assigned workspace. It must not install packages on the worker host, change host binfmt state, mount host devices, or write to host-global prefix locations. The target distro's package database and ABI semantics must remain intact.

## Recovery

Recovery builds are a separate target family. They must not repair disks, alter boot entries, or perform installed-system recovery as a side effect of normal build or validation. Secure Boot signing keys must remain outside ordinary build workers; signing requires a separately authorized signing service and policy.

## OTA

OTA integration is downstream of artifact qualification. Before any rollout, the OTA project requires a dedicated security review covering metadata authenticity, anti-replay/version policy, rollback, atomic update behavior, bootloader integration, client privilege boundaries, key custody, and failure recovery.

## Explicitly gated operations

The following are not part of ordinary build or CI validation: signing, release creation, artifact publication, mirror propagation, OTA channel activation, device flashing, installed-system repair, production deployment, and rollout. Each requires its own authorization and evidence.
