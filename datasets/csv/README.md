# CSV ferroviari: guida ai file

Tutti i file di questa cartella sono CSV con codifica UTF-8 e separatore virgola. Sono generati o copiati da `scripts/build_csv_datasets.py`, oppure estratti dal PDF RFI con `scripts/build_rfi_puntualita_csv.py`. La cartella contiene solo dati di fonte ufficiale: i dati TrainStats (non ufficiali) non sono qui.

Ci sono due tipi di file:

- **Tabelle "lunghe" ISTAT** (`istat_*`): una riga per ogni combinazione di anno, gruppo, categoria e indicatore. Hanno sempre le stesse 7 colonne (vedi sotto), così si possono filtrare e unire facilmente.
- **Tabelle originali** (`eurostat_*`, `regioni_*`): sono copie dei file scaricati, con il formato della fonte.

## Colonne delle tabelle ISTAT

| Colonna | Significato |
|---|---|
| `anno` | anno di riferimento (per la tavola 3.1, solo 2013) |
| `gruppo` | a quale insieme di imprese si riferisce: `GRANDI IMPRESE` (sopra 500 milioni di tonnellate-km o 200 milioni di passeggeri-km), `PICCOLE E MEDIE IMPRESE`, `TOTALE` (somma dei due), oppure `ITALIA`, `FS`, `TOTALE IMPRESE` quando la tavola non distingue |
| `categoria` | la voce della tavola: tipo di traffico, paese, tipo di treno, categoria merceologica... Vuota quando l'indicatore non ha sottocategorie |
| `indicatore` | la grandezza misurata (vedi le schede sotto) |
| `unita` | unità di misura, come da intestazione della tavola |
| `valore` | il numero. Vuoto quando la fonte riporta `*` (dato riservato), `-` (fenomeno inesistente) o `....` (dato non disponibile) |
| `nota` | nota della fonte che riguarda la riga, quando c'è |

Per le tavole ISTAT 2004–2013 la fonte è il file `Trasportoferr_2013.ods`, scaricato da istat.it. Per la 17.x la fonte è il capitolo 17 de *L'Italia in 150 anni*.

## Tabelle ISTAT 2004–2013

Fonte comune: indagine ISTAT sul trasporto ferroviario, pubblicata nel 2015. Le tavole descrivono le imprese ferroviarie operanti in Italia. Dal 2011 la composizione dei gruppi grandi e piccoli può cambiare di anno in anno, quindi i confronti tra anni per gruppo vanno fatti con cautela.

### `istat_tav1-1_passeggeri_per_dimensione_impresa_2004-2013.csv`
**Contenuto**: passeggeri trasportati e movimenti di treni passeggeri, per gruppo di imprese. Anni 2004–2013.
**Righe**: 120 (3 gruppi × 4 indicatori × 10 anni). Categoria sempre vuota.
**Indicatori**:
- `numero_passeggeri` (passeggeri): numero di passeggeri trasportati. Esempio: 728.177.437 nel 2004 (TOTALE).
- `passeggeri_km` (migliaia di passeggeri-km): passeggeri per chilometri percorsi. Esempio: 49.253.871 nel 2004.
- `percorso_medio` (km): distanza media percorsa da un passeggero. Esempio: 67,6 km nel 2004.
- `movimenti_treni_passeggeri` (migliaia di treni-km): chilometri percorsi dai treni passeggeri. Esempio: 298.467 nel 2004.

**Attenzione**: nel 2011 il numero di passeggeri delle piccole imprese scende da circa 216 milioni a 37 milioni. È il cambio di composizione dei gruppi, non un crollo reale.

### `istat_tav1-2_merci_per_tipo_traffico_e_impresa_2004-2013.csv`
**Contenuto**: merci trasportate, per tipo di traffico e gruppo di imprese. Anni 2004–2013.
**Righe**: 360.
**Categorie** (tipo di traffico):
- `Nazionale`: merci trasportate tra due luoghi in Italia.
- `Internazionale in entrata`: merci che entrano in Italia; per le tonnellate-km conta solo il tratto dentro il confine.
- `Internazionale in uscita`: merci che escono dall'Italia; idem.
- `Transito`: merci che attraversano l'Italia tra due luoghi esteri.
- `Totale`: somma delle precedenti.

