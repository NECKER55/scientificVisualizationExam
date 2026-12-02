"""CSV da fonti ufficiali su incidenti, cantieri e puntualità pre-2024.

Fonti (scaricate in datasets/):
  - incidenti_ufficiali/era_nsa_2019_italia.pdf   (ERA, relazione sicurezza Italia 2019: tabelle 2010-2019)
  - incidenti_ufficiali/ansfisa_relazione_2023_camera.pdf (ANSFISA, relazione 2023: tabelle 2014-2023)
  - cantieri_ufficiali/opencantieri_interventi_strategici_kpi_2019.csv (MIT, dati.mit.gov.it)
  - cantieri_ufficiali/storico_contratti_programma_rfi_anas_2016.csv   (MIT, dati.mit.gov.it)
  - ritardi_pre2024: relazioni di monitoraggio Regione Emilia-Romagna 2020, 2021, 2022 (testo)

I numeri sono trascritti dalle tabelle dei PDF e controllati con i totali ufficiali (vedi assert).

Output in datasets/csv/:
  ansfisa_incidenti_significativi_per_tipo_2010-2023.csv
  ansfisa_vittime_per_tipo_incidente_2010-2023.csv
  er_puntualita_annuale_treni_contratto_2019-2021.csv
  opencantieri_interventi_strategici_kpi_2019.csv
  mit_storico_contratti_programma_rfi_anas_2016.csv

Uso: python3 -I scripts/build_incidenti_cantieri_puntualita_csv.py
"""
import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "datasets"
OUT = ROOT / "csv"

ERA = "ERA relazione sicurezza Italia 2019 (dati 2010-2019)"
ANSFISA = "ANSFISA relazione annuale 2023 (dati 2014-2023)"

# ---------------------------------------------------------------- incidenti significativi (rete IT)
ANNI_ERA = list(range(2010, 2020))
ANNI_ANS = list(range(2014, 2024))

INC_CATS = ["Collisione di treno", "Deragliamento di treno", "Incidente al passaggio a livello (compresi pedoni ai PL)",
            "Incidente alle persone con materiale rotabile in movimento", "Incendio a bordo materiale rotabile", "Altro"]

INC_ERA = {
    "Collisione di treno": [2, 6, 7, 4, 9, 5, 4, 2, 6, 4],
    "Deragliamento di treno": [3, 3, 5, 6, 4, 3, 2, 5, 8, 5],
    INC_CATS[2]: [15, 18, 13, 14, 16, 19, 15, 12, 3, 5],
    INC_CATS[3]: [77, 77, 79, 71, 74, 67, 72, 75, 83, 52],
    INC_CATS[4]: [0, 0, 1, 2, 0, 2, 1, 3, 3, 4],
    "Altro": [3, 2, 1, 1, 6, 2, 5, 7, 6, 6],
}
INC_ERA_TOT = [100, 106, 106, 98, 109, 98, 99, 104, 109, 76]

INC_ANS = {
    "Collisione di treno": [9, 5, 4, 2, 6, 4, 4, 6, 6, 6],
    "Deragliamento di treno": [4, 3, 2, 5, 8, 5, 8, 2, 3, 2],
    INC_CATS[2]: [16, 19, 15, 12, 3, 5, 8, 7, 16, 7],
    INC_CATS[3]: [74, 67, 72, 75, 83, 51, 56, 61, 76, 88],
    INC_CATS[4]: [0, 2, 1, 3, 3, 4, 0, 0, 2, 1],
    "Altro": [6, 2, 5, 7, 6, 6, 13, 14, 6, 9],
}
INC_ANS_TOT = [109, 98, 99, 104, 109, 75, 89, 90, 109, 113]

