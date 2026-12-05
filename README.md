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

The CI workflows of Mopidy and the extensions run in the image
`ghcr.io/mopidy/ci`, with `container: ghcr.io/mopidy/ci:latest`. The image has
the Debian packages that the tests need: GStreamer, the build dependencies of
pygobject, and the libraries for extensions such as mopidy-alsamixer. The
workflows install Python with uv.

### Publishing

The [CI image workflow](.github/workflows/ci-image.yml) builds the image from
[`ci-image/Dockerfile`](ci-image/Dockerfile):

- On pull requests, it builds the image and runs the tests of Mopidy and
  mopidy-alsamixer in it.
- On pushes to `main`, every week, and when started by hand, it also pushes
  the image with a dated tag, such as `2026-12-05-3`. Then it runs the steps
  of Mopidy's CI workflow in the dated image. If they pass, it moves the
  `latest` tag to the dated image.

To use a new package in the CI of all projects, change the Dockerfile and
merge the pull request. To get the latest Debian packages now, start the
workflow by hand.

The workflow pushes with the `GITHUB_TOKEN`. In the package settings of
`mopidy/ci` on GitHub, the `mopidy/infra` repository must have the write role
under "Manage Actions access".

### Testing locally

You also need Docker. To build the image as `mopidy-ci:dev` and run tox envs
of a project in it:

```sh
mise run ci-image:test ../mopidy
mise run ci-image:test ../mopidy-alsamixer 3.15 pyright
```

Without tox envs, the test runs `3.13-lowest`, `3.15`, and `docs`. The test
runs on a clone of the project's Git HEAD, so commit the changes you want to
test.

To check if a package is still needed, remove it from the Dockerfile and run
the tests of the projects that could need it.

## License

This repo is licensed under the [Apache License, Version 2.0](LICENSE).
