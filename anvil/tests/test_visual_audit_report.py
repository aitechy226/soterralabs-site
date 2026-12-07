"""Layer 3 Visual Audit Report tier — six archetype golden renders.

Discipline:
- Hand-picked archetypes, not random fuzz (Layer 1 covers fuzz already)
- Structural invariants: 'right thing renders, wrong thing blocked'
- Engine-isolated: in-memory SQLite + build.py public functions + selectolax
- Sub-second per fixture — uses in_memory_pricing_db / in_memory_mlperf_db

Six archetypes:
  1. single_vendor_happy_path   — fresh data, no stale banner, correct cells
  2. multi_vendor_full_table    — 3 GPU classes, 3 clouds, sort order
  3. stale_pricing_banner       — data > 36h old → banner present, pill absent
  4. empty_gpu_groups           — no rows → caveat shown, nav absent
  5. mlperf_round_stale_banner  — round > 9 months → stale banner, pill absent
  6. cache_bust_hash_invariant  — style_version in env + lands in <link> href
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from selectolax.parser import HTMLParser

from render import build

NOW = datetime(2026, 4, 26, 16, 35, 0, tzinfo=timezone.utc)


# ---- Shared helpers ----

def _seed_pricing_quotes(conn: sqlite3.Connection, rows: list[dict]) -> None:
    for r in rows:
        conn.execute(
            "INSERT INTO price_quotes (fetched_at, cloud, region, instance_type, "
            "gpu, gpu_count, price_per_hour_usd, source_url) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, 'https://test')",
            (r["fetched_at"], r["cloud"], r["region"], r["instance_type"],
             r["gpu"], r["gpu_count"], r["price_per_hour_usd"]),
        )
    conn.commit()


def _seed_mlperf_results(conn: sqlite3.Connection, rows: list[dict]) -> None:
    import json
    for r in rows:
        raw_row = json.dumps({"_synthetic": True})
        conn.execute(
            "INSERT INTO mlperf_results ("
            "round, submitter, system_name, accelerator, accelerator_count, "
            "gpu, model, scenario, metric, metric_value, accuracy, "
            "submission_url, raw_row, quarantined, quarantine_reason, fetched_at"
            ") VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0,NULL,?)",
            (r["round"],
             r.get("submitter", "NVIDIA"),
             r.get("system_name", "DGX H100"),
             r.get("accelerator", "NVIDIA H100-SXM-80GB"),
             r["accelerator_count"],
             r["gpu"],
             r["model"], r["scenario"], r["metric"], r["metric_value"],
             r.get("accuracy", "99%"),
             r.get("submission_url", "https://example.test/x"),
             raw_row,
             r["fetched_at"]),
        )
    conn.commit()


def _no_broken_renders(html: str) -> None:
    """Assert no unrendered Jinja placeholders, None literals, or NaN in output."""
    assert "{{" not in html, "Unrendered Jinja placeholder '{{' found in HTML"
    assert "}}" not in html, "Unrendered Jinja placeholder '}}' found in HTML"
    assert ">None<" not in html, "'None' literal found as text node in HTML"
    assert ">NaN<" not in html, "'NaN' literal found as text node in HTML"
    assert 'datetime="None"' not in html, "'None' in datetime attribute"
    assert 'href="None"' not in html, "'None' in href attribute"


# ---- Archetype 1: single_vendor_happy_path ----

def test_single_vendor_happy_path(in_memory_pricing_db: sqlite3.Connection) -> None:
    """One AWS H100 row, fresh (2h old) → no stale banner, freshness pill present,
    anchor nav with H100 link, price $98.32 / per-GPU $12.29, methodology footer."""
    fetched_at = (NOW - timedelta(hours=2)).isoformat()
    _seed_pricing_quotes(in_memory_pricing_db, [
        {"fetched_at": fetched_at, "cloud": "aws", "region": "us-east-1",
         "instance_type": "p5.48xlarge", "gpu": "nvidia-hopper-h100",
         "gpu_count": 8, "price_per_hour_usd": 98.32},
    ])

    ctx = build.build_pricing_context(in_memory_pricing_db, NOW)
    env = build.make_jinja_env(mlperf_ready=False)
    html = build.render_pricing_page(env, ctx)
    tree = HTMLParser(html)

    # Structural rules
    assert tree.css_first(".banner-stale") is None, (
        "Fresh data must not show the stale banner"
    )
    assert tree.css_first("p.freshness") is not None, (
        "Freshness pill must be present when data is not stale"
    )
    assert tree.css_first("[data-freshness-rel='pricing']") is not None, (
        "data-freshness-rel attribute for JS live-update must be present"
    )
    nav = tree.css_first("nav.anchor-nav")
    assert nav is not None, "Anchor nav must be present when gpu_groups is non-empty"
    assert tree.css_first("a[href='#nvidia-hopper-h100']") is not None, (
        "Anchor link to H100 group must appear in nav"
    )
    gpu_cells = tree.css("td.gpu-cell")
    assert len(gpu_cells) == 1
    assert "NVIDIA Hopper H100" in gpu_cells[0].text(), (
        "GPU display name must render in gpu-cell td"
    )
    assert "$98.32" in html, "Full-instance price must be formatted with two decimals"
    assert "$12.29" in html, "Per-GPU price (98.32 / 8) must be formatted with two decimals"
    assert tree.css_first("footer.methodology") is not None, (
        "Methodology footer (Soterra attribution) must be present"
    )

    # No-broken-renders rules
    _no_broken_renders(html)


# ---- Archetype 2: multi_vendor_full_table ----

def test_multi_vendor_full_table(in_memory_pricing_db: sqlite3.Connection) -> None:
    """H100 + H200 + MI300X across 3 clouds, fresh → 3 anchor links in nav,
    all 3 GPU display names present, within-group rows sorted by per-GPU price ASC."""
    fetched_at = (NOW - timedelta(hours=1)).isoformat()
    _seed_pricing_quotes(in_memory_pricing_db, [
        # H100 — Azure cheaper per GPU ($11.19) than AWS ($12.29)
        {"fetched_at": fetched_at, "cloud": "aws", "region": "us-east-1",
         "instance_type": "p5.48xlarge", "gpu": "nvidia-hopper-h100",
         "gpu_count": 8, "price_per_hour_usd": 98.32},
        {"fetched_at": fetched_at, "cloud": "azure", "region": "eastus",
         "instance_type": "Standard_ND96isr_H100_v5", "gpu": "nvidia-hopper-h100",
         "gpu_count": 8, "price_per_hour_usd": 89.50},
        # H200 — GCP only
        {"fetched_at": fetched_at, "cloud": "gcp", "region": "us-central1",
         "instance_type": "a3-ultragpu-8g", "gpu": "nvidia-hopper-h200",
         "gpu_count": 8, "price_per_hour_usd": 110.00},
        # MI300X — Azure only
        {"fetched_at": fetched_at, "cloud": "azure", "region": "eastus",
         "instance_type": "Standard_ND96isr_MI300X_v5", "gpu": "amd-cdna3-mi300x",
         "gpu_count": 8, "price_per_hour_usd": 95.00},
    ])

    ctx = build.build_pricing_context(in_memory_pricing_db, NOW)
    env = build.make_jinja_env(mlperf_ready=False)
    html = build.render_pricing_page(env, ctx)
    tree = HTMLParser(html)

    # Structural: exactly 3 anchor links in nav (one per GPU class)
    anchor_links = tree.css("nav.anchor-nav a")
    assert len(anchor_links) == 3, (
        f"Expected 3 GPU class anchors in nav, got {len(anchor_links)}"
    )

    # All 3 GPU display names present
    assert "NVIDIA Hopper H100" in html
    assert "NVIDIA Hopper H200" in html
    assert "AMD Instinct MI300X" in html

    # Within H100 group: Azure ($89.50 → $11.19/GPU) must appear before
    # AWS ($98.32 → $12.29/GPU) since rows are sorted ascending by $/GPU/hr
    azure_h100_price_pos = html.index("89.50")
    aws_h100_price_pos = html.index("98.32")
    assert azure_h100_price_pos < aws_h100_price_pos, (
        "Azure H100 (cheaper per GPU) must appear before AWS H100 in the table"
    )

    assert tree.css_first("footer.methodology") is not None

    # No-broken-renders rules
    _no_broken_renders(html)


# ---- Archetype 3: stale_pricing_banner ----

def test_stale_pricing_banner(in_memory_pricing_db: sqlite3.Connection) -> None:
    """fetched_at > 36h ago → banner-stale present with staleness text,
    freshness pill absent, pricing table still renders with data."""
    fetched_at = (NOW - timedelta(hours=40)).isoformat()  # > 36h STALE_THRESHOLD_HOURS
    _seed_pricing_quotes(in_memory_pricing_db, [
        {"fetched_at": fetched_at, "cloud": "aws", "region": "us-east-1",
         "instance_type": "p5.48xlarge", "gpu": "nvidia-hopper-h100",
         "gpu_count": 8, "price_per_hour_usd": 98.32},
    ])

    ctx = build.build_pricing_context(in_memory_pricing_db, NOW)
    assert ctx.is_stale is True  # pre-condition

    env = build.make_jinja_env()
    html = build.render_pricing_page(env, ctx)
    tree = HTMLParser(html)

    # Structural rules
    banner = tree.css_first(".banner-stale")
    assert banner is not None, "banner-stale must be present when data is stale"
    assert "Pricing data is stale" in banner.text(), (
        "Stale banner must include the staleness message"
    )
    assert tree.css_first("p.freshness") is None, (
        "Freshness pill must be absent when data is stale"
    )
    # Pricing table still renders with data despite staleness
    assert tree.css_first("table.pricing-table") is not None, (
        "Pricing table must still render even when data is stale"
    )
    assert tree.css_first("td.gpu-cell") is not None, (
        "GPU rows must still be present when data is stale"
    )

    # No-broken-renders rules
    _no_broken_renders(html)


# ---- Archetype 4: empty_gpu_groups ----

def test_empty_gpu_groups(in_memory_pricing_db: sqlite3.Connection) -> None:
    """No rows in price_quotes → 'No pricing data available' caveat shown,
    no anchor-nav, no scroll-hint, no pricing table."""
    # Empty DB — no seeding
    ctx = build.build_pricing_context(in_memory_pricing_db, NOW)
    assert ctx.gpu_groups == ()  # pre-condition

    env = build.make_jinja_env()
    html = build.render_pricing_page(env, ctx)
    tree = HTMLParser(html)

    # Structural rules
    assert "No pricing data available" in html, (
        "Empty DB must show the 'No pricing data available' caveat"
    )
    assert tree.css_first("nav.anchor-nav") is None, (
        "Anchor nav must be absent when there are no GPU groups"
    )
    assert tree.css_first("p.scroll-hint") is None, (
        "Scroll hint must be absent when there are no GPU groups"
    )
    assert tree.css_first("table.pricing-table") is None, (
        "Pricing table must be absent when there are no GPU groups"
    )

    # No-broken-renders rules
    _no_broken_renders(html)


# ---- Archetype 5: mlperf_round_stale_banner ----

def test_mlperf_round_stale_banner(in_memory_mlperf_db: sqlite3.Connection) -> None:
    """MLPerf round published > 9 months (STALE_ROUND_MONTHS) ago →
    banner-stale present with staleness text, freshness pill absent."""
    # Synthetic round ID not in mlperf_rounds.yaml → _round_freshness falls back
    # to fetched_at[:10] as the published date. 300 days ≈ 10 months > 9 month threshold.
    old_fetched_at = (NOW - timedelta(days=300)).isoformat()
    _seed_mlperf_results(in_memory_mlperf_db, [
        {"round": "v99.0", "fetched_at": old_fetched_at,
         "accelerator_count": 8, "gpu": "nvidia-hopper-h100",
         "model": "llama2-70b-99", "scenario": "Server",
         "metric": "tokens_per_second", "metric_value": 25000.0},
    ])

    ctx = build.build_mlperf_context(in_memory_mlperf_db, NOW)
    assert ctx is not None, "build_mlperf_context must return a context when rows exist"
    assert ctx.is_round_stale is True  # pre-condition

    env = build.make_jinja_env(mlperf_ready=True)
    html = build.render_mlperf_page(env, ctx)
    tree = HTMLParser(html)

    # Structural rules
    banner = tree.css_first(".banner-stale")
    assert banner is not None, "banner-stale must be present when MLPerf round is stale"
    assert "not be current" in banner.text(), (
        f"MLPerf stale banner must reference round staleness; got: {banner.text()!r}"
    )
    assert tree.css_first("p.freshness") is None, (
        "Ingested-at freshness pill must be absent when round is stale"
    )

    # No-broken-renders rules
    _no_broken_renders(html)


# ---- Archetype 6: cache_bust_hash_invariant ----

def test_cache_bust_hash_invariant(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    in_memory_pricing_db: sqlite3.Connection,
) -> None:
    """_compute_style_version() determinism + content-sensitivity, verified
    at the rendered-output level: same CSS → same ?v= in <link> href;
    different CSS → different ?v=.

    Complements test_build_ops.py which tests the helper in isolation;
    this archetype asserts the hash actually lands in the rendered HTML.
    """
    import render.anvil.build as build_module

    css_a = tmp_path / "style_a.css"
    css_b = tmp_path / "style_b.css"
    css_a.write_text("body { color: red; }\n")
    css_b.write_text("body { color: blue; }\n")

    # --- Determinism: same bytes → same hash ---
    monkeypatch.setattr(build_module, "STYLE_CSS", css_a)
    hash_a1 = build.make_jinja_env().globals["style_version"]
    hash_a2 = build.make_jinja_env().globals["style_version"]
    assert hash_a1 == hash_a2, (
        f"Same CSS bytes must produce the same style_version; got {hash_a1!r} vs {hash_a2!r}"
    )

    # --- Content-sensitivity: different bytes → different hash ---
    monkeypatch.setattr(build_module, "STYLE_CSS", css_b)
    hash_b = build.make_jinja_env().globals["style_version"]
    assert hash_a1 != hash_b, (
        f"Different CSS bytes must produce different style_version; both gave {hash_a1!r}"
    )

    # --- Hash lands in rendered <link> href ---
    fetched_at = (NOW - timedelta(hours=2)).isoformat()
    _seed_pricing_quotes(in_memory_pricing_db, [
        {"fetched_at": fetched_at, "cloud": "aws", "region": "us-east-1",
         "instance_type": "p5.48xlarge", "gpu": "nvidia-hopper-h100",
         "gpu_count": 8, "price_per_hour_usd": 98.32},
    ])
    monkeypatch.setattr(build_module, "STYLE_CSS", css_a)
    ctx = build.build_pricing_context(in_memory_pricing_db, NOW)
    env = build.make_jinja_env()
    html = build.render_pricing_page(env, ctx)

    expected_param = f"?v={hash_a1}"
    assert expected_param in html, (
        f"Cache-bust param '{expected_param}' not found in rendered HTML. "
        f"style_version={hash_a1!r}"
    )
    # Confirm it's specifically in the stylesheet href, not incidental content
    tree = HTMLParser(html)
    link = tree.css_first("link[rel='stylesheet']")
    assert link is not None, "Stylesheet <link> must exist in rendered HTML"
    href = link.attributes.get("href", "")
    assert expected_param in href, (
        f"Cache-bust param must appear in stylesheet href; href={href!r}"
    )
