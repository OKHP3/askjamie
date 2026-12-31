import importlib.util
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_GPT_CHECK = ROOT / "scripts/check-public-gpt-links.py"


LENS_CONTRACTS = {
    "AJ01": {
        "page": ROOT / "lens-system/resume-representative/index.html",
        "contact_id": "inquiry-paths-aj01",
        "name": "Résumé Representative",
        "url": "https://chatgpt.com/g/g-691fb05c86c881919eec171e62fe1e00-resume-representative-by-askjamietm",
    },
    "AJ02": {
        "page": ROOT / "lens-system/professional-portfolio/index.html",
        "contact_id": "inquiry-paths-aj02",
        "name": "Professional Portfolio",
        "url": "https://chatgpt.com/g/g-691fa5845230819199d4ffb89b13e9ab-professional-portfolio-by-askjamietm",
    },
    "AJ03": {
        "page": ROOT / "lens-system/enterprise-sleuth/index.html",
        "contact_id": "inquiry-paths-aj03",
        "name": "Enterprise Sleuth",
        "url": "https://chatgpt.com/g/g-691f9a52f5088191b4f552770ffb5886-enterprise-sleuth-by-askjamietm",
    },
}


def public_html_files():
    skipped = {"assets", "dist-pages", "node_modules"}
    return [
        path
        for path in ROOT.rglob("*.html")
        if path.relative_to(ROOT).parts[0] not in skipped
        and not path.relative_to(ROOT).parts[0].startswith(".")
    ]


def test_public_pages_and_templates_do_not_link_to_retired_gpts():
    pages = public_html_files()
    templates = list((ROOT / "assets/templates").glob("*.html"))
    assert len(pages) >= 29
    assert templates

    offenders = [
        str(path.relative_to(ROOT))
        for path in pages + templates
        if re.search(r"(chatgpt\.com|chat\.openai\.com)/g/", path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def test_pages_and_templates_do_not_present_a_retired_gpt_as_current():
    phrases = re.compile(
        r"This page and GPT|This page \(and the GPT\)|GPTs work strictly|Crafting custom GPTs",
        re.IGNORECASE,
    )
    templates = list((ROOT / "assets/templates").glob("*.html"))
    offenders = [
        str(path.relative_to(ROOT))
        for path in public_html_files() + templates
        if phrases.search(" ".join(path.read_text(encoding="utf-8").split()))
    ]
    assert offenders == []


def test_lens_pages_and_contact_state_the_retirement():
    contact = (ROOT / "contact/index.html").read_text(encoding="utf-8")

    for lens_id, contract in LENS_CONTRACTS.items():
        page = contract["page"].read_text(encoding="utf-8")

        assert f'href="/whats-next/">GPT‑{lens_id} is retired</a>' in page
        assert "is in development" not in page
        assert "early access" not in page
        start = contact.index(f'id="{contract["contact_id"]}"')
        section = contact[start:contact.index("</article>", start)]
        assert contract["name"] in section
        assert f'href="/whats-next/">What happened to GPT‑{lens_id}</a>' in section
        assert "early access" not in section


RETIRED_GPT_PAGES = {
    "bfs-framing-intelligent-futures": "BFS01",
    "lego": "BRG01",
    "starbucks": "BRG02",
    "brooks-running": "BRG03",
    "ping": "BRG04",
    "costco": "BRG05",
    "hershey": "BRG06",
    "lvmh": "BRG07",
    "dollar-general": "BRG08",
    "coca-cola": "BRG09",
    "discount-tire": "BRG10",
    "scheels": "BRG11",
    "mathews-archery": "BRG12",
}


def test_brandguard_hub_names_its_own_retired_gpt():
    hub = (ROOT / "lens-system/okhp3-brandguard/index.html").read_text(encoding="utf-8")
    assert 'href="/whats-next/">GPT\u2011AJ04 is retired</a>' in hub


def test_each_brandguard_case_study_names_its_own_retired_gpt():
    hub = ROOT / "lens-system/okhp3-brandguard"
    pages = {path.parent.name for path in hub.glob("*/index.html")}
    assert pages == set(RETIRED_GPT_PAGES)
    for slug, gpt_id in RETIRED_GPT_PAGES.items():
        html = (hub / slug / "index.html").read_text(encoding="utf-8")
        retired = re.findall(
            r'<a[^>]+href="/whats-next/"[^>]*>\s*GPT[-\u2011](\w+) is retired\s*</a>', html
        )
        assert retired == [gpt_id], f"{slug}: {retired}"


def test_lens_hub_labels_all_four_lenses():
    hub = (ROOT / "lens-system/index.html").read_text(encoding="utf-8")

    for lens_id in LENS_CONTRACTS:
        assert f"GPT‑{lens_id} is a retired custom GPT." in hub
    assert hub.count('<strong class="site-status-eyebrow">Retired GPT</strong>') == 4
    assert "original BrandGuard GPT case studies" in hub


def test_public_gpt_probe_matches_owner_verified_destinations():
    probe_source = PUBLIC_GPT_CHECK.read_text(encoding="utf-8")
    for contract in LENS_CONTRACTS.values():
        assert f'"{contract["url"]}"' in probe_source


def test_public_gpt_probe_classifies_http_statuses():
    spec = importlib.util.spec_from_file_location("public_gpt_probe", PUBLIC_GPT_CHECK)
    probe = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = probe
    spec.loader.exec_module(probe)

    assert probe.classify_status(200) == "reachable"
    assert probe.classify_status(301) == "reachable"
    assert probe.classify_status(401) == "authentication_or_private"
    assert probe.classify_status(403) == "authentication_or_private"
    assert probe.classify_status(404) == "broken_or_unpublished"
    assert probe.classify_status(410) == "broken_or_unpublished"
    assert probe.classify_status(429) == "transient_service"
    assert probe.classify_status(503) == "transient_service"
    assert probe.classify_status(451) == "unexpected_response"


def test_public_gpt_probe_retries_only_transient_results(monkeypatch):
    spec = importlib.util.spec_from_file_location("public_gpt_probe_retry", PUBLIC_GPT_CHECK)
    probe = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = probe
    spec.loader.exec_module(probe)

    results = iter([
        probe.ProbeResult("AJ01", "https://example.test", "transient_network"),
        probe.ProbeResult("AJ01", "https://example.test", "reachable", 200),
    ])
    calls = []
    monkeypatch.setattr(probe, "probe", lambda *args: calls.append(args) or next(results))
    monkeypatch.setattr(probe.time, "sleep", lambda _: None)

    result = probe.probe_with_retries("AJ01", "https://example.test", 1, 2)

    assert result.classification == "reachable"
    assert len(calls) == 2


def test_public_gpt_probe_does_not_retry_destination_status(monkeypatch):
    spec = importlib.util.spec_from_file_location("public_gpt_probe_no_retry", PUBLIC_GPT_CHECK)
    probe = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = probe
    spec.loader.exec_module(probe)

    calls = []
    monkeypatch.setattr(
        probe,
        "probe",
        lambda *args: calls.append(args)
        or probe.ProbeResult("AJ01", "https://example.test", "broken_or_unpublished", 404),
    )

    result = probe.probe_with_retries("AJ01", "https://example.test", 1, 2)

    assert result.classification == "broken_or_unpublished"
    assert len(calls) == 1
