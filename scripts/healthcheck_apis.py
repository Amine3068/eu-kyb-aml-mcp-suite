"""Weekly synthetic healthcheck across all 10 official government upstream APIs."""

from __future__ import annotations

import sys
import time

import httpx

HEADERS = {"User-Agent": "EU-KYB-AML-Healthcheck/1.0 (+https://github.com/Amine3068/eu-kyb-aml-mcp-suite)"}

CHECKS = [
    ("INSEE_SIRENE", "GET", "https://recherche-entreprises.api.gouv.fr/search?q=819489626&per_page=1", None),
    ("DILA_BODACC", "GET", "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/records?limit=1", None),
    ("EC_VIES_REST", "POST", "https://ec.europa.eu/taxation_customs/vies/rest-api/check-vat-number", {"countryCode": "BE", "vatNumber": "0202239951"}),
    ("OPENPEPPOL_DIR", "GET", "https://directory.peppol.eu/search/1.0/json?q=0202239951&beautify=false", None),
    ("GLEIF_LEI", "GET", "https://api.gleif.org/api/v1/lei-records?filter[entity.registeredAs]=819489626&filter[entity.legalAddress.country]=FR&page[size]=1", None),
    ("US_OFAC_SDN", "STREAM", "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV", None),
    ("US_OFAC_ALT", "STREAM", "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.CSV", None),
    ("EU_FSF_CSV", "STREAM", "https://webgate.ec.europa.eu/fsd/fsf/public/files/csvFullSanctionsList_1_1/content?token=dG9rZW4tMjAxNw", None),
    ("UN_SC_XML", "STREAM", "https://scsanctions.un.org/resources/xml/en/consolidated.xml", None),
    ("UK_FCDO_CSV", "STREAM", "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv", None),
]


def main() -> int:
    failures: list[str] = []
    with httpx.Client(timeout=httpx.Timeout(25.0, connect=10.0), follow_redirects=True, headers=HEADERS) as client:
        for name, method, url, payload in CHECKS:
            t0 = time.perf_counter()
            try:
                if method == "STREAM":
                    with client.stream("GET", url) as r:
                        sample = next(r.iter_bytes(256), b"")
                        code = r.status_code
                        ok = code == 200 and len(sample) > 0
                elif method == "POST":
                    r = client.post(url, json=payload)
                    code = r.status_code
                    ok = code == 200
                else:
                    r = client.get(url)
                    code = r.status_code
                    ok = code == 200
                dt = int((time.perf_counter() - t0) * 1000)
                status_lbl = "OK" if ok else "FAIL"
                print(f"[{status_lbl}] {name:16s} HTTP={code} {dt:5d}ms")
                if not ok:
                    failures.append(f"{name}: HTTP {code}")
            except Exception as exc:
                dt = int((time.perf_counter() - t0) * 1000)
                print(f"[FAIL] {name:16s} ERR={type(exc).__name__}: {exc} ({dt}ms)")
                failures.append(f"{name}: {type(exc).__name__}")

    if failures:
        print(f"HEALTHCHECK_FAILED ({len(failures)}/{len(CHECKS)}): {failures}")
        return 1
    print(f"HEALTHCHECK_OK ({len(CHECKS)}/{len(CHECKS)} official upstream APIs healthy)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