**Indicatori**:
- `tonnellate` (tonnellate): quantità di merce. Esempio: 32.566.406 nazionale nel 2013 (gruppo TOTALE).
- `tonnellate_km` (migliaia di tonnellate-km): merce per chilometri. Esempio: 9.590.556 nazionale nel 2013.
- `percorrenza_media` (km): distanza media per tonnellata (categoria vuota).
- `movimento_treni_merci` (migliaia di treni-km): chilometri dei treni merci (categoria vuota).

Le tonnellate-km sono calcolate solo sul territorio italiano.

### `istat_tav2-1_passeggeri_grandi_imprese_per_destinazione_2004-2013.csv`
**Contenuto**: passeggeri delle grandi imprese, per tipo di tragitto (nazionale, internazionale, totale). Solo tragitti sul territorio italiano. Anni 2004–2013.
**Righe**: 90.
**Indicatori**: `passeggeri` (numero), `passeggeri_km` (migliaia di passeggeri-km), `percorrenza_media` (km).
**Esempio**: nel 2013 i passeggeri internazionali sono 3.125.960, con 805.749 migliaia di passeggeri-km.

### `istat_tav3-1_merci_grandi_imprese_per_gruppo_merceologico_2013.csv`
**Contenuto**: merci trasportate dalle grandi imprese per gruppo merceologico (classificazione NST/2007). Solo anno 2013.
**Righe**: 42 (21 categorie × 2 indicatori).
**Categorie**: i 20 gruppi merceologici più `Totale`, con i nomi completi come nella fonte.
**Indicatori**: `tonnellate` e `tonnellate_km`.
**Valori vuoti**: le categorie con `*` sono riservate (per esempio carbone e petrolio, o prodotti tessili).

### `istat_tav3-2_merci_pericolose_grandi_imprese_2004-2013.csv`
**Contenuto**: merci pericolose per categoria di pericolo (classificazione RID). Anni 2004–2013.
**Righe**: 280 (14 categorie × 2 indicatori × 10 anni).
**Indicatori**: `tonnellate` e `tonnellate_km`.
**Nota**: le materie radioattive hanno dati riservati per il 2011–2013.
**Esempio**: nel 2013 il totale delle merci pericolose è 7.253.165 tonnellate.

### `istat_tav3-3_merci_internazionali_in_uscita_per_paese_2009-2013.csv`
**Contenuto**: merci esportate per ferrovia dall'Italia, per paese di destinazione. Anni 2009–2013.
**Righe**: 80.
**Categorie**: singoli paesi (Austria, Belgio, Danimarca, Francia, Germania, Paesi Bassi) più aggregati (`Altri paesi Unione europea`, `Unione europea`, `Paesi extra-Ue`, `Totale`).
**Attenzione**: gli aggregati sono nella stessa colonna dei singoli paesi. Per sommare, usa solo i paesi singoli, o usa solo gli aggregati, altrimenti conti due volte.
**Indicatori**: `tonnellate` (tonnellate scaricate) e `tonnellate_km`.

### `istat_tav3-4_merci_internazionali_in_entrata_per_paese_2009-2013.csv`
**Contenuto**: merci importate in Italia per ferrovia, per paese di origine. Anni 2009–2013.
**Righe**: 90.
**Categorie**: come la 3.3, più `Altri paesi extra-Ue`.
**Indicatori**: `tonnellate` (tonnellate caricate) e `tonnellate_km`.

### `istat_tav3-5_trasporto_intermodale_per_unita_2009-2013.csv`
**Contenuto**: trasporto ferroviario intermodale, per tipo di unità di trasporto (container, semirimorchi, veicoli stradali accompagnati). Anni 2009–2013.
**Righe**: 55.
**Categorie**: `Container e casse mobili`, `Semirimorchi non accompagnati`, `Veicoli stradali accompagnati`, `Sconosciuto`, `Totale`.
**Indicatori**: `tonnellate`, `tonnellate_km`, `percorso_medio` (km; categoria vuota).
**Esempio**: nel 2013 il totale intermodale è 47.866.918 tonnellate.

