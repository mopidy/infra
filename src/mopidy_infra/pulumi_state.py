"""The R2 bucket that holds the Pulumi state."""

import pulumi
import pulumi_cloudflare as cloudflare


def create(*, cloudflare_account_id: str) -> cloudflare.R2Bucket:
    """Create the state bucket.

    The bucket holds the Pulumi state, so it was created by hand and then
    imported. Pulumi must never delete it.
    """
    return cloudflare.R2Bucket(
        "pulumi-state",
        account_id=cloudflare_account_id,
        name="mopidy-pulumi-state",
        location="weur",
        opts=pulumi.ResourceOptions(protect=True, retain_on_delete=True),
    )
