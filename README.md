# Mopidy project infrastructure as code

## Setup

You need [mise](https://mise.jdx.dev/). It installs the other tools, including
uv:

```sh
mise trust
mise install
```

## Conventions

- mise pins the tools in `.mise/config.toml`. uv pins the Python packages in
  `uv.lock`.
- mise and uv do not use versions that are less than 3 days old. Pin only
  versions that are older than 3 days, also for GitHub Actions.
- Run `mise run lint` before you push. The CI workflow runs the same tasks.

## CI image

The CI workflows of Mopidy and the extensions run in a Docker image from this
repo. See [`ci-image/README.md`](ci-image/README.md).

## License

This repo is licensed under the [Apache License, Version 2.0](LICENSE).
