"""Dolije pole `zeme` (země původu) do filmotéky nebo čekárny z dávkového souboru.

Použití:  python support/pridej_zeme.py cesta/k/davce.json [doma|cekarna]
          (bez druhého argumentu = doma = data/filmy_doma.json,
           cekarna = data/filmy_doma_pridane.json)

Dávka = JSON objekt {"<nazevOrig>|<rok>": "France, Italy", ...}. Země se píšou
anglicky jako v OMDb (pole Country), víc zemí = čárka, hlavní země první.
Appka si je překládá do češtiny jen pro hledání (ZEME_CESKY v app.js) —
země, kterou tabulka nezná, se hledá aspoň anglicky.
Film mimo dávku se nemění; film v dávce, který v datech není, skript vypíše
a skončí chybou. Po zápisu ověří, že se kromě `zeme` nezměnilo nic jiného.
"""
import json
import sys
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent / "data"
SOUBORY = {"doma": KOREN / "filmy_doma.json", "cekarna": KOREN / "filmy_doma_pridane.json"}


def klic(f):
    return f"{f['nazevOrig']}|{f.get('rok')}"


def main(davka_cesta, kam="doma"):
    data_cesta = SOUBORY[kam]
    davka = json.loads(Path(davka_cesta).read_text(encoding="utf-8"))
    original = data_cesta.read_bytes().decode("utf-8")
    d = json.loads(original)
    filmy = d["filmy"]

    podle_klice = {klic(f): f for f in filmy}
    chybi = [k for k in davka if k not in podle_klice]
    if chybi:
        print("V datech nejsou:", *chybi, sep="\n  ")
        sys.exit(1)

    for k, z in davka.items():
        if not (isinstance(z, str) and z.strip()):
            print(f"Neplatná země {z!r} u {k}")
            sys.exit(1)
        podle_klice[k]["zeme"] = ", ".join(c.strip() for c in z.split(",") if c.strip())

    # Kontrola: bez `zeme` musí být data 1:1 s originálem.
    puvodni = json.loads(original)
    kopie = json.loads(json.dumps(d))
    for f in puvodni["filmy"] + kopie["filmy"]:
        f.pop("zeme", None)
    assert puvodni == kopie, "Něco kromě zeme se změnilo — nezapisuju."

    # Zachovat formát originálu: indent 2, stejné konce řádků, bez escapování unicode.
    text = json.dumps(d, ensure_ascii=False, indent=2)
    if "\r\n" in original:
        text = text.replace("\n", "\r\n")
    if original.endswith(("\n", "\r\n")):
        text += "\r\n" if "\r\n" in original else "\n"
    data_cesta.write_text(text, encoding="utf-8", newline="")
    celkem = sum("zeme" in f for f in filmy)
    print(f"Zapsáno {len(davka)} z dávky, zemi má {celkem}/{len(filmy)} filmů ({data_cesta.name}).")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "doma")
