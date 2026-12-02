"""Converte le tabelle scaricate in CSV "lunghi" (una riga per anno / gruppo / categoria / indicatore).

Fonti:
  - datasets/istat/trasporto_ferroviario/tavole_2013/Trasportoferr_2013.ods  (ISTAT tavole 2004-2013)
  - datasets/istat/serie_storiche/cap_17_ferrovie_1861-2010.pdf            (ISTAT tavole storiche 17.1-17.3)
  - datasets/eurostat, datasets/altri_regionali                              (copiate con nome descrittivo)

Output: datasets/csv/*.csv
Uso:    python3 -I scripts/build_csv_datasets.py
Richiede: LibreOffice (soffice) e pdftotext (poppler). I file intermedi vanno in ~/.cache, non nel progetto.
"""
import csv
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "datasets"
OUT = ROOT / "csv"
CACHE = Path.home() / ".cache" / "visscientifica_csv"

ODS = ROOT / "istat/trasporto_ferroviario/tavole_2013/Trasportoferr_2013.ods"
PDF17 = ROOT / "istat/serie_storiche/cap_17_ferrovie_1861-2010.pdf"

HEADER = ["anno", "gruppo", "categoria", "indicatore", "unita", "valore", "nota"]
GRUPPI = {"GRANDI IMPRESE", "PICCOLE E MEDIE IMPRESE", "TOTALE"}   # maiuscolo esatto: "Totale" è una categoria
NOTE_RE = re.compile(r"\s*\(\s*[abc]\s*\)\s*")
YEAR_ROW = re.compile(r"^\s*((?:18|19|20)\d{2})(?:\s*\([^)]*\))*\s+(.*)$")
PDF_TOK = re.compile(r"\d{1,3}(?:\.\d{3})+|\d+|-|\.\.\.\.")

TMP = None  # cartella con i fogli ODS esportati


def clean(s):
    s = (s or "").replace("\n", " ")
    s = NOTE_RE.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def ods_num(tok):
    """Numero dal foglio ODS esportato (punto = decimale). '*' e '-' diventano vuoti."""
    t = tok.strip()
    if t in ("", "-", "*", "....", "–"):
        return None
    return float(t) if "." in t else int(t)


def pdf_num(tok):
    """Numero dal PDF (punto = migliaia). '-' e '....' diventano vuoti."""
    t = tok.strip()
    if t in ("", "-", "*", "....", "–"):
        return None
    return int(t.replace(".", ""))


def tokens(row):
    return [c for c in row[1:] if c.strip() != ""]


def write_long(name, rows):
    path = OUT / name
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"  {name}: {len(rows)} righe")


