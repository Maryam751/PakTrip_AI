"""
Generates crisp, locally stored SVG travel illustrations for PakTrip AI
so all destination cards, logo, and hero banner load 100% reliably offline
without broken external image URLs.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEST_PATH = BASE_DIR / "data" / "destinations.json"
OUT_DIR = BASE_DIR / "assets" / "images"


PALETTES = {
    "Mountain Valley": ("#0B1F3A", "#143D59", "#10B981", "#A7F3D0"),
    "Mountain Hub": ("#0F2942", "#1E4E68", "#059669", "#99F6E4"),
    "Green Valley": ("#0A2E2A", "#134E4A", "#10B981", "#6EE7B7"),
    "Alpine Valley": ("#091E3A", "#1B435D", "#34D399", "#D1FAE5"),
    "Hill Station": ("#0B253C", "#1E3A5F", "#10B981", "#A7F3D0"),
    "Cultural & Mountain": ("#172554", "#1E3A8A", "#10B981", "#FDE68A"),
    "Capital City": ("#0B1F3A", "#064E3B", "#10B981", "#ECFDF5"),
    "Heritage & Food City": ("#1E1B4B", "#4C1D3D", "#10B981", "#FCD34D"),
    "Sufi Heritage City": ("#0B1F3A", "#1D4ED8", "#10B981", "#BAE6FD"),
    "Coastal Metropolis": ("#0B1F3A", "#0E7490", "#10B981", "#A5F3FC"),
    "Coastal & Cliffs": ("#0F172A", "#155E75", "#10B981", "#FDE68A"),
    "Hill Station & Forest": ("#062C22", "#14532D", "#10B981", "#BBF7D0"),
    "Alpine Meadow": ("#0B1F3A", "#065F46", "#34D399", "#ECFDF5"),
    "River & Alpine Valley": ("#082F49", "#047857", "#10B981", "#A7F3D0"),
    "Meadow Plateau": ("#0A2E2B", "#166534", "#10B981", "#D9F99D"),
    "High Mountain Pass": ("#09152B", "#1E3A5F", "#38BDF8", "#E0F2FE"),
    "Highland City": ("#172554", "#334155", "#10B981", "#CBD5E1"),
}


def _scene_paths(category: str, accent: str, glow: str) -> str:
    cat = category.lower()
    if "heritage" in cat or "capital" in cat or "sufi" in cat:
        return f"""
        <circle cx="330" cy="58" r="24" fill="{glow}" opacity="0.22"/>
        <path d="M0,190 Q100,165 200,185 T400,180 L400,240 L0,240 Z" fill="{accent}" opacity="0.25"/>
        <rect x="135" y="135" width="130" height="75" rx="4" fill="#0B1F3A" opacity="0.88"/>
        <path d="M165,135 Q200,72 235,135 Z" fill="{glow}" opacity="0.9"/>
        <rect x="115" y="102" width="14" height="108" rx="3" fill="#0B1F3A"/>
        <rect x="271" y="102" width="14" height="108" rx="3" fill="#0B1F3A"/>
        <circle cx="122" cy="96" r="8" fill="{accent}"/>
        <circle cx="278" cy="96" r="8" fill="{accent}"/>
        <path d="M182,210 L182,165 Q200,148 218,165 L218,210 Z" fill="{accent}" opacity="0.85"/>
        """
    if "coastal" in cat:
        return f"""
        <circle cx="315" cy="64" r="26" fill="{glow}" opacity="0.3"/>
        <path d="M0,152 L75,120 L135,148 L220,126 L285,154 L400,136 L400,170 L0,170 Z" fill="#0B1F3A" opacity="0.65"/>
        <path d="M0,168 Q65,155 130,168 T260,168 T400,168 L400,240 L0,240 Z" fill="{accent}" opacity="0.55"/>
        <path d="M0,190 Q70,178 140,190 T280,190 T400,190 L400,240 L0,240 Z" fill="{glow}" opacity="0.35"/>
        """
    # Default scenic Pakistani mountains, river, and pine silhouettes
    return f"""
    <circle cx="322" cy="56" r="22" fill="{glow}" opacity="0.28"/>
    <polygon points="0,195 92,82 175,195" fill="#0B1F3A" opacity="0.72"/>
    <polygon points="105,195 212,56 320,195" fill="#09192F" opacity="0.88"/>
    <polygon points="245,195 335,88 410,195" fill="#0B1F3A" opacity="0.75"/>
    <polygon points="212,56 184,94 202,88 216,102 228,88 242,96" fill="#F8FAFC" opacity="0.9"/>
    <path d="M0,185 Q120,162 210,185 T400,178 L400,240 L0,240 Z" fill="{accent}" opacity="0.45"/>
    <path d="M135,240 Q190,195 235,178 Q210,205 255,240 Z" fill="{glow}" opacity="0.42"/>
    """


def generate_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Logo SVG
    logo_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1F3A"/>
      <stop offset="100%" stop-color="#064E3B"/>
    </linearGradient>
  </defs>
  <rect width="120" height="120" rx="26" fill="url(#bg)"/>
  <polygon points="22,86 52,36 82,86" fill="#10B981" opacity="0.92"/>
  <polygon points="50,86 76,46 102,86" fill="#34D399" opacity="0.78"/>
  <polygon points="52,36 44,50 52,47 60,51" fill="#FFFFFF"/>
  <circle cx="88" cy="32" r="9" fill="#F8FAFC" opacity="0.92"/>
  <path d="M24,94 Q60,82 96,94" stroke="#FFFFFF" stroke-width="3.5" fill="none" stroke-linecap="round"/>
</svg>"""
    (OUT_DIR / "logo.svg").write_text(logo_svg, encoding="utf-8")

    # 2. Hero Banner SVG
    hero_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" width="1200" height="420">
  <defs>
    <linearGradient id="sky" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#07162B"/>
      <stop offset="55%" stop-color="#0B1F3A"/>
      <stop offset="100%" stop-color="#065F46"/>
    </linearGradient>
    <linearGradient id="ridge" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#0B1F3A" stop-opacity="0.95"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="420" fill="url(#sky)"/>
  <circle cx="960" cy="95" r="56" fill="#34D399" opacity="0.16"/>
  <circle cx="960" cy="95" r="34" fill="#A7F3D0" opacity="0.22"/>
  <polygon points="-20,390 210,165 440,390" fill="#0F2D4E" opacity="0.82"/>
  <polygon points="240,390 520,105 800,390" fill="#0A223D" opacity="0.92"/>
  <polygon points="620,390 880,145 1150,390" fill="#0D2B45" opacity="0.85"/>
  <polygon points="920,390 1120,190 1240,390" fill="#081C33" opacity="0.9"/>
  <polygon points="520,105 468,162 505,150 528,170 554,152 572,162" fill="#F8FAFC" opacity="0.88"/>
  <path d="M0,340 Q300,290 600,335 T1200,315 L1200,420 L0,420 Z" fill="url(#ridge)"/>
  <path d="M160,360 Q420,250 700,310 T1060,235" stroke="#34D399" stroke-width="3" stroke-dasharray="8 8" fill="none" opacity="0.85"/>
  <circle cx="160" cy="360" r="7" fill="#FFFFFF"/>
  <circle cx="700" cy="310" r="7" fill="#10B981"/>
  <circle cx="1060" cy="235" r="8" fill="#FDE68A"/>