### `istat_tav4-1_incidenti_ferroviari_gravi_2004-2013.csv`
**Contenuto**: incidenti ferroviari gravi, con morti e feriti gravi. Anni 2004–2013.
**Definizione**: incidente grave è un incidente che coinvolge un veicolo in movimento e causa un morto o un ferito grave, oppure danni oltre 150.000 €, oppure un'interruzione di oltre 6 ore (glossario ISTAT).
**Righe**: 630.
**Categorie** (tipo di incidente): `Collisioni`, `Deragliamenti`, `Incidenti a passaggio a livello`, `Incidenti a persone causati da materiale rotabile in movimento`, `Incendi al materiale rotabile`, `Altri`, `Totale`.
**Indicatori**:
- `numero_incidenti_gravi` (numero): quanti incidenti gravi.
- `morti_passeggeri`, `feriti_gravi_passeggeri`, `morti_personale`, `feriti_gravi_personale`, `morti_altri`, `feriti_gravi_altri`: morti e feriti gravi per tipo di persona coinvolta (persone).
- `morti_totale`, `feriti_gravi_totale`: totale delle tre categorie.

**Esempio**: nel 2004 ci sono stati 144 incidenti gravi in totale, con 59 morti e 87 feriti gravi.

## Tabelle storiche ISTAT (capitolo 17, 1839–2009)

Fonte: capitolo 17 de *L'Italia in 150 anni*, Sommario di statistiche storiche 1861–2010. Sono serie lunghe, quindi le definizioni cambiano nel tempo: vedi le note nella colonna `nota`.

### `istat_storico_tav17-1_rete_ferroviaria_km_1839-2009.csv`
**Contenuto**: lunghezza della rete ferroviaria in km, per gestione e scartamento. Una riga per anno, dal 1839 al 2009.
**Righe**: 1.521 (169 anni × 9).
**Categorie**: `FS` (Ferrovie dello Stato), `concessioni` (linee in concessione), `rete totale`.
**Indicatori**: `km_scartamento_normale`, `km_scartamento_ridotto`, `km_totale` (per ogni categoria).
**Anni mancanti**: 1943 e 1944 non sono nel testo sorgente (la rilevazione fu sospesa durante la guerra).
**Esempi**: 2.773 km nel 1861 (rete totale, da cap. 17, Tav. 17.1), 23.227 km nel 1942 (massimo storico), 16.686 km nel 2009.
**Note della fonte nella colonna `nota`**:
- fino al 1905: la gestione si riferisce alle linee esercitate nel 1906 (b);
- fino al 1942: estensione del Regno d'Italia ai confini del 1924 (c);
- dal 1986: non più linee a scartamento ridotto (a).

### `istat_storico_tav17-2_materiale_rotabile_FS_1921-2009.csv`
**Contenuto**: consistenza del materiale rotabile delle Ferrovie dello Stato (scartamento ordinario), per anno. Anni 1921–2009.
**Righe**: 522 (87 anni × 6).
**Categorie**: `mezzi di trazione` (totale), `locomotive`, `carrozze`, `bagagliai`, `carri`.
**Indicatori**: `mezzi_trazione_totale`, `locomotive_a_vapore`, `locomotive_elettriche`, `carrozze_e_rimorchi`, `bagagliai_e_postali`, `carri_merci_e_bestiame`. Unità: numero di mezzi.
**Anni mancanti**: 1944 e 1945.
**Esempio**: nel 1921 ci sono 5.953 mezzi di trazione, di cui 5.665 a vapore e 287 elettriche. Nel 1921 ci sono 125.186 carri merci.
**Nota**: fino al 1994 i dati sono inventariali, dal 1995 indicano il materiale effettivamente disponibile all'esercizio (a).

