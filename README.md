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

## Renovate

The Renovate app updates the dependencies of the repos. The repos extend the
shared presets in [`renovate/`](renovate/), with `github>` so that the presets
also work for repos on other platforms:

```json
{ "extends": ["github>mopidy/infra//renovate/base"] }
```

- `base.json`: the policy for all repos.
- `linters.json`: ruff and ty. A new release of a linter can change which code
  passes CI, so the projects pin exact versions. The versions must be the same
  in all projects, because the projects share the venv of the uv workspace.
- `ext.json`: the extensions that are made from `mopidy-ext-template`. It does
  not extend `base.json`, so that extensions outside the Mopidy org can use it.

The app is installed on selected repos only. When a repo has a Renovate
config, add the repo to the installation of the app.

## Pulumi

[Pulumi](https://www.pulumi.com/) manages the shared infrastructure of the
project. The state is in the R2 bucket `mopidy-pulumi-state` in the Mopidy
Cloudflare account.

`mise run pulumi` gets the secrets from the 1Password Environment
`mopidy-infra`. You need access to it, and the
[1Password CLI](https://developer.1password.com/docs/cli/) 2.41.0 or later
with the desktop app integration. You also need the
[GitHub CLI](https://cli.github.com/), logged in as an owner of the `mopidy`
GitHub org.

```sh
mise run pulumi preview
```

### Changes

1. Make the change on a branch, and run `mise run pulumi preview`.
2. Open a pull request with the preview output. The code owners review it.
3. After the merge, run `mise run pulumi up` from `main`.

### GitHub repos

Pulumi manages the repos of the `mopidy` GitHub org: the description,
homepage, topics, access, merge settings, features, rulesets, Dependabot, and
GitHub Pages. It creates new repos. Each repo posts its pushes to the Zulip
stream `github`, in a topic with the name of the repo.

Forks only keep our patches in a public place. They have no issues, Dependabot
alerts, or Zulip posts, and they do not use Renovate.

In the other repos, Dependabot alerts are on. In all repos, Dependabot security
updates are off, because Renovate makes the updates.

Private vulnerability reporting is on. The GitHub provider does not support
this setting, so Pulumi turns it on with `gh api` when it adds a repo. Pulumi
does not see later changes to the setting on GitHub.

The core developers are owners of the org, so they have admin access to all
repos. To give an extension maintainer write access to a repo, add the GitHub
username to `maintainers` of the repo in `src/mopidy_infra/github_repos.py`.
Pulumi removes all other users and teams from the repos. See the
[maintenance policy](https://docs.mopidy.com/latest/about/maintainers/).

Pulumi does not manage these:

- The owners and members of the org.
- The "Required checks" ruleset of each repo. The maintainers of a repo change
  the checks when the repo is ready, for example for a new Python version.
- Archived repos. GitHub rejects changes to them.

Pulumi never deletes a repo. Before you archive or delete a repo on GitHub,
remove it from Pulumi:

1. Run `mise run pulumi state unprotect '<urn of the repo>'`.
2. Remove the repo from `src/mopidy_infra/github_repos.py`.
3. Run `mise run pulumi up`. It deletes the rulesets, Pages setup, and
   webhook of the repo, and removes the repo from the state only.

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

3. In the `mopidy` GitHub org, create a GitHub App:
   - Webhook: not active.
   - Repository permissions: Administration, Pages, and Webhooks: Read and
     write.
   - Organization permissions: Members: Read-only.
   - Installation: only on this account.

   Generate a private key, and install the app on all repos of the org.

4. Create the 1Password Environment `mopidy-infra` with these variables:
   - `CLOUDFLARE_API_TOKEN`: the token.
   - `R2_ACCESS_KEY_ID`: the ID of the token.
   - `R2_SECRET_ACCESS_KEY`: the SHA-256 hash of the token, from
     `printf %s "$TOKEN" | shasum -a 256`.
   - `GITHUB_APP_ID`: the ID of the GitHub App.
   - `GITHUB_APP_INSTALLATION_ID`: the ID of the installation, from the URL
     of the installation settings.
   - `GITHUB_APP_PEM_BASE64`: the private key as base64, from
     `base64 -i <key>.pem | tr -d '
'`. The Environment changes line breaks
     to spaces.
   - `ZULIP_API_KEY`: the API key of the Zulip bot that posts the pushes.
   - `PULUMI_CONFIG_PASSPHRASE`: a new random passphrase.

5. Create the stack, and import the bucket:

   ```sh
   mise run pulumi stack init prod
   mise run pulumi config set cloudflare-account-id <account-id>
   mise run pulumi config set github:owner mopidy
   mise run pulumi import cloudflare:index/r2Bucket:R2Bucket pulumi-state \
       '<account-id>/mopidy-pulumi-state/default' --generate-code=false
   ```

   Then add `github:appAuth: {}` under `config` in `Pulumi.prod.yaml`. The
   empty value makes the GitHub provider read the `GITHUB_APP_*` variables.

## License

This repo is licensed under the [Apache License, Version 2.0](LICENSE).
