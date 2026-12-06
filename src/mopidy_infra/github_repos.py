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

    Each repo posts its pushes to the topic with the repo name in the Zulip
    stream "github".
    """
    project_repos = [
        GitHubRepo(
            "mopidy",
            description="Mopidy is an extensible music server written in Python",
            homepage_url="https://mopidy.com",
            topics=["mopidy", "music-player", "python"],
            allow_auto_merge=True,
        ),
        GitHubRepo(
            "mopidy-alsamixer",
            description="Mopidy extension for ALSA volume control",
            homepage_url="https://mopidy.com/ext/alsamixer/",
            topics=["alsa", "mopidy", "mopidy-mixer", "python"],
            delete_branch_on_merge=False,
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-api-explorer",
            description="Mopidy extension which lets you explore the JSON-RPC API.",
        ),
        GitHubRepo(
            "mopidy-beets",
            description="Mopidy extension for playing music from a Beets collection",
            homepage_url="https://mopidy.com/ext/beets/",
            topics=["beets", "mopidy", "mopidy-backend", "python"],
        ),
        GitHubRepo(
            "mopidy-ext-template",
            description="Copier template for creating a Mopidy extension",
            homepage_url="https://docs.mopidy.com/latest/extensiondev/",
            topics=["copier-template", "mopidy", "python"],
            delete_branch_on_merge=False,
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-local",
            description=(
                "Mopidy extension for playing music from your local music archive"
            ),
            homepage_url="https://mopidy.com/ext/local/",
            topics=["mopidy", "mopidy-backend", "python"],
        ),
        GitHubRepo(
            "mopidy-mpd",
            description="Mopidy extension for controlling playback from MPD clients",
            homepage_url="https://mopidy.com/ext/mpd/",
        ),
        GitHubRepo(
            "mopidy-mpris",
            description=(
                "Mopidy extension for controlling Mopidy through the MPRIS D-Bus "
                "interface"
            ),
            homepage_url="https://mopidy.com/ext/mpris/",
            topics=["mopidy", "mopidy-frontend", "mpris", "python"],
            delete_branch_on_merge=False,
        ),
        GitHubRepo(
            "mopidy-nad",
            description=(
                "Mopidy extension for controlling volume using an external NAD "
                "amplifier"
            ),
            homepage_url="https://mopidy.com/ext/nad/",
            topics=["mopidy", "mopidy-mixer", "python"],
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-orfradio",
            description=(
                "Mopidy extension to access the Austrian ORF radio stations' "
                "livestreams and 7 day archives"
            ),
            homepage_url="https://mopidy.com/ext/orfradio/",
            topics=["mopidy", "mopidy-backend", "radio"],
        ),
        GitHubRepo(
            "mopidy-pandora",
            description="A Mopidy extension for playing music from Pandora.",
            homepage_url="https://mopidy.com/ext/pandora/",
            topics=["mopidy", "pandora", "python"],
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-scrobbler",
            description=(
                "Mopidy extension for scrobbling played tracks to Last.fm or Libre.fm"
            ),
            homepage_url="https://mopidy.com/ext/scrobbler/",
            topics=["lastfm", "mopidy", "mopidy-frontend", "python"],
            delete_branch_on_merge=False,
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-soundcloud",
            description="Mopidy extension for playing music from SoundCloud",
            homepage_url="https://mopidy.com/ext/soundcloud/",
            topics=["mopidy", "mopidy-backend", "python", "soundcloud"],
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-spotify",
            description="Mopidy extension for playing music from Spotify",
            homepage_url="https://mopidy.com/ext/spotify/",
            topics=["mopidy", "mopidy-backend", "python", "spotify"],
            has_discussions=True,
            has_projects=True,
        ),
        GitHubRepo(
            "mopidy-tunein",
            description="Mopidy extension for playing music from TuneIn",
            homepage_url="https://mopidy.com/ext/tunein/",
            delete_branch_on_merge=False,
        ),
        GitHubRepo(
            "mopidy.js",
            description=(
                "JavaScript library for controlling a Mopidy music server over a "
                "WebSocket from browsers or Node.js. This is the foundation of "
                "Mopidy web clients."
            ),
            homepage_url="https://mopidy.com",
            topics=["javascript", "json-rpc", "mopidy", "websockets"],
            has_projects=True,
        ),
    ]
    other_repos = [
        GitHubRepo(
            "apt",
            description="The Mopidy APT repository of Debian/Ubuntu packages.",
            homepage_url="https://apt.mopidy.com",
            topics=["apt", "debian", "raspbian", "ubuntu"],
            pages_cname="apt.mopidy.com",
        ),
        GitHubRepo(
            "gst-plugins-rs-build",
            description="Compile and package gst-plugin-rs plugins",
            delete_branch_on_merge=False,
        ),
        GitHubRepo(
            "homebrew-mopidy",
            description="Homebrew formulas for Mopidy and Mopidy extensions",
            homepage_url="https://mopidy.com",
            topics=["homebrew", "mopidy", "tap"],
            delete_branch_on_merge=False,
            has_projects=True,
        ),
        GitHubRepo(
            "infra",
            description="Mopidy project infrastructure as code",
            homepage_url="https://mopidy.com",
            delete_branch_on_merge=False,
        ),
        GitHubRepo(
            "website",
            description="The Mopidy project's website, excluding docs",
            homepage_url="https://mopidy.com",
            has_projects=True,
            pages_cname="mopidy.com",
        ),
        GitHubRepo(
            "workspace",
            description="Experimental development workspace using uv",
            allow_auto_merge=True,
        ),
    ]

    for repo in project_repos:
        _add_project_rulesets(repo)
    for repo in other_repos:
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
    create the branches that the release and Dependabot workflows use.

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
            "refs/heads/dependabot/**",
        ],
        rules={"creation": True},
    )


def _add_other_rulesets(repo: GitHubRepo) -> None:
    """Add the ruleset for the other repos.

    Nobody can delete or force push to the default branch.
    """
    repo.add_ruleset(
        "Protect main",
        includes=["~DEFAULT_BRANCH"],
        rules={"deletion": True, "non_fast_forward": True},
    )
