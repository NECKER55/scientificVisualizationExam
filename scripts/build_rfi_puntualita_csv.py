"""Estrae dal PDF RFI 'Dati Puntualità - Consuntivi 2024 - Obiettivi 2025' tutte le tabelle in un CSV lungo.

Fonte: datasets/rfi/rfi_puntualita_consuntivo_2024_obiettivi_2025.pdf (RFI, pubblicato 28/02/2025)
Output: datasets/csv/rfi_puntualita_2024_consuntivi_e_obiettivi.csv

Una riga = un valore di puntualità (% di treni in arrivo a destino entro la soglia).
Uso: python3 -I scripts/build_rfi_puntualita_csv.py
"""
import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "datasets"
PDF = ROOT / "rfi/rfi_puntualita_consuntivo_2024_obiettivi_2025.pdf"
OUT = ROOT / "csv/rfi_puntualita_2024_consuntivi_e_obiettivi.csv"
CACHE = Path.home() / ".cache" / "visscientifica_csv"

MESI = ["GEN", "FEB", "MAR", "APR", "MAG", "GIU", "LUG", "AGO", "SET", "OTT", "NOV", "DIC"]
NUM = re.compile(r"(?<!\S)(\d{1,3},\d{1,2}|-)(?!\S)")

NE = "Nessuna Esclusione"   # conta tutti i treni, anche per cause esterne
RFI = "RFI (*)"             # con le esclusioni RFI (definizione non dettagliata nel PDF)

# Per ogni pagina: tabella, definizione, raggruppamento, soglia in minuti,
# righe (in ordine nel PDF) e nomi delle colonne oltre ai 12 mesi.
MERCATO = ["MERCATO", "SERVIZIO UNIVERSALE", "REGIONALE", "MERCI"]
MERCATO_MIN = [5, 5, 5, 30]
NUOVI_NE = ["MERCATO AV", "MERCATO LP NON AV", "OSP LP", "OSP REGIONALI", "MERCI"]
NUOVI_RFI = ["MERCATO AV", "MERCATO LP NON AV", "OSP LP", "REGIONALE", "MERCI"]
NUOVI_MIN = [5, 5, 5, 5, 30]
STAZIONI = ["MILANO C.LE", "REGGIO EMILIA AV MP", "BOLOGNA AV", "FIRENZE SMN", "ROMA TERMINI", "NAPOLI AFRAGOLA"]
DOIT = ["TORINO", "MILANO", "VERONA", "VENEZIA", "TRIESTE", "GENOVA", "BOLOGNA", "FIRENZE", "ANCONA",
        "ROMA", "NAPOLI", "BARI", "REGGIO CALABRIA", "PALERMO", "CAGLIARI"]

# (pagina PDF, tabella, definizione, raggruppamento, righe, soglia min per riga, colonne extra)
SEZIONI = [
    (2, "Intera rete, consuntivo 2024", NE, "tipo di mercato (classificazione per tipo di servizio)", MERCATO, MERCATO_MIN, ["CONSUNTIVO 2024"]),
    (3, "Intera rete, RFI, obiettivo 2024", RFI, "tipo di mercato (classificazione per tipo di servizio)", MERCATO, MERCATO_MIN, ["OBJ 2024", "CONSUNTIVO 2024"]),
    (4, "Intera rete, RFI, obiettivo 2025", RFI, "tipo di mercato (classificazione per tipo di servizio)", MERCATO, MERCATO_MIN, ["CONSUNTIVO 2024", "OBJ 2025"]),
    (5, "Treni mercato, intermedia per località", NE, "stazione (solo treni in prosecuzione con fermata commerciale)", STAZIONI, [5] * 6, ["CONSUNTIVO 2024"]),
    (6, "Trasporto regionale per DOIT, consuntivo", NE, "direzione operativa infrastruttura territoriale (DOIT)", DOIT, [5] * 15, ["CONSUNTIVO 2024"]),
    (7, "Trasporto regionale per DOIT, RFI, obiettivo 2024", RFI, "direzione operativa infrastruttura territoriale (DOIT)", DOIT, [5] * 15, ["OBJ 2024", "CONSUNTIVO 2024"]),
    (8, "Trasporto regionale per DOIT, RFI, obiettivo 2025", RFI, "direzione operativa infrastruttura territoriale (DOIT)", DOIT, [5] * 15, ["CONSUNTIVO 2024", "OBJ 2025"]),
    (10, "Intera rete, nuovi raggruppamenti, consuntivo", NE, "nuovi raggruppamenti (AV, LP non AV, OSP)", NUOVI_NE, NUOVI_MIN, ["CONSUNTIVO 2024"]),
    (11, "Intera rete, nuovi raggruppamenti, RFI, obiettivo 2024", RFI, "nuovi raggruppamenti (AV, LP non AV, OSP)", NUOVI_RFI, NUOVI_MIN, ["OBJ 2024", "CONSUNTIVO 2024"]),
    (12, "Intera rete, nuovi raggruppamenti, RFI, obiettivo 2025", RFI, "nuovi raggruppamenti (AV, LP non AV, OSP)", NUOVI_RFI, NUOVI_MIN, ["CONSUNTIVO 2024", "OBJ 2025"]),
]


def pdf_pages():
    CACHE.mkdir(parents=True, exist_ok=True)
    txt = CACHE / "rfi_puntualita.txt"
    subprocess.run(["pdftotext", "-layout", str(PDF), str(txt)], check=True)
    # pdftotext separa le pagine con \f; la pagina PDF n è all'indice n-1
    return txt.read_text(encoding="utf-8").split("\f")


def val(tok):
    return None if tok == "-" else float(tok.replace(",", "."))


def main():
    pages = pdf_pages()
    rows = []
    for page, tabella, definizione, raggr, labels, soglie, extra in SEZIONI:
        lines = []
        for l in pages[page - 1].splitlines():
            # nel PDF, una cella riporta "9845" al posto di "98,45" (virgola mancante): la correggiamo
            fixed = re.sub(r"(?<!\S)(9\d)(\d{2})(?!\S)", r"\1,\2", l)   # solo 90,00-99,99 a 4 cifre
            if fixed != l and len(NUM.findall(fixed)) == 12 + len(extra):
                print(f"  correzione pagina {page}: '{l.split()[0]}...' 9845 -> 98,45")
            lines.append(fixed)
        numeric = [l for l in lines if len(NUM.findall(l)) == 12 + len(extra)]
        assert len(numeric) == len(labels), (page, len(numeric), len(labels))
        colonne = MESI + extra
        for line, label, soglia in zip(numeric, labels, soglie):
            toks = NUM.findall(line)
            for col, tok in zip(colonne, toks):
                mese_tipo = "mensile" if col in MESI else "annuale"
                rows.append([
                    2024, tabella, definizione, raggr, label, soglia,
                    col if col in MESI else "ANNO", mese_tipo, col if col not in MESI else "",
                    val(tok), f"pagina {page} del PDF RFI",
                ])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anno", "tabella", "definizione", "raggruppamento", "categoria", "soglia_minuti",
                    "periodo", "tipo_periodo", "colonna_extra", "puntualita_percentuale", "fonte"])
        w.writerows(rows)
    print(f"{OUT.name}: {len(rows)} righe")


if __name__ == "__main__":
    main()
