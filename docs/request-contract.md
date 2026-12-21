# Offline build request contract

The initial CLI implements planning only. It does not execute any upstream script, fetch source, provision a worker, or create an artifact.

## Request

A request uses `linux-distro-build-request.v1`:

```json
{
  "schema_version": "linux-distro-build-request.v1",
  "target": {
    "distro": "debian",
    "release": "trixie",
    "architecture": "amd64"
  },
  "profile": "headless-minimal",
  "use_prefix": true
}
```

Required target fields are non-empty strings. When `use_prefix` is true, the requested target distro/release/architecture must be supported by an implemented Prefix adapter. A Prefix adapter is distro-native; the common planner does not assume Gentoo Prefix or Portage. If the adapter is absent or unqualified, the result must remain blocked/unsupported rather than silently falling back to Gentoo or changing only the artifact label.

The planner validates request structure and the source lock, then emits a deterministic plan. This initial version does not claim that the requested target is supported or qualified by the upstream stage3 or Prefix projects; capability discovery and target-matrix validation are follow-up work.

## CLI

From a checkout:

```bash
PYTHONPATH=src python -m linux_distro_build_engine.cli plan --request request.json
```

Or provide JSON on standard input:

```bash
cat request.json | PYTHONPATH=src python -m linux_distro_build_engine.cli plan
```

Use `--source-lock path/to/source-lock.json` to select a source lock. The default is the repository-root `source-lock.json`.

## Result

A successful planning result has `status: planned` and `execution_available: false`. The plan records the stage3 source revision, optional distro-native Prefix step, and separate recovery/OTA downstream lanes. A plan is not a build, qualification, release, or authorization.