def sheet(n):
    with (TMP / f"Trasportoferr_2013-{n}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def ods_export():
    CACHE.mkdir(parents=True, exist_ok=True)
    work = CACHE / "ods"
    work.mkdir(exist_ok=True)
    src = work / ODS.name
    shutil.copy(ODS, src)
    subprocess.run(
        ["soffice", "--headless", "--convert-to",
         "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,false,false,false,-1",
         "--outdir", str(work), str(src)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    return work


# ------------------------------------------------------------------ ISTAT 2004-2013 (foglio ODS)
def tav_1_1():
    years = list(range(2004, 2014))
    ind = {
        "Numero di passeggeri": ("numero_passeggeri", "passeggeri"),
        "Passeggeri-km": ("passeggeri_km", "migliaia di passeggeri-km"),
        "Percorso medio di un passeggero": ("percorso_medio", "km"),
        "Movimenti di treni passeggeri": ("movimenti_treni_passeggeri", "migliaia di treni-km"),
    }
    out, group = [], None
    for r in sheet("1_1"):
        lab = clean(r[0]) if r else ""
        if lab in GRUPPI:
            group = lab
            continue
        key = next((k for k in ind if lab.startswith(k)), None)
        if key and group:
            vals = [ods_num(x) for x in tokens(r)]
            assert len(vals) == 10, (lab, len(vals))
            out += [[y, group, "", ind[key][0], ind[key][1], v, ""] for y, v in zip(years, vals)]
    return out


def tav_1_2():
    years = list(range(2004, 2014))
    out, group = [], None
    for r in sheet("1_2"):
        lab = clean(r[0]) if r else ""
        if lab in GRUPPI:
            group = lab
            continue
        if not group or not lab:
            continue
        vals = tokens(r)
        if lab in ("Nazionale", "Internazionale in entrata", "Internazionale in uscita", "Transito", "Totale"):
            assert len(vals) == 20, (group, lab, len(vals))
            for i, y in enumerate(years):
                out.append([y, group, lab, "tonnellate", "tonnellate", ods_num(vals[2 * i]), ""])
                out.append([y, group, lab, "tonnellate_km", "migliaia di tonnellate-km", ods_num(vals[2 * i + 1]), ""])
        elif lab.startswith("Percorrenza media"):
            assert len(vals) == 10, (group, lab, len(vals))
            out += [[y, group, "", "percorrenza_media", "km", ods_num(v), ""] for y, v in zip(years, vals)]
        elif lab.startswith("Movimento treni merci"):
            assert len(vals) == 10, (group, lab, len(vals))
            out += [[y, group, "", "movimento_treni_merci", "migliaia di treni-km", ods_num(v), ""] for y, v in zip(years, vals)]
    return out


def tav_2_1():
    years = list(range(2004, 2014))
    out = []
    for r in sheet("2_1"):
        lab = clean(r[0]) if r else ""
        vals = tokens(r)
        if lab in ("Nazionale", "Internazionale", "Totale"):
            assert len(vals) == 20, (lab, len(vals))
            for i, y in enumerate(years):
                out.append([y, "GRANDI IMPRESE", lab, "passeggeri", "passeggeri", ods_num(vals[2 * i]), "solo tragitti in Italia"])
                out.append([y, "GRANDI IMPRESE", lab, "passeggeri_km", "migliaia di passeggeri-km", ods_num(vals[2 * i + 1]), "solo tragitti in Italia"])
        elif lab.startswith("Percorrenza media"):
            cat = lab.replace("Percorrenza media", "").strip().capitalize() or "Totale"
            assert len(vals) == 10, (lab, len(vals))
            out += [[y, "GRANDI IMPRESE", cat, "percorrenza_media", "km", ods_num(v), ""] for y, v in zip(years, vals)]
    return out


def tav_3_1():
    out = []
    for r in sheet("3_1"):
        lab = clean(r[0]) if r else ""
        vals = tokens(r)
        if not lab or lab.startswith(("GRUPPI", "Totale")) or len(vals) < 2:
            continue
        out.append([2013, "GRANDI IMPRESE", lab, "tonnellate", "tonnellate", ods_num(vals[0]), ""])
        out.append([2013, "GRANDI IMPRESE", lab, "tonnellate_km", "migliaia di tonnellate-km", ods_num(vals[1]), ""])
    tot = [r for r in sheet("3_1") if r and clean(r[0]) == "Totale"][0]
    out.append([2013, "GRANDI IMPRESE", "Totale", "tonnellate", "tonnellate", ods_num(tokens(tot)[0]), ""])
    out.append([2013, "GRANDI IMPRESE", "Totale", "tonnellate_km", "migliaia di tonnellate-km", ods_num(tokens(tot)[1]), ""])
    return out


def tav_3_2():
    years = list(range(2004, 2014))
    out = []
    for r in sheet("3_2"):
        lab = clean(r[0]) if r else ""
        vals = tokens(r)
        if not lab or lab.startswith(("CATEGORIE", "Fonte")) or len(vals) != 20:
            continue
        nota = "2011-2013 riservato per motivi di riservatezza (*)" if "radioattive" in lab.lower() else ""
        for i, y in enumerate(years):
            out.append([y, "GRANDI IMPRESE", lab, "tonnellate", "tonnellate", ods_num(vals[2 * i]), nota])
            out.append([y, "GRANDI IMPRESE", lab, "tonnellate_km", "migliaia di tonnellate-km", ods_num(vals[2 * i + 1]), nota])
    return out


def tav_paesi(sheet_name, nota):
    """Tavole 3.3 (uscita) e 3.4 (entrata): paese x anno 2009-2013."""
    years = list(range(2009, 2014))
    out = []
    for r in sheet(sheet_name):
        lab = clean(r[0]) if r else ""
        vals = tokens(r)
        if not lab or lab.upper().startswith("PAESI") or len(vals) != 10:
            continue
        for i, y in enumerate(years):
            out.append([y, "GRANDI IMPRESE", lab, "tonnellate", "tonnellate", ods_num(vals[2 * i]), nota])
            out.append([y, "GRANDI IMPRESE", lab, "tonnellate_km", "migliaia di tonnellate-km", ods_num(vals[2 * i + 1]), nota])
    return out


def tav_3_5():
    years = list(range(2009, 2014))
    out = []
    for r in sheet("3_5"):
        lab = clean(r[0]) if r else ""
        vals = tokens(r)
        if not lab or not vals or lab.upper().startswith("UNITÀ"):
            continue
        if lab == "Percorso medio":
            out += [[y, "GRANDI IMPRESE", "", "percorso_medio", "km", ods_num(v), "intermodale"] for y, v in zip(years, vals)]
        elif len(vals) == 10:
            for i, y in enumerate(years):
                out.append([y, "GRANDI IMPRESE", lab, "tonnellate", "tonnellate", ods_num(vals[2 * i]), "intermodale"])
                out.append([y, "GRANDI IMPRESE", lab, "tonnellate_km", "migliaia di tonnellate-km", ods_num(vals[2 * i + 1]), "intermodale"])
    return out


def tav_4_1():
    """Foglio 4.1: colonne fisse (le colonne vuote di separazione vengono saltate)."""
    cols = [
        ("numero_incidenti_gravi", 1, "numero"),
        ("morti_passeggeri", 3, "persone"), ("feriti_gravi_passeggeri", 4, "persone"),
        ("morti_personale", 6, "persone"), ("feriti_gravi_personale", 7, "persone"),
        ("morti_altri", 9, "persone"), ("feriti_gravi_altri", 10, "persone"),
        ("morti_totale", 12, "persone"), ("feriti_gravi_totale", 13, "persone"),
    ]
    out, year = [], None
    for r in sheet("4_1"):
        if not r:
            continue
        lab = clean(r[0])
        if re.fullmatch(r"\d{4}", lab):
            year = int(lab)
            continue
        if year and lab and len(r) > 13 and r[1].strip() != "":
            for ind, c, unit in cols:
                out.append([year, "TOTALE IMPRESE", lab, ind, unit, ods_num(r[c]), ""])
    return out


# ------------------------------------------------------------------ storiche (PDF capitolo 17)
def pdf_lines():
    CACHE.mkdir(parents=True, exist_ok=True)
    txt = CACHE / "cap17.txt"
    subprocess.run(["pdftotext", "-layout", str(PDF17), str(txt)], check=True)
    return txt.read_text(encoding="utf-8").splitlines()


def tavola_range(lines, title_re, next_title_re):
    """Righe di una tavola: dal titolo fino all'inizio della tavola successiva."""
    start = next(i for i, l in enumerate(lines) if re.match(title_re, l))
    end = next(i for i in range(start + 1, len(lines)) if re.match(next_title_re, lines[i]))
    return lines[start:end]


def year_rows(seg, n_expected, tavola):
    data = {}
    for l in seg:
        m = YEAR_ROW.match(l)
        if not m:
            continue
        vals = PDF_TOK.findall(m.group(2))
        if len(vals) != n_expected:
            print(f"  ATTENZIONE tav.{tavola} anno {m.group(1)}: {len(vals)} valori (attesi {n_expected})", file=sys.stderr)
            continue
        data[int(m.group(1))] = [pdf_num(v) for v in vals]
    return data


def storico_rows(data, cols, unit_for, gruppo, nota_for=lambda y: ""):
    out = []
    for y in sorted(data):
        for (ind, cat), v in zip(cols, data[y]):
            out.append([y, gruppo, cat, ind, unit_for(ind), v, nota_for(y)])
    return out


def nota_17_1(y):
    n = []
    if y <= 1905:
        n.append("gestione FS/concessioni riferita alle linee esercitate nel 1906 (b)")
    if y <= 1942:
        n.append("fino al 1942 estensione del Regno d'Italia ai confini del 1924 (c)")
    if y >= 1986:
        n.append("dal 1986 non più linee a scartamento ridotto (a)")
    return "; ".join(n)


def storiche():
    lines = pdf_lines()
    t171 = year_rows(tavola_range(lines, r"^\s*Tavola 17\.1 - ", r"^\s*Tavola 17\.2 - "), 9, "17.1")
    # la 17.1 continua dopo "segue": le righe degli anni 1896-1933 e 1951-1971 sono già incluse nell'intervallo
    rows171 = storico_rows(t171, [
        ("km_scartamento_normale", "FS"), ("km_scartamento_ridotto", "FS"), ("km_totale", "FS"),
        ("km_scartamento_normale", "concessioni"), ("km_scartamento_ridotto", "concessioni"), ("km_totale", "concessioni"),
        ("km_scartamento_normale", "rete totale"), ("km_scartamento_ridotto", "rete totale"), ("km_totale", "rete totale"),
    ], lambda i: "km", "ITALIA", nota_17_1)
    write_long("istat_storico_tav17-1_rete_ferroviaria_km_1839-2009.csv", rows171)

    t172 = year_rows(tavola_range(lines, r"^\s*Tavola 17\.2 - ", r"^\s*Tavola 17\.3 - "), 6, "17.2")
    rows172 = storico_rows(t172, [
        ("mezzi_trazione_totale", "mezzi di trazione"), ("locomotive_a_vapore", "locomotive"),
        ("locomotive_elettriche", "locomotive"), ("carrozze_e_rimorchi", "carrozze"),
        ("bagagliai_e_postali", "bagagliai"), ("carri_merci_e_bestiame", "carri"),
    ], lambda i: "numero di mezzi", "FS", lambda y: "scartamento ordinario; fino al 1994 dati inventariali, dal 1995 materiale effettivamente disponibile all'esercizio (a)" if y <= 1994 else "scartamento ordinario; dal 1995 materiale effettivamente disponibile all'esercizio (a)")
    write_long("istat_storico_tav17-2_materiale_rotabile_FS_1921-2009.csv", rows172)

    t173 = year_rows(tavola_range(lines, r"^\s*Tavola 17\.3 - ", r"^\s*Tavola 17\.4 - "), 4, "17.3")
    units = {"viaggiatori": "migliaia di viaggiatori", "passeggeri_km": "milioni di passeggeri-km",
             "tonnellate_caricate": "migliaia di tonnellate", "tonnellate_km": "milioni di tonnellate-km"}
    rows173 = storico_rows(t173, [
        ("viaggiatori", "traffico viaggiatori"), ("passeggeri_km", "traffico viaggiatori"),
        ("tonnellate_caricate", "traffico merci"), ("tonnellate_km", "traffico merci"),
    ], lambda i: units[i], "ITALIA", lambda y: "")
    # note per indicatore (dalla fonte): tonnellate solo merce per il pubblico (a); passeggeri-km (b); tonnellate-km (c)
    nota_ind = {"tonnellate_caricate": "solo merce trasportata per il pubblico (a)",
                "passeggeri_km": "unità di misura: passeggero trasportato per 1 km (b)",
                "tonnellate_km": "unità di misura: tonnellata trasportata per 1 km (c)"}
    rows173 = [r[:6] + [nota_ind.get(r[3], "")] for r in rows173]
    write_long("istat_storico_tav17-3_traffico_passeggeri_e_merci_1921-2009.csv", rows173)


# ------------------------------------------------------------------ copie
COPIE = {
    "eurostat/rail_pa_total.csv": "eurostat_passeggeri_e_passeggeri-km_paesi_2004-2025.csv",
    "eurostat/rail_pa_typepas.csv": "eurostat_passeggeri_per_tipo_traffico_paesi_2004-2025.csv",
    "eurostat/rail_go_total.csv": "eurostat_merci_tonnellate_e_tonnellate-km_paesi_2004-2025.csv",
    "eurostat/rail_go_typeall.csv": "eurostat_merci_per_tipo_traffico_paesi_2003-2016.csv",
    "eurostat/rail_if_tracks.csv": "eurostat_rete_km_totale_elettrificata_paesi_1990-2024.csv",
    "altri_regionali/puglia_rete_ferroviaria_2020.csv": "regioni_rete_ferroviaria_km_2020.csv",
}


def main():
    global TMP
    OUT.mkdir(parents=True, exist_ok=True)
    print("ISTAT 2004-2013 (fogli ODS):")
    TMP = ods_export()
    write_long("istat_tav1-1_passeggeri_per_dimensione_impresa_2004-2013.csv", tav_1_1())
    write_long("istat_tav1-2_merci_per_tipo_traffico_e_impresa_2004-2013.csv", tav_1_2())
    write_long("istat_tav2-1_passeggeri_grandi_imprese_per_destinazione_2004-2013.csv", tav_2_1())
    write_long("istat_tav3-1_merci_grandi_imprese_per_gruppo_merceologico_2013.csv", tav_3_1())
    write_long("istat_tav3-2_merci_pericolose_grandi_imprese_2004-2013.csv", tav_3_2())
    write_long("istat_tav3-3_merci_internazionali_in_uscita_per_paese_2009-2013.csv",
               tav_paesi("3_3", "merci in uscita dall'Italia, tratto nazionale per le tkm"))
    write_long("istat_tav3-4_merci_internazionali_in_entrata_per_paese_2009-2013.csv",
               tav_paesi("3_4", "merci in entrata in Italia, tratto nazionale per le tkm"))
    write_long("istat_tav3-5_trasporto_intermodale_per_unita_2009-2013.csv", tav_3_5())
    write_long("istat_tav4-1_incidenti_ferroviari_gravi_2004-2013.csv", tav_4_1())

    print("Storiche (capitolo 17, PDF):")
    storiche()

    print("Copie di dataset già scaricati:")
    for src, dst in COPIE.items():
        shutil.copy(ROOT / src, OUT / dst)
        print(f"  {dst}")
    print("Cartella:", OUT)


if __name__ == "__main__":
    main()
