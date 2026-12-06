"""The DNS of mopidy.com."""

from mopidy_infra.components.dns import DnsZone


def create(*, cloudflare_account_id: str) -> DnsZone:
    """Create the mopidy.com zone and its records."""
    # DNSSEC stays off until the zone is active after the move of the
    # registration from another Cloudflare account.
    zone = DnsZone("mopidy.com", account_id=cloudflare_account_id, dnssec=False)

    zone.google_site_verification("ZX1AZXg7Q5R4y17kjdppamXueEVS-R3iCYy1fYe-WoI")
    zone.email_routing(forward={"jodal@mopidy.com": "stein.magnus@jodal.no"})
    zone.email_policy(
        dmarc_rua="mailto:f1f58bd8fa044209959e1e4693c89506@dmarc-reports.cloudflare.net",
    )

    zone.cname("@", "mopidy.github.io")
    zone.cname("www", "mopidy.github.io")
    zone.cname("apt", "mopidy.github.io")
    zone.cname("docs", "readthedocs.io")
    zone.cname("discourse", "mopidy.hosted-by-discourse.com")
    zone.cname("status", "klja.status.updown.io")

    # OAuth bridge with a known URL, for Mopidy extensions that log in to music
    # services. The operator of mopidy.1024.no controls the target and the
    # ACME DNS challenge.
    zone.cname("auth", "mopidy.1024.no")
    zone.cname("_acme-challenge.auth", "_acme-challenge.mopidy.1024.no")

    # The pyspotify docs moved to Read the Docs.
    zone.http_redirects({"pyspotify": "pyspotify.readthedocs.io"})

    return zone
