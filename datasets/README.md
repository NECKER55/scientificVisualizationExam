# Dataset ferroviari (Italia): contenuto dettagliato

> **Le tabelle in CSV ufficiali sono in `csv/`: la guida completa a ogni file è in `csv/README.md`.** Questo file descrive le fonti originali, nei loro formati. Non ci sono CSV non ufficiali: i CSV TrainStats sono stati eliminati. Restano in `trainstats/` solo l'archivio JSON giornaliero e le pagine HTML del sito, come fonte non ufficiale e non convertita.

Verificato aprendo i file, il 6 novembre 2026.

---

## 1. TrainStats: archivio giornaliero (`trainstats/archivio_json/`)

**Cos'è**: dati di circolazione raccolti dal sito TrainStats, da ViaggiaTreno (servizio di informazione di Trenitalia). Non è una statistica ufficiale, ma è il dataset più fine disponibile: una riga per ogni treno, ogni giorno.

**Copertura**: 8 giugno 2024 – 4 novembre 2026, 878 giorni. Mancano il 28 giugno 2026 (file non leggibile) e i giorni 6–7 luglio 2026.

**Struttura**: un JSON per giorno (`dati_AAAA_MM_GG.json`, circa 20 MB), con quattro campi:

| Campo | Contenuto |
|---|---|
| `giorno`, `timeZone` | data e fuso orario (7200 s = UTC+2) |
| `riassunto` | totali della giornata (vedi sezione 2) |
| `treni` | lista dei treni monitorati, 8.881 per il 16/06/2026 |
| `avvisiRFI`, `avvisiTI` | avvisi testuali di RFI e Trenitalia |

**Campi di ogni treno** (`treni[i]`), con significato come da ReadMe del sito dove indicato:
- `n`: numero del treno; `c`: categoria (REG regionale, IC InterCity, EC EuroCity, EN EuroNotte, ES/F* Frecce, MET, EXP, ICN)
- `p` e `a`: stazione di partenza e di arrivo (aggiornate se il treno è stato deviato)
- `op` e `oa`: orario programmato di partenza e di arrivo, in secondi Unix (es. 1781560920 = 16/06/2026 00:02 locali)
- `rp` e `ra`: ritardo in partenza e in arrivo, in minuti; negativo = anticipo (dal ReadMe)
- `fr`: elenco delle fermate, con per ciascuna: `n` (stazione), `br` (binario, verificato solo nel campo, il significato è probabile), `op`/`oa` (orari programmati/effettivi), `rp`/`ra` (ritardi)
- `sub`, `pr`, `dl`, `od`, `oo`, `sea`, `sep`, `ope`, `oae`: campi non documentati nel ReadMe; non ho verificato il significato

**Cosa permette**: ritardi per singolo treno, per stazione, per tratta e per categoria; analisi di cancellazioni e deviazioni.

---

## 2. TrainStats: pagine HTML (`trainstats/trainstats_*.html`)

Homepage, ReadMe, contatti, changelog, classifica. Copia del sito, non dati. Il ReadMe è la fonte delle definizioni sopra.

---

## 3. ISTAT: tavole 2004–2013 sul trasporto ferroviario (`istat/trasporto_ferroviario/tavole_2013/`)

**Cos'è**: le tavole ufficiali dell'indagine ISTAT sulle imprese ferroviarie, pubblicate nel 2015 e riferite al periodo 2004–2013. Lo zip contiene due file con lo stesso contenuto: `.ods` (LibreOffice) e `.xls` (Excel).

