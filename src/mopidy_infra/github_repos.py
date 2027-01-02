"""The repos of the GitHub org.

Archived repos are not included, because GitHub rejects changes to them.
"""

from urllib.parse import urlencode

import pulumi

from mopidy_infra.components.github import GitHubRepo

# The ID of the built-in repository role "admin".
ADMIN_ROLE_ID = 5


def create(*, zulip_api_key: pulumi.Input[str]) -> None:
    """Create the repos, their rulesets, and their webhooks.

    Each repo, except the forks, posts its pushes to the topic with the repo
    name in the Zulip stream "github".
    """
    project_repos = [
        GitHubRepo(
            "mopidy",
            description="Extensible music server written in Python",
            homepage_url="https://mopidy.com",
            topics=["mopidy", "music-server"],
            pages_cname="docs.mopidy.com",
            # The docs workflow also deploys when a release is published. That
            # workflow run is on the release tag.
            pages_tag_pattern="v*",
        ),
        GitHubRepo(
            "mopidy-alsamixer",
            description="Mopidy extension for ALSA volume control",
            homepage_url="https://mopidy.com/ext/alsamixer/",
            topics=["alsa", "mopidy"],
        ),
        GitHubRepo(
            "mopidy-api-explorer",
            description=(
                "Mopidy extension for exploring the JSON-RPC API in a web browser"
            ),
            topics=["json-rpc", "mopidy"],
        ),
        GitHubRepo(
            "mopidy-beets",
            description=(
                "Mopidy extension for playing music from a Beets library, through "
                "the Beets web plugin"
            ),
            homepage_url="https://mopidy.com/ext/beets/",
            topics=["beets", "mopidy"],
        ),
        GitHubRepo(
            "mopidy-ext-template",
            description="Copier template for creating a Mopidy extension",
            homepage_url="https://docs.mopidy.com/latest/guides/extensiondev/",
            topics=["copier-template", "mopidy"],
        ),
        GitHubRepo(
            "mopidy-local",
            description=(
                "Mopidy extension for playing music from your local music archive"
            ),
            homepage_url="https://mopidy.com/ext/local/",
            topics=["mopidy"],
        ),
        GitHubRepo(
            "mopidy-mpd",
            description="Mopidy extension for controlling Mopidy from MPD clients",
            homepage_url="https://mopidy.com/ext/mpd/",
            topics=["mopidy", "mpd"],
        ),
        GitHubRepo(
            "mopidy-mpris",
            description=(
                "Mopidy extension for controlling Mopidy through the MPRIS D-Bus "
                "interface"
            ),
            homepage_url="https://mopidy.com/ext/mpris/",
            topics=["mopidy", "mpris"],
        ),
        GitHubRepo(
            "mopidy-nad",
            description="Mopidy extension for controlling volume on a NAD amplifier",
            homepage_url="https://mopidy.com/ext/nad/",
            topics=["mopidy", "nad"],
        ),
        GitHubRepo(
            "mopidy-orfradio",
            description=(
                "Mopidy extension for the live streams and 7-day archives of the "
                "Austrian ORF radio stations"
            ),
            homepage_url="https://mopidy.com/ext/orfradio/",
            topics=["mopidy", "orf", "radio"],
            maintainers=["girst"],
        ),
        GitHubRepo(
            "mopidy-pandora",
            description="Mopidy extension for playing music from Pandora",
            homepage_url="https://mopidy.com/ext/pandora/",
            topics=["mopidy", "pandora"],
        ),
        GitHubRepo(
            "mopidy-scrobbler",
            description=(
                "Mopidy extension for scrobbling played tracks to Last.fm or Libre.fm"
            ),
            homepage_url="https://mopidy.com/ext/scrobbler/",
            topics=["lastfm", "librefm", "mopidy", "scrobbling"],
        ),
        GitHubRepo(
            "mopidy-soundcloud",
            description="Mopidy extension for playing music from SoundCloud",
            homepage_url="https://mopidy.com/ext/soundcloud/",
            topics=["mopidy", "soundcloud"],
        ),
        GitHubRepo(
            "mopidy-spotify",
            description="Mopidy extension for playing music from Spotify",
            homepage_url="https://mopidy.com/ext/spotify/",
            topics=["mopidy", "spotify"],
        ),
        GitHubRepo(
            "mopidy-tunein",
            description=(
                "Mopidy extension for playing radio stations and podcasts from TuneIn"
            ),
            homepage_url="https://mopidy.com/ext/tunein/",
            topics=["mopidy", "radio", "tunein"],
        ),
        GitHubRepo(
            "mopidy.js",
            description=(
                "JavaScript library for controlling Mopidy over a WebSocket, from "
                "web browsers and Node.js"
            ),
            homepage_url="https://mopidy.com",
            topics=["json-rpc", "mopidy", "websockets"],
        ),
    ]
    other_repos = [
        GitHubRepo(
            ".github",
            description="Default community health files for the Mopidy project",
            homepage_url="https://mopidy.com",
        ),
        GitHubRepo(
            "apt",
            description=(
                "APT repository with Debian packages of Mopidy and its extensions"
            ),
            homepage_url="https://apt.mopidy.com",
            topics=["apt", "debian", "mopidy", "raspberry-pi"],
            pages_cname="apt.mopidy.com",
        ),
        GitHubRepo(
            "gst-plugins-rs-build",
            description=(
                "Debian packages of GStreamer Rust plugins, such as the Spotify plugin"
            ),
        ),
        GitHubRepo(
            "homebrew-mopidy",
            description="Homebrew formulas for Mopidy and Mopidy extensions",
            homepage_url="https://mopidy.com",
            topics=["homebrew", "homebrew-tap", "mopidy"],
        ),
        GitHubRepo(
            "infra",
            description="Mopidy project infrastructure as code",
            homepage_url="https://mopidy.com",
        ),
        GitHubRepo(
            "website",
            description="The Mopidy project's website, excluding docs",
            homepage_url="https://mopidy.com",
            pages_cname="mopidy.com",
        ),
        GitHubRepo(
            "workspace",
            description="Experimental development workspace using uv",
        ),
    ]
    # The forks only keep our patches in a public place.
    forks = [
        GitHubRepo(
            "gst-plugins-rs",
            description="GStreamer plugins written in Rust",
            has_issues=False,
            dependabot_alerts=False,
        ),
    ]

    for repo in project_repos:
        _add_project_rulesets(repo)
    for repo in [*other_repos, *forks]:
        _add_other_rulesets(repo)
    for repo in [*project_repos, *other_repos]:
        repo.add_webhook(
            "zulip",
            url=pulumi.Output.all(zulip_api_key, repo.repo.name).apply(
                lambda args: _zulip_webhook_url(api_key=args[0], topic=args[1]),
            ),
            events=["push"],
        )


