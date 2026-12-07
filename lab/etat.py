"""Etat du lab DeepAudit : taches par statut, livraisons, cas de test, verdict PRET.

Usage : python lab/etat.py   (Python 3.8+, bibliotheque standard seulement)
"""
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent


def champ(texte, nom):
    m = re.search(r"\*\*" + nom + r"\*\*\s*:\s*(.+)", texte)
    return m.group(1).strip() if m else "?"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    taches = []
    for f in sorted((LAB / "taches").glob("T-*.md")):
        t = f.read_text(encoding="utf-8")
        num = f.stem.split("-")[1]
        titre = t.splitlines()[0].lstrip("# ").strip()
        taches.append({
            "num": num, "titre": titre,
            "statut": champ(t, "Statut").lower(),
            "preneur": champ(t, "Preneur"),
            "priorite": champ(t, "Priorité").lower(),
        })
    sources = [f.name for f in (LAB / "sources").glob("*.md") if not f.name.startswith("_")]
    cas = [d for d in (LAB / "cas").iterdir() if d.is_dir()]
    cas_ok = [d for d in cas if (d / "attendus.md").exists() and (d / "projet").is_dir()]
    besoins = [f for f in (LAB / "besoins").glob("B-*.md")]

    print("== Taches ==")
    for st in ("libre", "pris", "fait"):
        lot = [t for t in taches if t["statut"] == st]
        print(f"\n{st.upper()} ({len(lot)})")
        for t in lot:
            qui = f" - {t['preneur']}" if st != "libre" else ""
            print(f"  [{t['priorite']:7}] {t['titre']}{qui}")
    autres = [t for t in taches if t["statut"] not in ("libre", "pris", "fait")]
    for t in autres:
        print(f"  ! statut inconnu '{t['statut']}' : {t['titre']}")

    print(f"\nBesoins : {len(besoins)} · Sources : {len(sources)} · Cas de test complets : {len(cas_ok)}/{len(cas)}")

    problemes = []
    for t in taches:
        if t["priorite"].startswith("haute") and t["statut"] != "fait":
            problemes.append(f"tache haute non faite : {t['titre']}")
        if t["statut"] == "fait":
            livre = any(s.startswith(f"T-{t['num']}-") for s in sources)
            if not livre and not t["titre"].split("·")[-1].strip().lower().startswith("cas de test"):
                problemes.append(f"tache faite sans livraison dans sources/ : {t['titre']}")
    if len(cas_ok) < 3:
        problemes.append(f"cas de test complets : {len(cas_ok)} (il en faut 3)")

    print("\n== PRET ? ==")
    if problemes:
        print("Pas encore :")
        for p in problemes:
            print(f"  - {p}")
        print("\nPuis les cases « à l'œil » de lab/PRET.md.")
        return 1
    print("Oui pour les cases automatiques. Reste les cases « à l'œil » de lab/PRET.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
