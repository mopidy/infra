"""A Cloudflare DNS zone with its records."""

from http import HTTPStatus
from ipaddress import IPv6Address
from typing import TYPE_CHECKING

import pulumi
import pulumi_cloudflare as cf

if TYPE_CHECKING:
    from collections.abc import Sequence


class DnsZone(pulumi.ComponentResource):
    """A Cloudflare zone with strict TLS settings and CAA records.

    Record names are relative to the zone, with `"@"` for the apex.
    """

    def __init__(
        self,
        name: str,
        *,
        account_id: str,
        dnssec: bool = True,
        opts: pulumi.ResourceOptions | None = None,
    ) -> None:
        """Create the zone, its settings, DNSSEC, and CAA records."""
        super().__init__("dns:DnsZone", name, {}, opts)
        self.cf_zone = cf.Zone(
            f"{self._name}-zone",
            account=cf.ZoneAccountArgs(id=account_id),
            name=name,
            type="full",
            opts=pulumi.ResourceOptions(parent=self),
        )
        for setting_id, value in {
            "ssl": "strict",
            "always_use_https": "on",
            "min_tls_version": "1.2",
        }.items():
            cf.ZoneSetting(
                f"{self._name}-zone-setting-{setting_id}",
                zone_id=self.cf_zone.id,
                setting_id=setting_id,
                value=value,
                opts=pulumi.ResourceOptions(parent=self.cf_zone),
            )
        cf.ZoneDnssec(
            f"{self._name}-dnssec",
            zone_id=self.cf_zone.id,
            status="active" if dnssec else "disabled",
            opts=pulumi.ResourceOptions(parent=self.cf_zone),
        )
        # Cloudflare adds hidden CAA records for the CAs of Universal SSL.
        for tag in ("issue", "issuewild"):
            cf.DnsRecord(
                f"{self._name}-caa-{tag}",
                zone_id=self.cf_zone.id,
                name=name,
                type="CAA",
                data=cf.DnsRecordDataArgs(flags=0, tag=tag, value="letsencrypt.org"),
                ttl=1,
                opts=pulumi.ResourceOptions(parent=self.cf_zone),
            )
        self.register_outputs({})

    def _fqdn(self, name: str) -> str:
        return self._name if name == "@" else f"{name}.{self._name}"

    def aaaa(
        self,
        name: str,
        value: IPv6Address,
        /,
        *,
        proxied: bool = False,
    ) -> None:
        """Add an AAAA record."""
        name = self._fqdn(name)
        cf.DnsRecord(
            f"{self._name}-aaaa-{name}",
            zone_id=self.cf_zone.id,
            name=name,
            type="AAAA",
            content=str(value),
            proxied=proxied,
            ttl=1,
            opts=pulumi.ResourceOptions(parent=self.cf_zone),
        )

    def cname(
        self,
        name: str,
        value: pulumi.Input[str],
        /,
        *,
        proxied: bool = False,
    ) -> cf.DnsRecord:
        """Add a CNAME record."""
        name = self._fqdn(name)
        return cf.DnsRecord(
            f"{self._name}-cname-{name}",
            zone_id=self.cf_zone.id,
            name=name,
            type="CNAME",
            content=value,
            proxied=proxied,
            ttl=1,
            opts=pulumi.ResourceOptions(parent=self.cf_zone),
        )

    def txt(
        self,
        name: str,
        value: str,
        /,
        *,
        specifier: str | None = None,
    ) -> None:
        """Add a TXT record.

        The specifier makes the resource name unique when a name has more
        than one TXT record.
        """
        name = self._fqdn(name)
        specifier = "" if specifier is None else f"-{specifier}"
        cf.DnsRecord(
            f"{self._name}-txt-{name}{specifier}",
            zone_id=self.cf_zone.id,
            name=name,
            type="TXT",
            content=f'"{value}"',
            proxied=False,
            ttl=1,
            opts=pulumi.ResourceOptions(parent=self.cf_zone),
        )

    def http_redirects(
        self,
        redirects: dict[str, str],
        /,
    ) -> None:
        """Redirect hosts in the zone to other hosts.

        The keys are names relative to the zone. The values are full host
        names.
        """
        rules: list[cf.RulesetRuleArgs] = []
        for name, new_host in redirects.items():
            self.aaaa(name, IPv6Address("100::"), proxied=True)
            old_host = self._fqdn(name)
            rules.append(
                cf.RulesetRuleArgs(
                    description=f"Redirect {old_host} to {new_host}",
                    expression=f'http.host eq "{old_host}"',
                    action="redirect",
                    action_parameters=cf.RulesetRuleActionParametersArgs(
                        from_value=cf.RulesetRuleActionParametersFromValueArgs(
                            status_code=HTTPStatus.MOVED_PERMANENTLY,
                            target_url=cf.RulesetRuleActionParametersFromValueTargetUrlArgs(
                                expression=(
                                    f'concat("https://{new_host}", '
                                    "http.request.uri.path)"
                                ),
                            ),
                            preserve_query_string=True,
                        ),
                    ),
                ),
            )
        cf.Ruleset(
            f"{self._name}-redirects",
            zone_id=self.cf_zone.id,
            name="Redirects",
            kind="zone",
            phase="http_request_dynamic_redirect",
            rules=rules,
            opts=pulumi.ResourceOptions(parent=self.cf_zone),
        )

    def email_routing(
        self,
        *,
        catch_all: str | None = None,
        forward: dict[str, str] | None = None,
    ) -> None:
        """Turn on Email Routing and forward addresses.

        Mail to other addresses goes to `catch_all`, or is dropped.
        """
        # Cloudflare adds and locks the MX and DKIM records. The API fills in
        # an empty name and priority 0, so the code sets the same values.
        settings = cf.EmailRoutingSettings(
            f"{self._name}-email-routing",
            zone_id=self.cf_zone.id,
            opts=pulumi.ResourceOptions(parent=self.cf_zone),
        )
        cf.EmailRoutingCatchAll(
            f"{self._name}-email-routing-catch-all",
            zone_id=self.cf_zone.id,
            name="",
            enabled=catch_all is not None,
            matchers=[cf.EmailRoutingCatchAllMatcherArgs(type="all")],
            actions=[
                cf.EmailRoutingCatchAllActionArgs(
                    type="forward",
                    values=[catch_all],
                )
                if catch_all is not None
                else cf.EmailRoutingCatchAllActionArgs(type="drop"),
            ],
            opts=pulumi.ResourceOptions(parent=settings),
        )
        for address, destination in (forward or {}).items():
            cf.EmailRoutingRule(
                f"{self._name}-email-routing-rule-{address}",
                zone_id=self.cf_zone.id,
                name="",
                priority=0,
                enabled=True,
                matchers=[
                    cf.EmailRoutingRuleMatcherArgs(
                        type="literal",
                        field="to",
                        value=address,
                    ),
                ],
                actions=[
                    cf.EmailRoutingRuleActionArgs(
                        type="forward",
                        values=[destination],
                    ),
                ],
                opts=pulumi.ResourceOptions(parent=settings),
            )

    def google_site_verification(
        self,
        token: str,
        /,
    ) -> None:
        """Add the TXT record for Google Search Console."""
        self.txt(
            "@",
            f"google-site-verification={token}",
            specifier="google-site",
        )

    def email_policy(
        self,
        *,
        dmarc_rua: str,
        spf_include: Sequence[str] = ("_spf.mx.cloudflare.net", "_spf.google.com"),
        spf_a: Sequence[str] = (),
    ) -> None:
        """Add the SPF and DMARC records for a zone that sends mail."""
        includes = "".join(f" include:{host}" for host in spf_include)
        hosts = "".join(f" a:{host}" for host in spf_a)
        self.txt("@", f"v=spf1{includes}{hosts} ~all", specifier="spf")
        self.txt(
            "_dmarc",
            f"v=DMARC1; p=quarantine; sp=quarantine; adkim=r; aspf=r; rua={dmarc_rua};",
        )