def _zulip_webhook_url(*, api_key: str, topic: str) -> str:
    query = urlencode({"api_key": api_key, "stream": "github", "topic": topic})
    return f"https://mopidy.zulipchat.com/api/v1/external/github?{query}"


def _add_project_rulesets(repo: GitHubRepo) -> None:
    """Add the rulesets for Mopidy, the extensions, and their libraries.

    Changes go through a PR. Admins can push directly. Contributors can only
    create the branches that the release workflow and Renovate use.

    Each repo has its own "Required checks" ruleset that Pulumi does not
    manage, because each repo changes its checks when it is ready, for example
    for a new Python version.
    """
    repo.add_ruleset(
        "Protect main and release branches",
        includes=["~DEFAULT_BRANCH", "refs/heads/release-*"],
        bypass_actors=[
            {
                "actor_id": ADMIN_ROLE_ID,
                "actor_type": "RepositoryRole",
                "bypass_mode": "always",
            },
        ],
        rules={
            "deletion": True,
            "non_fast_forward": True,
            "pull_request": {
                "required_approving_review_count": 0,
                "allowed_merge_methods": ["merge"],
            },
        },
    )
    repo.add_ruleset(
        "Restrict branch creation",
        includes=["~ALL"],
        excludes=[
            "~DEFAULT_BRANCH",
            "refs/heads/release-*",
            "refs/heads/renovate/**",
        ],
        rules={"creation": True},
    )


def _add_other_rulesets(repo: GitHubRepo) -> None:
    """Add the ruleset for the other repos and the forks.

    Nobody can delete or force push to the default branch.
    """
    repo.add_ruleset(
        "Protect main",
        includes=["~DEFAULT_BRANCH"],
        rules={"deletion": True, "non_fast_forward": True},
    )