**Questa tabella è utile per l'elettrificazione**: il numero di locomotive elettriche mostra quando la trazione passa dal vapore all'elettrico.

### `istat_storico_tav17-3_traffico_passeggeri_e_merci_1921-2009.csv`
**Contenuto**: traffico ferroviario di viaggiatori e merci, per anno. Anni 1921–2009.
**Righe**: 348 (87 anni × 4).
**Categorie**: `traffico viaggiatori`, `traffico merci`.
**Indicatori e unità**:
- `viaggiatori` (migliaia di viaggiatori).
- `passeggeri_km` (milioni di passeggeri-km).
- `tonnellate_caricate` (migliaia di tonnellate): solo merce trasportata per il pubblico (a).
- `tonnellate_km` (milioni di tonnellate-km).

**Esempi**: 112.815 migliaia di viaggiatori nel 1921; 586.015 nel 2009. Passeggeri-km da 6.430 milioni (1921) a 44.404 (2009). Tonnellate-km da 8.620 milioni (1921) a 15.224 (2009).
**Anni mancanti**: 1944 e 1945.

**Questa è la serie più lunga per il traffico** (viaggiatori e merci) disponibile nei dati scaricati.

## Eurostat (copie dei file scaricati)

Le cinque tabelle hanno lo stesso formato, quello SDMX-CSV di Eurostat. Ogni riga è un valore per un paese e un anno.

| Colonna | Significato |
|---|---|
| `DATAFLOW` | identificativo della tabella Eurostat |
| `LAST UPDATE` | ultimo aggiornamento della tabella |
| `freq` | frequenza: `A` = annuale |
| `unit` | unità di misura (vedi sotto) |
| `geo` | paese: `IT` = Italia; sono presenti 34–39 paesi |
| `TIME_PERIOD` | anno |
| `OBS_VALUE` | valore |
| `OBS_FLAG`, `CONF_STATUS` | segnalazioni di qualità del dato (vuote quando il dato è normale) |
| dimensioni extra | vedi la scheda di ogni file |

### `eurostat_passeggeri_e_passeggeri-km_paesi_2004-2025.csv`
**Contenuto**: passeggeri trasportati per ferrovia e passeggeri-km, per paese. Anni 2004–2025.
**Unità** (`unit`): `THS_PAS` = migliaia di passeggeri; `MIO_PKM` = milioni di passeggeri-km.
**Righe**: 1.431.
**Esempio Italia**: 49.254 milioni di passeggeri-km nel 2004, 55.566 nel 2025.

### `eurostat_passeggeri_per_tipo_traffico_paesi_2004-2025.csv`
**Contenuto**: come sopra, ma diviso per tipo di traffico. Anni 2004–2025.
**Colonna extra** `tra_cov`: `TOTAL` (totale), `NAT` (nazionale), `INTL` (internazionale), `INTL_IN` (internazionale in entrata), `INTL_OUT` (internazionale in uscita).
**Unità**: come sopra.
**Righe**: 5.419.

### `eurostat_merci_tonnellate_e_tonnellate-km_paesi_2004-2025.csv`
**Contenuto**: merci trasportate per ferrovia, per paese. Anni 2004–2025.
**Unità**: `THS_T` = migliaia di tonnellate; `MIO_TKM` = milioni di tonnellate-km.
**Righe**: 1.431.
**Esempio Italia**: 22.183 milioni di tonnellate-km nel 2004, 23.299 nel 2025.

### `eurostat_merci_per_tipo_traffico_paesi_2003-2016.csv`
**Contenuto**: come sopra, per tipo di traffico. Anni 2003–2016 (la serie si interrompe nel 2016).
**Colonna extra** `tra_cov`: `TOTAL`, `NAT`, `INTL`, `INTL_IN`, `INTL_OUT`, `TRS` (transito).
**Righe**: 5.680.

