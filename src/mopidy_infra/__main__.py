"""Pulumi program for the infrastructure of the Mopidy project."""

import pulumi

from mopidy_infra import github_repos, mopidy_com, pulumi_state

config = pulumi.Config()
cloudflare_account_id = config.require("cloudflare-account-id")

pulumi_state.create(cloudflare_account_id=cloudflare_account_id)
mopidy_com.create(cloudflare_account_id=cloudflare_account_id)
github_repos.create()
