# Enrico Fulgenzi Racing · sito

Sito one-page in tre lingue:

- `index.html` italiano
- `en/index.html` inglese
- `ar/index.html` arabo, da destra a sinistra

## Modificare i testi

1. Le modifiche di struttura e i testi italiani vanno in `src/index.html`.
2. Le traduzioni inglese e araba stanno in `tools/i18n.py` (una riga per testo: italiano, inglese, arabo).
3. Rigenera le tre pagine:

```
python3 tools/build.py
```

Lo script elenca i testi italiani che non hanno ancora una traduzione.

## Sito per i team (`team/`)

Sito separato per ricambi, revisioni e formazione, rivolto agli altri team Porsche. Il marchio EFR compare solo nel piè di pagina ("Un servizio di"). Ha testi, immagini, font e build propri e non dipende dal sito principale: per spostarlo su un dominio suo basta copiare la cartella e cambiare `BASE_URL` in `team/tools/build.py`.

- Struttura e testi italiani: `team/src/index.html`
- Traduzioni inglese e araba: `team/tools/i18n.py`
- Rigenerare le pagine: `python3 team/tools/build.py`
- Scelte di direzione: `team/DIREZIONE.md`

### Vettura

La 911 Cup 2026 in livrea neutra si apre scorrendo e mostra cambio, motore, ammortizzatori, ricambi e pneumatici. Sono fotogrammi pre-renderizzati: il modello 3D non viene pubblicato. Senza JavaScript, o se i fotogrammi non si caricano, resta l'immagine `team/assets/auto-3d.webp`.

- Fotogrammi: `team/assets/auto-seq/`. Lettore: `team/src/3d/sequenza.js`, copiato in `team/assets/` da `build.py`
- Modello: `team/tools/3d/cup/`, script Blender da lanciare in quella cartella nell'ordine `base.py`, `f1.py` ... `f6.py`. Le misure (`obs.py`, `ba.json`) vengono dalle foto della vettura vera. Le foto e i file `.blend` non stanno nella repository, che è pubblica
- Carrozzeria di partenza con licenza CC BY-SA 4.0: crediti in `team/assets/LICENZA-auto.txt` e nel piè di pagina, da mantenere

Per rifare i fotogrammi (circa un'ora):

1. `python team/tools/3d/sequenza.py cup.blend cartella --n 12 --w 1440 --spp 12 --turn 24 --arrive 14` (`--part 0/2` divide il lavoro, riparte da dove si era fermato)
2. `python team/tools/3d/impacchetta.py cartella team/assets/auto-seq --n 12 --turn 24 --arrive 14 --sizes 1440,800 --q 74`

Il modulo non invia nulla da solo: prepara il testo della richiesta e apre l'email del visitatore verso info@enricofulgenzi.com.

## Pubblicazione

GitHub Pages, da branch, cartella root. Nessun passaggio di build sul server: le pagine generate sono già nella repository.

## Font EGOSTA Next

Il sito usa EGOSTA Next (Skillyas Studio), con licenza web. I file sono in `assets/fonts/`: `egosta-300.woff2` (Light), `egosta-400.woff2` (Regular), `egosta-700.woff2` (Bold).
Quando il font è caricato, i titoli vengono ridotti di circa il 20% perché EGOSTA è più larga di Archivo, che resta come riserva.
La versione araba usa Cairo, perché EGOSTA non ha caratteri arabi.
