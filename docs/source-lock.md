# Source lock and dependency policy

## Locked foundation revisions

The following commits were observed on the upstream repositories' `main` branches during initial repository inspection. They are recorded as an initial integration baseline, not as proof that the projects are already compatible or qualified.

| Component | Repository | Ref | Commit |
|---|---|---|---|
| Stage3 | `Interested-Deving-1896/linux-distro-stage3` | `main` | `2bb77f37264a5d38e80e1cedd1a3eccbcc782740` |
| Distro-native Prefix | `Interested-Deving-1896/linux-distro-prefix` | `main` | `e8fbdcb9470dadb8143a9493c8840510d3631765` |
| Recovery | `Interested-Deving-1896/linux-distro-recovery` | `main` | `4de8e4d3dbcaf0fa5f4410f05f44fd37cd4c1a9c` |
| OTA | `Interested-Deving-1896/linux-over-the-air` | `main` | `19b011b8442bb3e92b937be6163f125a8c3657e3` |

Before implementation consumes any source, automation must verify that each commit still resolves in the named repository and that the checked-out source matches the lock. Moving tags and `releases/latest` are not acceptable source identities.

## License and provenance

The observed GitHub metadata reports GPL-3.0 for stage3 and OTA, MIT for Prefix, and NOASSERTION for recovery. Recovery's repository README currently uses the project name `penguins-recovery`. The actual license text, file-level notices, transitive dependencies, and redistribution permissions must be reviewed before copying, vendoring, or redistributing any source or binary.

Until that review is complete:

- consume source repositories as separately maintained projects;
- do not copy their implementation into this repository;
- preserve source URL, commit, license metadata, and generated artifact digests;
- do not claim the combined engine has a settled SPDX license.

## Lock updates

A lock update must be a reviewed change that records the old and new commit, reason, source diff summary, license impact, adapter compatibility evidence, and test results. No automated floating-branch update may silently alter a build input.