### `eurostat_rete_km_totale_elettrificata_paesi_1990-2024.csv`
**Contenuto**: lunghezza della rete ferroviaria in km, per paese. Anni 1990–2024.
**Colonna extra** `tra_infr`: `TOTAL` (totale), `RT_ELC` (binari elettrificati), `RT_NELC` (binari non elettrificati).
**Unità**: `KM`.
**Righe**: 2.918.
**Esempio Italia**: 22.028 km nel 1995, 24.636 km nel 2024. Di cui elettrificati: 16.116 km (1995), 19.957 km (2024).

**Attenzione**: non è la stessa misura di RFI. Eurostat sembra usare i km di binario; RFI riporta i km di linea (12.413 km elettrificati nel 2026). Verifica nei metadati Eurostat prima di confrontare le due fonti.

## Incidenti, cantieri e puntualità prima del 2024

Questi file vengono da fonti ufficiali trovate nella ricerca (PDF e open data). Ogni numero è stato controllato con il totale ufficiale della tabella di origine.

### `ansfisa_incidenti_significativi_per_tipo_2010-2023.csv`
**Contenuto**: numero di incidenti significativi sulla rete ferroviaria italiana, per tipo di incidente, per anno. Dal 2010 al 2023.
**Fonti**: `ERA 2019` (anni 2010–2019) e `ANSFISA 2023` (anni 2014–2023). Il 2014–2019 è presente in entrambe le fonti: filtra la colonna `fonte` per non contare due volte.
**Colonne**: `anno`, `fonte`, `tipo_incidente`, `numero_incidenti_significativi`. Il tipo `TOTALE` è la somma delle altre categorie.
**Definizione**: incidente significativo è un incidente con morti o feriti gravi, o con danni rilevanti, secondo la classificazione europea (ERA). Non è lo stesso del dato ISTAT 2004–2013 (`istat_tav4-1_*`), che usa un'altra soglia.
**Esempi**: 109 incidenti significativi nel 2014, 113 nel 2023 (il valore più alto della serie). Nel 2023 le cause più frequenti sono l'indebita presenza di pedoni (87 su 113), dato che emerge dalla distribuzione per macro-causa del PDF.
**Avvertenza**: per il 2019 le due fonti danno 76 incidenti (ERA) e 75 (ANSFISA). Piccola differenza di revisione del dato.

### `ansfisa_vittime_per_tipo_incidente_2010-2023.csv`
**Contenuto**: morti e feriti gravi (1 morto = 1 ferito grave, come da fonte) per tipo di incidente, per anno. Dal 2010 al 2023. Stesse fonti e stessa struttura del file precedente, con la colonna `morti_e_feriti_gravi`.
**Esempi**: 94 vittime nel 2014, 158 nel 2018 (il valore più alto della serie, con 37 vittime tra i deragliamenti), 102 nel 2023. Nel 2023 la categoria "incidente alle persone con materiale rotabile in movimento" conta 96 vittime su 102: nel PDF ANSFISA l'incidente più grave del 2023 è quello di Brandizzo, che rientra in questa categoria.
**Avvertenza**: anche qui 2019 differisce di poco tra le due fonti (collisioni 2 contro 3, materiale rotabile 52 contro 51).

### `er_puntualita_annuale_treni_contratto_2019-2021.csv`
**Contenuto**: puntualità annuale dei treni a contratto con la Regione Emilia-Romagna, sulla rete nazionale e sulla rete regionale. 2019, 2020 e 2021.
**Fonte**: relazioni di monitoraggio della Regione Emilia-Romagna (capitolo 4, par. 4.3.1), pubblicate nel 2020, 2021 e 2022.
**Colonne**: `anno`, `rete`, `treni_circolati`, `puntualita_entro_5_min_percentuale`, `puntualita_entro_15_min_percentuale`, `fonte`.
**Esempi**: nel 2019 la rete regionale è al 84,39% entro 5 minuti, nel 2021 all'89,70%. I treni circolati sulla rete regionale passano da 73.091 nel 2019 a 58.079 nel 2020 e 71.186 nel 2021 (il calo del 2020 è dovuto alla pandemia).
**Limiti**: solo 3 anni e solo per l'Emilia-Romagna. I valori mensili sono nelle figure delle relazioni, non nel testo, quindi non sono estratti.