**Contenuto esatto** (dall'indice del file):
- **Tav. 1.1**: passeggeri trasportati e movimenti di treni passeggeri, per dimensione di impresa (grandi / piccole e medie), anni 2004–2013. Per esempio, il totale dei passeggeri passa da 728 milioni (2004) a 855 milioni (2013); i passeggeri-km passano da 49,25 a 48,74 miliardi nello stesso periodo.
- **Tav. 1.2**: merci trasportate per tipo di trasporto (nazionale, internazionale in entrata e in uscita, transito) e per dimensione di impresa, anni 2004–2013. Tonnellate, tonnellate-km, treni merci in migliaia di treni-km, percorrenza media.
- **Tav. 2.1**: passeggeri delle grandi imprese per destinazione e percorrenza media, 2004–2013.
- **Tav. 3.1**: merci per gruppo merceologico, solo 2013.
- **Tav. 3.2**: merci pericolose per categoria, 2004–2013.
- **Tav. 3.3 e 3.4**: merci internazionali in uscita e in entrata per paese, 2009–2013.
- **Tav. 3.5**: trasporto intermodale per unità di trasporto, 2009–2013.
- **Tav. 4.1**: incidenti gravi, morti e feriti gravi, 2004–2013.

**Attenzione**: le tavole sono di un'indagine con criteri di rilevazione che sono cambiati nel 2011 (nota "(a)" nella tavola 1.1: dal 2011 la composizione dei gruppi di imprese varia di anno in anno). I confronti tra anni vanno fatti con cautela.

---

## 4. ISTAT: Annuario 2025, capitolo 20 (`istat/trasporto_ferroviario/annuario2025_cap20_trasporti.pdf`)

**Contenuto**: capitolo sui trasporti dell'Annuario statistico italiano 2025, 18 pagine. Per il ferroviario ha due prospetti:
- **Prospetto 20.1** (passeggeri): 2022 → 2023: passeggeri 693.603.842 → 814.440.886 (+17,4%); passeggeri-km 46.498.342 → 54.790.780 migliaia (+17,8%).
- **Prospetto 20.2** (merci): 2022 → 2023: tonnellate 104.542.346 → 95.865.018 (−8,3%); tonnellate-km 24.330.146 → 22.693.111 migliaia (−6,7%).

Solo due anni. Per le serie lunghe usare le tavole o gli archivi Eurostat.

---

## 5. ISTAT: note metodologiche e glossario (`istat/trasporto_ferroviario/`)

- **`nota_metodologica_TraspFerr.pdf`** (2 pagine, 2004–2013) e **`nota_metodologica_TraspFerr_2004-2016.pdf`** (147 KB, periodo più lungo): descrivono la rilevazione. Punti utili:
  - è censuaria: tutte le imprese ferroviarie operanti in Italia (Ateco 49.1 e 49.2);
  - **grandi imprese**: almeno 500 milioni di tonnellate-km o 200 milioni di passeggeri-km; le altre sono "piccole e medie";
  - le periodicità sono diverse per voce: trimestrale per merci e passeggeri totali, annuale per treni-km, incidenti e tipo di trasporto, quinquennale per regione e segmento di rete.
- **`Glossario.pdf`**: definizioni di passeggero-km, tonnellata-km, "trasporto in transito" (passa per l'Italia tra due luoghi esteri), "trasporto nazionale" (tra due luoghi italiani, anche se il treno è straniero), TEU, incidente grave (decesso o ferito grave, o danni > 150.000 €, o interruzione > 6 ore).
- **`Indice-delle-tavole-statistiche.pdf`**: elenco delle tavole della pubblicazione.

---

## 6. ISTAT: serie storiche (`istat/serie_storiche/`)

- **`cap_17_ferrovie_1861-2010.pdf`** (44 pagine): capitolo 17 de *L'Italia in 150 anni*. Contiene la **Tavola 17.1**: rete ferroviaria per gestione (Ferrovie dello Stato, in concessione) e tipo di scartamento (normale, ridotto), **1839–2009, in chilometri, una riga per anno**. È la serie storica più lunga della rete. Nota: dal 1906 la suddivisione per gestione è riferita alle linee di quell'anno (nota "(b)").
- **`storie-dati-trasporti.pdf`** e **`trasporti_e_comunicazioni.pdf`** (2026): testi divulgativi con figure. Dati principali: rete di 2.500 km nel 1861; 16.000 km nel 1901; massimo di **23.227 km nel 1942**; passeggeri-km da 7 miliardi (1924) a oltre 55 miliardi (2024).
- **`one_hundred_years_transport.pdf`** (2026): versione in inglese degli stessi contenuti.

---

## 7. Eurostat (`eurostat/`)

Cinque tabelle annuali in formato SDMX-CSV. Ogni file ha queste colonne comuni: `TIME_PERIOD` (anno), `OBS_VALUE` (valore), `geo` (paese; `IT` per l'Italia), `unit`. Le colonne aggiuntive sono indicate sotto. Dati per 34–39 paesi.

| File | Misura | Unità (`unit`) | Anni (Italia) | Dimensioni aggiuntive |
|---|---|---|---|---|
| `rail_pa_total.csv` | passeggeri trasportati | `THS_PAS` = migliaia di passeggeri; `MIO_PKM` = milioni di passeggeri-km | 2004–2025 | nessuna |
| `rail_pa_typepas.csv` | come sopra, per tipo di traffico | come sopra | 2004–2025 | `tra_cov`: TOTAL, NAT (nazionale), INTL (internazionale), INTL_IN (in entrata), INTL_OUT (in uscita) |
| `rail_go_total.csv` | merci trasportate | `THS_T` = migliaia di tonnellate; `MIO_TKM` = milioni di tonnellate-km | 2004–2025 | nessuna |
| `rail_go_typeall.csv` | come sopra, per tipo di traffico | come sopra | 2003–2016 | `tra_cov`: TOTAL, NAT, INTL, INTL_IN, INTL_OUT, TRS (transito) |
| `rail_if_tracks.csv` | lunghezza della rete | `KM` | 1990–2024 | `tra_infr`: TOTAL, RT_ELC (elettrificata), RT_NELC (non elettrificata) |

**Valori Italia, verificati**:
- Passeggeri-km: 49.254 milioni (2004) → 55.566 milioni (2025). Coerente con ISTAT (54,8 miliardi nel 2023).
- Passeggeri: 844.111 migliaia nel 2025 (cioè 844 milioni).
- Tonnellate-km merci: 22.183 milioni (2004) → 23.299 milioni (2025).
- Tonnellate merci: 93.269 migliaia nel 2025.
- Lunghezza della rete, `TOTAL`: 22.028 km (1995) → 24.636 km (2024). Di cui elettrificata 16.116 km (1995) → 19.957 km (2024).

**Attenzione alla definizione**: `rail_if_tracks` misura probabilmente i km di binario, non i km di linea. RFI riporta invece 16.909 km di linee e circa 24.746 km di binari (2026). Il totale di Eurostat (24.636 km nel 2024) è vicino ai 24.746 km di binari dichiarati da RFI. L'elettrificato invece differisce molto (19.957 km Eurostat contro 12.413 km RFI). Probabilmente dipende dalla misura (binari contro linee), ma non l'ho verificato.

---

## 8. RFI (`rfi/`)

- **`rfi_la_rete_oggi.html`**: pagina ufficiale "La rete oggi", dati al 30 giugno 2026. Contiene: 16.909 km di linee in esercizio, di cui 6.450 km di linee fondamentali (1.096 km AV/AC) e 9.502 km di linee complementari; 7.838 km a doppio binario e 9.071 km a semplice binario; 12.413 km elettrificati e 4.496 km non elettrificati; 24.746 km di binari; circa 2.200 stazioni viaggiatori e 169 impianti merci.
- **`rfi_prospetto_informativo_rete.html`**: pagina che descrive il Prospetto Informativo della Rete (PIR). Non contiene il PIR, che è un documento a parte da scaricare dal portale RFI.

---

## 9. ART: note metodologiche (`art/`)

- **`ART_nota_metodologica_IRGRail_2020.pdf`** (6 pagine) e **`ART_nota_metodologica_2023.pdf`** (6 pagine): raccolta dati dell'Autorità di regolazione dei trasporti per il rapporto IRG-Rail. Descrivono quali imprese sono incluse (gestori dell'infrastruttura e imprese di trasporto), come sono costruite le liste, e le abbreviazioni (OSP, CdS, ERTMS/ETCS).
- Non contengono tabelle di dati: sono documenti di metodo, da leggere insieme a un rapporto IRG-Rail per avere i numeri.

---

## 10. Regionali: Puglia (`altri_regionali/puglia_rete_ferroviaria_2020.csv`)

**Contenuto**: 20 righe, una per regione (più Trentino-Alto Adige con valori mancanti, `-`). Colonne: `Regione`, `totale_KM`, `non_elettrificata_KM`, `non elettrificata_PERC` (percentuale).

**Esempi**: Sardegna 427 km, tutti non elettrificati (100%); Lombardia 1.740 km, di cui 283 non elettrificati (16,3%); Sicilia 1.369 km, di cui 578 non elettrificati (42,2%).

**Limiti**: un solo anno (2020). Non dice se le misure sono km di linea o di binario.

---

## 11. ANSF (`ansf/`)

- **`trasporti-italia_ansf_rapporto.html`**: articolo di stampa (trasporti-italia.com) che riassume il rapporto annuale dell'ANSF sulla sicurezza ferroviaria. **Non è il rapporto ANSF**: contiene solo la sintesi giornalistica, senza tabelle originali.

---

## 12. Documentazione storica (`documentazione/`)

- **`trenidicarta_statistica_FS_1910.pdf`** (419 pagine, 23 MB): "Statistica dell'esercizio" delle Ferrovie dello Stato, anno 1910. È un annuario storico scansionato. Non ho letto le tabelle: il contenuto va verificato a mano. Probabilmente contiene rete, materiale rotabile, treni e traffico del 1910.

---

## 13. Meteo giornaliero per capoluogo di regione (`meteo/`)

**File**: `meteo/meteo_capoluoghi_giornaliero_2024-2026.csv`. Note di campo in `meteo/README.md`. Generato da `scripts/build_meteo_capoluoghi_csv.py`.

**Cos'è**: meteo giornaliero per i 20 capoluoghi di regione (uno per regione), per tutti i giorni dell'8 giugno 2024 al 4 novembre 2026, cioè lo stesso periodo dei dati TrainStats. È un dataset di modello, non di misure da stazione.

**Fonte**: Open-Meteo Historical Weather API, che usa ERA5, ERA5-Land e il modello IFS 9 km. Licenza CC BY 4.0: va citata Open-Meteo e, per ERA5, Copernicus/ECMWF.

**Copertura**: 880 giorni × 20 capoluoghi = 17.600 righe, nessun buco. Ogni riga è un capoluogo in un giorno.

**Struttura**: chiave `capoluogo` + `data`. Colonne: `regione`, `capoluogo`, `lat`, `lon`, `data`, `giorno_settimana` (in inglese), poi le variabili giornaliere:

| Variabile | Contenuto | Unità |
|---|---|---|
| `temperature_2m_max`, `temperature_2m_min`, `temperature_2m_mean` | temperatura a 2 m: massima, minima, media | °C |
| `precipitation_sum`, `rain_sum`, `snowfall_sum` | precipitazione totale, pioggia, neve | mm |
| `precipitation_hours` | ore con precipitazione | ore |
| `wind_speed_10m_max`, `wind_gusts_10m_max` | vento massimo e raffiche a 10 m | km/h |
| `wind_direction_10m_dominant` | direzione dominante del vento | gradi |
| `sunshine_duration` | ore di sole | secondi |
| `weather_code` | codice del tempo WMO (es. nebbia, pioggia, temporale) | codice |

**Attenzione**: il punto è il centro del capoluogo, quindi per le regioni grandi (es. Lombardia, Sicilia, Sardegna) il dato è indicativo. Il fuso orario è Europe/Rome, con aggregazione giornaliera.

---

## Cosa manca per le analisi richieste

- **Numero di treni in transito per 50 anni**: non esiste una serie unica. Eurostat parte dal 2004 (passeggeri e merci), ISTAT tavola 17.1 dà solo la rete per anno. Il numero di treni annui va ricavato dagli annuari storici FS (non scaricati).
- **Binari nuovi per anno e per linea**: non disponibili come dato aperto. Eurostat dà solo il totale nazionale.
- **Tipologia di treni per anno**: Eurostat non la dà. TrainStats copre solo dal 2024.

---

## Traccia di analisi (bozza, solo sui CSV disponibili)

**Domanda guida**: cosa causa i ritardi e gli incidenti della ferrovia italiana, e quali cause spiegano i dati e quali no?

Ogni capitolo ha una domanda, un'ipotesi causa→effetto, i file CSV usati (cartella `csv/`) e i grafici previsti. Il meteo è nella sezione 13 (capoluoghi di regione, giornaliero): i punti in cui serve sono segnalati.

**Fonte di traffico di riferimento**: Eurostat `passeggeri-km` (2004–2025). Nel 2004–2010 coincide con ISTAT (controllo: 49.254 milioni di passeggeri-km nel 2004, identici nelle due fonti). Nel 2011 Eurostat ha un valore vuoto.

### Capitolo 1. Il traffico ha uno shock forte nel 2020 (5 grafici)
*Ipotesi*: il traffico segue shock esterni (guerra, pandemia), e con ritardo cambia la rete.
1. Passeggeri-km 2004–2025 (Eurostat). Evidenziare il 2020: −60% circa rispetto al 2019 (56.586 → 22.269 milioni).
2. Passeggeri 1921–2009 (ISTAT 17.3), con il buco 1943–45 segnato.
3. Estensione rete 1839–2009 (ISTAT 17.1), con il picco del 1942 (23.227 km).
4. Rete FS e concessioni 1921–2009: quota di ciascuna sul totale.
5. Passeggeri-km 2019–2023 (Eurostat): quanto tempo serve per tornare ai livelli del 2019 (56.586 milioni).

### Capitolo 2. Infrastruttura e domanda (4 grafici)
*Ipotesi*: l'elettrificazione precede la crescita dell'uso della rete (capacità → domanda).
6. Quota di binari elettrificati 1995–2024 (Eurostat) contro passeggeri-km, con ritardo di 1–5 anni.
7. Passeggeri-km per km di rete, Italia 2004–2024: l'intensità d'uso.
8. Locomotive a vapore contro elettriche 1921–2009 (ISTAT 17.2): quando il vapore sparisce.
9. Confronto europeo di passeggeri-km per km di rete, ultimo anno disponibile (Eurostat).

**Controllo di qualità**: 2004→2005 la rete totale passa da 22.277 a 22.999 km, con +742 km elettrificati. È probabilmente una riclassificazione, non una costruzione. Va segnalato.

### Capitolo 3. Più traffico = più incidenti? (5 grafici)
*Ipotesi A (esposizione)*: più chilometri percorsi, più incidenti. *Ipotesi B (comportamento e infrastruttura)*: gli incidenti dipendono da cause non legate al volume (pedoni, passaggi a livello).
10. Incidenti significativi 2010–2023 (ANSFISA + ERA) contro passeggeri-km (Eurostat), doppio asse.
11. Incidenti per milione di passeggeri-km, 2010–2023 (tasso di esposizione).
12. Scatter incidenti contro passeggeri-km, con 2020 evidenziato. **Test chiave**: nel 2020 il traffico scende di circa il 60% ma gli incidenti salgono (da 75 a 89). Se l'ipotesi A fosse vera, il 2020 dovrebbe avere meno incidenti.
13. Vittime (morti e feriti gravi) 2010–2023 per tipo di incidente, stacked.
14. Composizione degli incidenti: collisioni, deragliamenti, passaggi a livello, incidenti alle persone con materiale in movimento. Quota che sale nel tempo.

**Risultato atteso**: se il tasso per passeggeri-km cresce mentre il traffico cala, la causa principale non è il volume. Dato ANSFISA 2023: la quota di incidenti con indebita presenza di pedoni è il 77%, ma questo dato è nel PDF e non nei CSV: va estratto per completare il test.

### Capitolo 4. Controllo metodologico: le fonti sono confrontabili? (2 grafici)
*Ipotesi*: il cambio di definizione genera salti artificiali.
15. Incidenti ISTAT 2004–2013 (tav. 4.1) contro ANSFISA/ERA 2010–2013: stessi anni, soglie diverse. Il gap mostra quanto pesa la definizione.
16. Passeggeri-km ISTAT (1.1, totale) contro Eurostat 2004–2013: coincidenza attesa. Se differiscono, c'è un problema di perimetro.

### Capitolo 5. La puntualità: chi soffre e dove (5 grafici)
*Ipotesi A (domino dai nodi)*: i ritardi si propagano dai grandi nodi (Milano, Bologna, Roma, Napoli) ai treni AV e di mercato. *Ipotesi B (infrastruttura)*: le linee non elettrificate e a binario unico sono meno puntuali.
17. Puntualità RFI 2024 per categoria e mese, con il gap tra metodo NE e RFI (quota dei ritardi per cause esterne, circa 15 punti nel 2024).
18. Mappa di calore delle 15 DOIT per mese (2024). Trovare le DOIT più fragili.
19. Puntualità mensile delle sei stazioni contro la puntualità del mercato nazionale: se i nodi scendono insieme, il domino è plausibile.
20. Puntualità regionale annuale per DOIT contro quota di km non elettrificati della regione (file 2020): scatter, con verifica del legame tra infrastruttura e puntualità. Attenzione: DOIT e regioni non coincidono.
21. Emilia-Romagna 2019–2021: treni circolati contro puntualità a 5 minuti. Nel 2020 con pochi treni la puntualità regionale sale da 84,39% a 86,25%; nel 2021 con più treni il dato nazionale cala leggermente (92,83% → 92,60%). Ipotesi: congestione. **Solo 3 anni**: illustrazione, non prova.

### Capitolo 6. Cantieri: cause dei ritardi di esecuzione (3 grafici)
*Ipotesi*: varianti e sospensioni allungano i tempi di lavoro. I cantieri pesano sulla puntualità delle regioni dove sono concentrati.
22. OpenCantieri 2019 (interventi ferroviari, 49 righe): durata effettiva contro durata contrattuale, con varianti e sospensioni come variabili. Scatter con regressione semplice.
23. MIT storico RFI-ANAS 2016: distribuzione dei ritardi di fine lavori (data prevista contro data effettiva) per regione, quando la data effettiva è compilata.
24. Numero di interventi e importo finanziato per regione (2016) contro puntualità regionale 2024 per DOIT. Legame trasversale, da leggere come indicazione, non come prova.

**Nota**: i cantieri sono del 2016 e del 2019, la puntualità del 2024. Il legame è indiretto e va detto nel racconto.

### Cosa non si può dedurre con i CSV attuali
- **Meteo e incidenti per data**: il meteo giornaliero c'è (sezione 13, capoluoghi), ma gli incidenti sono solo annuali. L'esempio di fine 2024 non si può verificare.
- **Cause specifiche dei ritardi 2024**: mancano i lavori programmati di quell'anno e le cause dichiarate.
- **Puntualità del mercato per DOIT**: il PDF RFI la dà solo per il regionale.
- **Ritardi annuali nazionali prima del 2024**: non abbiamo una serie ufficiale nazionale, solo i tre anni dell'Emilia-Romagna.

### Dati da aggiungere per rendere più forte l'analisi
- Incidenti per categoria di persona e per pedoni, dalle tabelle ERA 2019 e ANSFISA 2023 (sono nel PDF, non ancora nei CSV). Permettono di testare l'ipotesi B nel dettaglio.
- Incidenti giornalieri per data e regione, per usare il meteo (sezione 13) nell'ipotesi "meteo → incidenti". Il meteo giornaliero per capoluogo è già disponibile.
- Cantieri 2024–2025, per testare il calo di luglio e agosto 2024.
