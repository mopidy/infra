"""Pulumi program for the infrastructure of the Mopidy project."""

import os

import pulumi

from mopidy_infra import github_repos, mopidy_com, pulumi_state

config = pulumi.Config()
cloudflare_account_id = config.require("cloudflare-account-id")
zulip_api_key = pulumi.Output.secret(os.environ["ZULIP_API_KEY"])

pulumi_state.create(cloudflare_account_id=cloudflare_account_id)
mopidy_com.create(cloudflare_account_id=cloudflare_account_id)
github_repos.create(zulip_api_key=zulip_api_key)