### `opencantieri_interventi_strategici_kpi_2019.csv`
**Contenuto**: interventi strategici di opere pubbliche (ferrovie, strade, metropolitane) con stato, importi, date di inizio e fine lavori e indicatori KPI. 127 righe, dati aggiornati al 31/12/2019.
**Fonte**: MIT, OpenCantieri, dati.mit.gov.it (dataset "interventi-strategici").
**Settori**: il file contiene 49 interventi di ferrovie, 40 di strade, 29 di metropolitane e altri.
**Colonne principali**: `ID`, `Settore`, `Nome Intervento`, `Nome Lotto`, `Stato`, `Importo Contrattuale`, `Data Inizio Lavori`, `Data Fine Lavori`, `Data Inizio Esercizio`, `KPI 1 IAL`…`KPI7 ISA`.
**Limiti**: è fermo al 2019. Le date sono in formato `gg/mm/aaaa`, ma alcune sono vuote, come succede nei dati di avanzamento.

### `mit_storico_contratti_programma_rfi_anas_2016.csv`
**Contenuto**: interventi previsti dai contratti di programma RFI e ANAS, con CUP, descrizione, localizzazione (regione, provincia, comune, coordinate), importo finanziato, date previste e effettive di inizio e fine lavori. 928 righe.
**Fonte**: MIT, dati.mit.gov.it (dataset "storico interventi previsti dai contratti di programma RFI e ANAS"). Aggiornato al 12/02/2016 secondo il nome del file.
**Uso**: utile per capire quali cantieri ferroviari erano previsti e in quale regione. Non dice quando sono stati effettivamente chiusi per la maggior parte dei casi.
**Encoding**: il file originale era in latin-1; qui è convertito in UTF-8.

## Cosa manca per puntualità, incidenti e cantieri

- **Puntualità RFI prima del 2024**: non ho trovato un documento ufficiale RFI con serie annuali o mensili per il 2018–2023. Esistono relazioni regionali (Emilia-Romagna per 2019–2021, incluse; Marche per 2017 e 2019, non scaricate perché il link non risponde; Piemonte per il 2018–2019, non scaricata).
- **Incidenti 2024**: la cifra di 103 incidenti significativi per il 2024 circola su stampa, ma non ho trovato la relazione ANSFISA 2024 in forma ufficiale. Non è inclusa.
- **Cantieri 2024–2025**: non ho trovato un dataset ufficiale aggiornato. OpenCantieri è fermo al 2019 e il dataset RFI-ANAS al 2016.

## RFI: puntualità 2024 (consuntivi e obiettivi)

### `rfi_puntualita_2024_consuntivi_e_obiettivi.csv`
**Fonte**: RFI, "Dati Puntualità – Consuntivi 2024 – Obiettivi 2025", pubblicato il 28/02/2025 (PDF di 12 pagine, scaricato in `datasets/rfi/`). Ufficiale, ma senza accesso ai dati grezzi.
**Cosa misura**: la percentuale di treni che arrivano a destino entro una soglia (5 minuti, o 30 per il merci). Mensile e annuale, 2024.
**Righe**: 1.062. Una riga per ogni valore: tabella, categoria, mese (o anno) e percentuale.

**Colonne**:
- `tabella`: quale tabella del PDF (intera rete, per DOIT, per località, nuovi raggruppamenti, consuntivo o obiettivo).
- `definizione`: `Nessuna Esclusione` (conta tutti i ritardi) oppure `RFI (*)` (con esclusioni RFI, non dettagliate nel PDF).
- `raggruppamento`: come sono raggruppate le categorie (vedi sotto).
- `categoria`: la riga della tabella (tipo di treno, stazione, direzione).
- `soglia_minuti`: 5 o 30.
- `periodo`: `GEN`…`DIC` oppure `ANNO`. `tipo_periodo` dice se è mensile o annuale.
- `colonna_extra`: per le colonne fuori dai 12 mesi, `CONSUNTIVO 2024`, `OBJ 2024` o `OBJ 2025`. Vuota per i mesi.
- `puntualita_percentuale`: il valore in %; vuoto se la fonte riporta `-`.
- `fonte`: la pagina del PDF da cui viene la riga.

