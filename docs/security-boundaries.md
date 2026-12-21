# Security and execution boundaries

## Stage3 isolation

The stage3 project documents root-required bootstrap operations and cross-architecture support using host facilities such as QEMU/binfmt. The engine must not execute those operations directly on a developer, CI controller, or production host.

A future stage3 worker must be disposable and isolated, with:

- an explicit, validated workspace and output directory;
- no host home directory, SSH agent, cloud credentials, or FSA credentials mounted;
- bounded CPU, memory, disk, process count, and wall-clock time;
- a declared network policy and pinned repositories/bootstrap inputs;
- controlled mounts and no access to host block devices;
- cleanup and failure-path tests;
- artifact digest and provenance generation after worker exit.

## Prefix

The Prefix adapter must pin the stage3 input digest and all Prefix bootstrap inputs, including scripts, patches, repository snapshots, and toolchain identity. Mutable URLs and unqualified latest releases are prohibited in reproducible build plans.

## Recovery

Recovery builds are a separate target family. They must not repair disks, alter boot entries, or perform installed-system recovery as a side effect of normal build or validation. Secure Boot signing keys must remain outside ordinary build workers; signing requires a separately authorized signing service and policy.

## OTA

OTA integration is downstream of artifact qualification. Before any rollout, the OTA project requires a dedicated security review covering metadata authenticity, anti-replay/version policy, rollback, atomic update behavior, bootloader integration, client privilege boundaries, key custody, and failure recovery.

## Explicitly gated operations

The following are not part of ordinary build or CI validation: signing, release creation, artifact publication, mirror propagation, OTA channel activation, device flashing, installed-system repair, production deployment, and rollout. Each requires its own authorization and evidence.