</svg>"""
    (OUT_DIR / "hero_pakistan.svg").write_text(hero_svg, encoding="utf-8")

    # 3. Destination Card SVGs
    with open(DEST_PATH, "r", encoding="utf-8") as f:
        destinations = json.load(f).get("destinations", [])

    for dest in destinations:
        c1, c2, accent, glow = PALETTES.get(
            dest["category"], ("#0B1F3A", "#134E4A", "#10B981", "#A7F3D0")
        )
        scene = _scene_paths(dest["category"], accent, glow)
        safe_id = html.escape(str(dest["id"]), quote=True)
        safe_region = html.escape(str(dest["region"]))
        safe_name = html.escape(str(dest["name"]))
        safe_category = html.escape(str(dest["category"]))
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 220" width="400" height="220">
  <defs>
    <linearGradient id="g_{safe_id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <rect width="400" height="220" fill="url(#g_{safe_id})"/>
  {scene}
  <rect x="18" y="18" width="145" height="24" rx="12" fill="#0B1F3A" opacity="0.72"/>
  <text x="90" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="600" fill="#A7F3D0">{safe_region}</text>
  <text x="20" y="188" font-family="Segoe UI, Arial, sans-serif" font-size="24" font-weight="700" fill="#FFFFFF">{safe_name}</text>
  <text x="20" y="207" font-family="Segoe UI, Arial, sans-serif" font-size="12" fill="#E2E8F0">{safe_category} • {dest['elevation_m']} m</text>
</svg>"""
        (OUT_DIR / dest["image"]).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    generate_all()
    print(f"Generated SVG assets in {OUT_DIR}")
