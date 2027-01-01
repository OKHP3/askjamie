import re
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]


LENS_CONTRACTS = {
    "AJ01": {
        "page": ROOT / "lens-system/resume-representative/index.html",
        "contact_id": "inquiry-paths-aj01",
        "inquiry_count": 1,
        "name": "Résumé Representative",
    },
    "AJ02": {
        "page": ROOT / "lens-system/professional-portfolio/index.html",
        "contact_id": "inquiry-paths-aj02",
        "inquiry_count": 2,
        "name": "Professional Portfolio",
    },
    "AJ03": {
        "page": ROOT / "lens-system/enterprise-sleuth/index.html",
        "contact_id": "inquiry-paths-aj03",
        "inquiry_count": 1,
        "name": "Enterprise Sleuth",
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


def retirement_links(container):
    links = []
    for anchor in container.select("a"):
        label = anchor.get_text(" ", strip=True).replace("\u2011", "-")
        if label.startswith("What happened to GPT"):
            links.append((label, anchor.get("href")))
    return links


def test_lens_pages_link_to_their_own_inquiry_and_retirement_notice():
    contact = BeautifulSoup(
        (ROOT / "contact/index.html").read_text(encoding="utf-8"), "html.parser"
    )

    for lens_id, contract in LENS_CONTRACTS.items():
        page = contract["page"].read_text(encoding="utf-8")
        detail = BeautifulSoup(page, "html.parser")
        target = contract["contact_id"]
        inquiries = [a["href"] for a in detail.select('a[href^="/contact/#inquiry-paths-"]')]
        assert inquiries == [f"/contact/#{target}"] * contract["inquiry_count"], lens_id

        assert f'href="/whats-next/">GPT‑{lens_id} is retired</a>' in page
        assert "is in development" not in page
        assert "early access" not in page
        cards = contact.select(f"#{target}")
        assert len(cards) == 1 and cards[0].name == "article", target
        card = cards[0]
        assert contract["name"] in card.h3.get_text(strip=True)
        assert "early access" not in str(card)
        assert "early access" not in card.get_text(" ", strip=True)
        expected = [(f"What happened to GPT-{lens_id}", "/whats-next/")]
        assert retirement_links(detail) == expected, lens_id
        assert retirement_links(card) == expected, target


def test_contact_links_address_jamie_with_only_the_advertised_subject():
    contact = BeautifulSoup(
        (ROOT / "contact/index.html").read_text(encoding="utf-8"), "html.parser"
    )
    guidance = contact.select_one("#reach-out #inquiry-guidance")
    assert guidance is not None
    notice = " ".join(guidance.stripped_strings)
    assert "Project services are paused." in notice
    assert "leave out sensitive details" in notice

    def check_email(container, subject):
        links = container.select('a[href^="mailto:"]')
        assert len(links) == 1, subject
        link = links[0]
        url = urlsplit(link["href"])
        assert (url.netloc, url.path, url.fragment) == ("", "contact@askjamie.bot", "")
        assert parse_qsl(url.query, keep_blank_values=True, strict_parsing=True) == [
            ("subject", subject)
        ]
        assert "inquiry-guidance" in link.get("aria-describedby", "").split()
        return link

    check_email(contact.select_one("#reach-out"), "[Collaboration]")
    subjects = {
        "BrandGuard™ case studies": "[BrandGuard]",
        "Résumé Representative": "[Resume Representative]",
        "Professional Portfolio": "[Professional Portfolio]",
        "Enterprise Sleuth™": "[Enterprise Sleuth]",
        "General collaboration": "[Collaboration]",
    }
    cards = contact.select("#inquiry-paths article")
    assert len(cards) == len(subjects)
    assert {card.h3.get_text(strip=True) for card in cards} == subjects.keys()
    for card in cards:
        subject = subjects[card.h3.get_text(strip=True)]
        link = check_email(card, subject)
        assert link.code.get_text(strip=True) == subject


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


def test_lens_hub_pairs_each_notice_with_its_own_destination():
    hub = BeautifulSoup(
        (ROOT / "lens-system/index.html").read_text(encoding="utf-8"), "html.parser"
    )
    cards = hub.select("#lenses article")
    destinations = {
        key: (value["name"], value["page"].parent.relative_to(ROOT).as_posix())
        for key, value in LENS_CONTRACTS.items()
    }
    destinations["AJ04"] = ("BrandGuard", "lens-system/okhp3-brandguard")
    assert len(cards) == len(destinations)
    assert len(hub.select("strong.site-status-eyebrow")) == len(destinations)
    for lens_id, (name, route) in destinations.items():
        matches = [card for card in cards if name in card.h3.get_text(" ", strip=True)]
        assert len(matches) == 1, name
        card = matches[0]
        badges = card.select("strong.site-status-eyebrow")
        assert [badge.get_text(strip=True) for badge in badges] == ["Retired GPT"], name
        links = card.select('a[href^="/lens-system/"]')
        assert [link["href"] for link in links] == [f"/{route}/"], name
        assert lens_id in links[0].get_text(strip=True), name
        notice = card.select_one(".site-status-body").get_text(" ", strip=True)
        if lens_id == "AJ04":
            assert "original BrandGuard GPT case studies" in notice
        else:
            assert f"GPT‑{lens_id} is a retired custom GPT." in notice
