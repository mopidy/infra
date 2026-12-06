"""A GitHub repo with its rulesets."""

import re
lazy from collections.abc import Sequence

import pulumi
import pulumi_github as github

# Pulumi manages the description, homepage, topics, merge settings, and
# features of the repos. Changes to other repo settings in the GitHub UI do not
# cause a diff.
UNMANAGED_REPO_FIELDS = [
    "allow_forking",
    "archive_on_destroy",
    "auto_init",
    "etag",
    "fork",
    "gitignore_template",
    "has_downloads",
    "ignore_vulnerability_alerts_during_read",
    "is_template",
    "license_template",
    "pages",  # RepositoryPages manages Pages.
    "private",
    "security_and_analysis",
    "source_owner",
    "source_repo",
    "squash_merge_commit_message",
    "squash_merge_commit_title",
    "template",
    "vulnerability_alerts",  # RepositoryVulnerabilityAlerts manages the alerts.
    "web_commit_signoff_required",
]


class GitHubRepo(pulumi.ComponentResource):
    """A public repo in the GitHub org, with merge commits only.

    Pulumi creates the repo if it does not exist. Pulumi never deletes a repo:
    removal from the code only removes it from the state.
    """

    def __init__(  # noqa: PLR0913
        self,
        name: str,
        *,
        description: str,
        homepage_url: str | None = None,
        topics: Sequence[str] = (),
        pages_cname: str | None = None,
        opts: pulumi.ResourceOptions | None = None,
    ) -> None:
        """Create the repo.

        With `pages_cname`, GitHub Pages publishes the root of the `main`
        branch at that domain, with HTTPS only.
        """
        super().__init__("github:Repo", name, {}, opts)
        self.repo = github.Repository(
            name,
            name=name,
            description=description,
            homepage_url=homepage_url,
            topics=list(topics),
            visibility="public",
            allow_merge_commit=True,
            allow_squash_merge=False,
            allow_rebase_merge=False,
            allow_auto_merge=True,
            allow_update_branch=True,
            delete_branch_on_merge=True,
            merge_commit_title="MERGE_MESSAGE",
            merge_commit_message="PR_TITLE",
            has_issues=True,
            has_wiki=False,
            has_discussions=False,
            has_projects=False,
            opts=pulumi.ResourceOptions(
                parent=self,
                protect=True,
                retain_on_delete=True,
                ignore_changes=UNMANAGED_REPO_FIELDS,
            ),
        )
        # Dependabot alerts show the vulnerable dependencies. Renovate makes the
        # updates, so Dependabot security updates are off.
        github.RepositoryVulnerabilityAlerts(
            name,
            repository=self.repo.name,
            enabled=True,
            opts=pulumi.ResourceOptions(parent=self),
        )
        github.RepositoryDependabotSecurityUpdates(
            name,
            repository=self.repo.name,
            enabled=False,
            opts=pulumi.ResourceOptions(parent=self),
        )
        if pages_cname is not None:
            github.RepositoryPages(
                name,
                repository=self.repo.name,
                build_type="legacy",
                source={"branch": "main", "path": "/"},
                cname=pages_cname,
                https_enforced=True,
                opts=pulumi.ResourceOptions(parent=self),
            )
        self.register_outputs({})

    def add_webhook(
        self,
        name: str,
        *,
        url: pulumi.Input[str],
        events: Sequence[str],
    ) -> github.RepositoryWebhook:
        """Add an active webhook that posts JSON to `url`."""
        return github.RepositoryWebhook(
            f"{self._name}-{name}",
            repository=self.repo.name,
            active=True,
            events=list(events),
            configuration={"url": url, "content_type": "json", "insecure_ssl": False},
            opts=pulumi.ResourceOptions(parent=self),
        )

    def add_ruleset(
        self,
        name: str,
        *,
        includes: Sequence[str],
        excludes: Sequence[str] = (),
        rules: github.RepositoryRulesetRulesArgsDict,
        bypass_actors: Sequence[github.RepositoryRulesetBypassActorArgsDict] = (),
    ) -> github.RepositoryRuleset:
        """Add an active ruleset for the branches that match `includes`."""
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        return github.RepositoryRuleset(
            f"{self._name}-{slug}",
            repository=self.repo.name,
            name=name,
            target="branch",
            enforcement="active",
            conditions={
                "ref_name": {"includes": list(includes), "excludes": list(excludes)},
            },
            bypass_actors=list(bypass_actors),
            rules=rules,
            opts=pulumi.ResourceOptions(parent=self),
        )
