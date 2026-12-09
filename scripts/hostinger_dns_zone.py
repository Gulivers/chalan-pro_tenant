"""Helpers to resolve Hostinger DNS zone + ACME TXT record name for nested domains."""
from __future__ import annotations

from typing import Tuple


def resolve_zone_and_acme_record(domain: str, api) -> Tuple[str, str]:
    """
    Map CERTBOT_DOMAIN (e.g. stage.jobrhythm.net or *.stage.jobrhythm.net)
    to (zone_domain, txt_record_name) on the Hostinger zone.

    Examples:
      jobrhythm.net       -> (jobrhythm.net, _acme-challenge)
      stage.jobrhythm.net -> (jobrhythm.net, _acme-challenge.stage)
      *.stage.jobrhythm.net -> (jobrhythm.net, _acme-challenge.stage)
    """
    fqdn = domain.lstrip("*.")
    labels = fqdn.split(".")
    last_err = None
    for i in range(0, max(len(labels) - 1, 1)):
        candidate = ".".join(labels[i:])
        try:
            api.get_dns_records_v1(candidate)
        except Exception as exc:  # noqa: BLE001 — try next parent zone
            last_err = exc
            continue
        left = ".".join(labels[:i])
        record = f"_acme-challenge.{left}" if left else "_acme-challenge"
        return candidate, record
    raise RuntimeError(
        f"No Hostinger DNS zone found for {fqdn}"
        + (f" (last error: {last_err})" if last_err else "")
    )
