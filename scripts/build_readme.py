"""Regenerate README.md.  Run: python scripts/build_readme.py"""
from pathlib import Path

from build_assets import WINS, WORK

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://github.com/AbdulBaseer-01/"
REPOS = {"ledgerline": "ledgerline", "paar": "paar-ciphercop26", "adeno": "adeno-scan", "network": "SIH-26153",
         "quotepilot": "quote-pilot", "qrdine": "qr-dine", "skillpromoters": "skill-promoters",
         "texo": "raaya-construction"}


def picture(name, alt):
    return (f'<picture><source media="(max-width: 600px)" srcset="./assets/{name}-narrow.svg" />'
            f'<img src="./assets/{name}.svg" width="100%" alt="{alt}" /></picture>')


def block(name, alt, repo=None):
    inner = picture(name, alt)
    if repo:
        inner = f'<a href="{BASE}{repo}">{inner}</a>'
    return f'<p align="center">{inner}</p>\n'


parts = [block("header", "Mohammad Abdul Baseer. Software, AI and systems. Computer Science undergraduate in Hyderabad, India."),
         block("title-recognition", "Recognition")]
for slug, name, result, team, desc, *_ in WINS:
    alt = f"{name}: {result}{', ' + team if team else ''}. {' '.join(desc)}"
    parts.append(block(slug, alt, REPOS[slug]))
parts.append(block("title-work", "Selected work"))
for slug, _, name, desc, *_ in WORK:
    parts.append(block(slug, f"{name}. {desc}", REPOS[slug]))
parts += [block("title-interests", "Technical interests"),
          block("interests", "Forecasting over time, voice and language, rules around models, interfaces that operate."),
          block("rules", "Choose on validation. Say what is simulated. Keep a human deciding."),
          block("title-stack", "Tech stack"),
          block("stack", "Python, TypeScript, JavaScript, Next.js, React, Expo, Tailwind, GSAP, Framer Motion, FastAPI, Express, PostgreSQL, MongoDB, SQLite, Supabase, scikit-learn, TensorFlow, pandas, Streamlit, XGBoost, LightGBM, Git, Docker."),
          block("title-calendar", "Contribution calendar"),
          block("calendar", "Contribution calendar, updated daily"),
          block("footer", "")]
(ROOT / "README.md").write_text("\n".join(parts), encoding="utf-8")