**Tipi di treno** (intera rete, prime tabelle): `MERCATO`, `SERVIZIO UNIVERSALE`, `REGIONALE`, `MERCI` (soglia 30 minuti). Il significato dei primi due è la nostra lettura (treni commerciali il primo, servizio pubblico il secondo): il PDF non lo spiega. La tabella "nuovi raggruppamenti" distingue `MERCATO AV`, `MERCATO LP NON AV`, `OSP LP`, `OSP REGIONALI`, `MERCI`. Le sigle AV (alta velocità), LP (lunga percorrenza) e OSP (obbligo di servizio pubblico) sono le abbreviazioni usate nei documenti ART/ISTAT (es. glossario OSP nella nota ART).

**Regioni**: le tabelle per regione usano le 15 Direzioni Operative Infrastruttura Territoriale (DOIT): Torino, Milano, Verona, Venezia, Trieste, Genova, Bologna, Firenze, Ancona, Roma, Napoli, Bari, Reggio Calabria, Palermo, Cagliari. **Non coincidono esattamente con i confini regionali** (nota del PDF). Non c'è un dato per regione in senso stretto.

**Stazioni**: la tabella `Treni mercato, intermedia per località` dà la puntualità in arrivo a sei stazioni (Milano Centrale, Reggio Emilia AV Mediopadana, Bologna AV, Firenze SMN, Roma Termini, Napoli Afragola), solo per treni in prosecuzione con fermata commerciale.

**Esempi**:
- intera rete, consuntivo 2024, metodo NE: mercato 61,5%, servizio universale 63,5%, regionale 88,9%, merci 57,8%;
- intera rete, consuntivo 2024, metodo RFI: mercato 77,23%, servizio universale 77,47%, regionale 94,73%, merci 86,36%;
- DOIT Cagliari, consuntivo 2024, NE: 96,1%; DOIT Milano, NE: 80,2%.

**Avvertenze**:
- la nota del PDF dice che i dati sono **consolidati fino al 31/07/2024**, ma il titolo parla di consuntivi 2024. Va verificato quale sia il periodo effettivo.
- Il PDF ha un errore: a pagina 8, la riga di Cagliari riportava `9845` al posto di `98,45`. Lo script ha inserito la virgola (il valore è nel campo `colonna_extra` = `OBJ 2025`).
- Le due definizioni (NE e RFI) non sono confrontabili direttamente: la NE è più bassa.

## Regioni (Puglia, copia)

### `regioni_rete_ferroviaria_km_2020.csv`
**Contenuto**: rete ferroviaria per regione nel 2020, con km totali e km non elettrificati.
**Righe**: 20 (le regioni italiane). Trentino-Alto Adige ha valori `-` (non disponibili).
**Colonne**:
- `Regione`
- `totale_KM`: km totali (virgola per le migliaia, formato italiano).
- `non_elettrificata_KM`: km non elettrificati.
- `non elettrificata_PERC`: percentuale di km non elettrificati sul totale.

**Esempio**: Sardegna, 427 km, tutti non elettrificati (100%). Sicilia, 1.369 km, di cui 578 non elettrificati (42,2%).

**Attenzione**: la fonte è un file del portale dati.puglia.it. Non è chiaro se le misure siano km di linea o di binario, e il file riguarda un solo anno.

## Cosa non c'è in questa cartella

- Le serie annuali di binari nuovi per linea: non disponibili come dato aperto.
- Il numero di treni per anno prima del 2024: per il periodo 1921–2009 le tavole storiche danno la consistenza del materiale rotabile e il traffico, ma non il numero di treni circolati.
- Il Prospetto Informativo della Rete di RFI: non ancora scaricato.
- I ritardi giornalieri dei treni in forma ufficiale: non esistono in formato aperto. I dati TrainStats (non ufficiali) restano in `datasets/trainstats/`, fuori da questa cartella.
