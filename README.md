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
pygobject, and the libraries for extensions such as mopidy-alsamixer.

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

## Pulumi

[Pulumi](https://www.pulumi.com/) manages the shared infrastructure of the
project. The state is in the R2 bucket `mopidy-pulumi-state` in the Mopidy
Cloudflare account.

`mise run pulumi` gets the secrets from the 1Password Environment
`mopidy-infra`. You need access to it, and the
[1Password CLI](https://developer.1password.com/docs/cli/) 2.41.0 or later
with the desktop app integration.

```sh
mise run pulumi preview
```

### Changes

1. Make the change on a branch, and run `mise run pulumi preview`.
2. Open a pull request with the preview output. The code owners review it.
3. After the merge, run `mise run pulumi up` from `main`.

### Setup from scratch

1. In the Mopidy Cloudflare account, create the R2 bucket
   `mopidy-pulumi-state`, with the location hint Western Europe (WEUR).

2. Create an account API token with these permissions:
   - Account: Workers R2 Storage: Edit
   - All zones in the account:
     - DNS: Edit
     - Dynamic URL Redirects: Edit
     - Email Routing Rules: Edit
     - Zone: Edit
     - Zone Settings: Edit

3. Create the 1Password Environment `mopidy-infra` with these variables:
   - `CLOUDFLARE_API_TOKEN`: the token.
   - `R2_ACCESS_KEY_ID`: the ID of the token.
   - `R2_SECRET_ACCESS_KEY`: the SHA-256 hash of the token, from
     `printf %s "$TOKEN" | shasum -a 256`.
   - `PULUMI_CONFIG_PASSPHRASE`: a new random passphrase.

4. Create the stack, and import the bucket:

   ```sh
   mise run pulumi stack init prod
   mise run pulumi config set cloudflare-account-id <account-id>
   mise run pulumi import cloudflare:index/r2Bucket:R2Bucket pulumi-state \
       '<account-id>/mopidy-pulumi-state/default' --generate-code=false
   ```

## License

This repo is licensed under the [Apache License, Version 2.0](LICENSE).