# ---------------------------------------------------------------- vittime (morti + feriti gravi)
VIT_ERA = {
    "Collisione di treno": [1, 0, 0, 2, 1, 0, 38, 2, 3, 2],
    "Deragliamento di treno": [0, 0, 1, 2, 0, 0, 0, 0, 37, 0],
    INC_CATS[2]: [15, 18, 22, 17, 16, 16, 13, 12, 25, 6],
    INC_CATS[3]: [82, 80, 83, 73, 76, 67, 76, 76, 88, 52],
    INC_CATS[4]: [0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
    "Altro": [2, 0, 1, 0, 1, 0, 0, 2, 4, 2],
}
VIT_ERA_TOT = [100, 98, 107, 94, 94, 83, 127, 92, 158, 62]

VIT_ANS = {
    "Collisione di treno": [1, 0, 38, 2, 3, 3, 0, 4, 1, 0],
    "Deragliamento di treno": [0, 0, 0, 0, 37, 0, 2, 0, 0, 0],
    INC_CATS[2]: [16, 16, 13, 12, 25, 6, 6, 6, 14, 6],
    INC_CATS[3]: [76, 67, 76, 76, 88, 51, 58, 62, 78, 96],
    INC_CATS[4]: [0, 0, 0, 0, 1, 0, 0, 0, 1, 0],
    "Altro": [1, 0, 0, 2, 4, 2, 2, 3, 1, 0],
}
VIT_ANS_TOT = [94, 83, 127, 92, 158, 62, 68, 75, 95, 102]


def check(nome, tabella, totali, anni):
    for i, anno in enumerate(anni):
        somma = sum(v[i] for v in tabella.values())
        assert somma == totali[i], f"{nome} {anno}: somma {somma} != totale {totali[i]}"


def write(name, header, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name}: {len(rows)} righe")


def incidenti():
    check("ERA incidenti", INC_ERA, INC_ERA_TOT, ANNI_ERA)
    check("ANSFISA incidenti", INC_ANS, INC_ANS_TOT, ANNI_ANS)
    rows = []
    for tab, anni, fonte, tot in [(INC_ERA, ANNI_ERA, ERA, INC_ERA_TOT), (INC_ANS, ANNI_ANS, ANSFISA, INC_ANS_TOT)]:
        for cat, vals in tab.items():
            for anno, v in zip(anni, vals):
                rows.append([anno, fonte, cat, v])
        for anno, t in zip(anni, tot):
            rows.append([anno, fonte, "TOTALE", t])
    write("ansfisa_incidenti_significativi_per_tipo_2010-2023.csv",
          ["anno", "fonte", "tipo_incidente", "numero_incidenti_significativi"], rows)


def vittime():
    check("ERA vittime", VIT_ERA, VIT_ERA_TOT, ANNI_ERA)
    check("ANSFISA vittime", VIT_ANS, VIT_ANS_TOT, ANNI_ANS)
    rows = []
    for tab, anni, fonte, tot in [(VIT_ERA, ANNI_ERA, ERA, VIT_ERA_TOT), (VIT_ANS, ANNI_ANS, ANSFISA, VIT_ANS_TOT)]:
        for cat, vals in tab.items():
            for anno, v in zip(anni, vals):
                rows.append([anno, fonte, cat, v])
        for anno, t in zip(anni, tot):
            rows.append([anno, fonte, "TOTALE", t])
    write("ansfisa_vittime_per_tipo_incidente_2010-2023.csv",
          ["anno", "fonte", "tipo_incidente", "morti_e_feriti_gravi"], rows)


def puntualita_er():
    """Regione Emilia-Romagna: puntualità annuale dei treni a contratto (testo delle relazioni di monitoraggio)."""
    dati = [
        # anno, rete, treni circolati, puntualità entro 5', entro 15', fonte
        (2019, "Rete Nazionale (treni a contratto ER)", 196066, 89.86, 97.31, "Monitoraggio ER 2020 (cap. 4, par. 4.3.1)"),
        (2019, "Rete Regionale", 73091, 84.39, 96.03, "Monitoraggio ER 2020 (cap. 4, par. 4.3.1)"),
        (2020, "Rete Nazionale (treni a contratto ER)", 172655, 92.83, 97.82, "Monitoraggio ER 2021 (cap. 4, par. 4.3.1)"),
        (2020, "Rete Regionale", 58079, 86.25, 97.11, "Monitoraggio ER 2021 (cap. 4, par. 4.3.1)"),
        (2021, "Rete Nazionale (treni a contratto ER)", 200985, 92.60, 98.00, "Monitoraggio ER 2022 (cap. 4, par. 4.3.1)"),
        (2021, "Rete Regionale", 71186, 89.70, 98.20, "Monitoraggio ER 2022 (cap. 4, par. 4.3.1)"),
    ]
    rows = [[a, r, t, p5, p15, f] for a, r, t, p5, p15, f in dati]
    write("er_puntualita_annuale_treni_contratto_2019-2021.csv",
          ["anno", "rete", "treni_circolati", "puntualita_entro_5_min_percentuale", "puntualita_entro_15_min_percentuale", "fonte"], rows)


def cantieri():
    for name in ["opencantieri_interventi_strategici_kpi_2019.csv"]:
        src = ROOT / "cantieri_ufficiali" / name
        shutil.copy(src, OUT / name)
        print(f"  {name}: copia")
    # il file storico MIT è in latin-1: lo salvo in UTF-8
    src = ROOT / "cantieri_ufficiali/storico_contratti_programma_rfi_anas_2016.csv"
    testo = src.read_bytes().decode("latin-1")
    (OUT / "mit_storico_contratti_programma_rfi_anas_2016.csv").write_text(testo, encoding="utf-8")
    print("  mit_storico_contratti_programma_rfi_anas_2016.csv: copia (UTF-8)")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print("Incidenti e vittime (ERA 2019 + ANSFISA 2023):")
    incidenti()
    vittime()
    print("Puntualità Emilia-Romagna (relazioni di monitoraggio):")
    puntualita_er()
    print("Cantieri (MIT open data):")
    cantieri()


if __name__ == "__main__":
    main()
