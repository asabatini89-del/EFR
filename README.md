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

### Vettura 3D

La vettura neutra si apre scorrendo e mostra cambio, motore, ammortizzatori, ricambi e pneumatici. Se il browser non ha WebGL resta l'immagine `team/assets/auto-3d.webp`.

- Modello: `team/assets/auto.glb`, licenza CC BY-SA 4.0 (crediti in `team/assets/LICENZA-auto.txt` e nel piè di pagina, da mantenere)
- Codice: `team/src/3d/auto3d.js` (inquadrature in `STOPS`, colori in `FINISH`). Dopo una modifica:

```
npm i three@0.186 esbuild
npx esbuild team/src/3d/auto3d.js --bundle --minify --format=esm --target=es2022 --outfile=team/assets/auto3d.js
```

- Modello da rigenerare: `team/tools/3d/car3d.py` (Blender, circa 2 minuti), `team/tools/3d/optimize.mjs` e `team/tools/3d/ground.py` per l'ombra a terra (`team/assets/auto-ombra.webp`)

Il modulo non invia nulla da solo: prepara il testo della richiesta e apre l'email del visitatore verso info@enricofulgenzi.com.

## Pubblicazione

GitHub Pages, da branch, cartella root. Nessun passaggio di build sul server: le pagine generate sono già nella repository.

## Font EGOSTA Next

Il sito usa EGOSTA Next (Skillyas Studio), con licenza web. I file sono in `assets/fonts/`: `egosta-300.woff2` (Light), `egosta-400.woff2` (Regular), `egosta-700.woff2` (Bold).
Quando il font è caricato, i titoli vengono ridotti di circa il 20% perché EGOSTA è più larga di Archivo, che resta come riserva.
La versione araba usa Cairo, perché EGOSTA non ha caratteri arabi.

### Vettura: sequenza pre-renderizzata (pronta, non ancora usata dalla pagina)

Per usare un modello acquistato senza pubblicarlo: sul sito vanno solo le immagini.

1. `python team/tools/3d/sequenza.py vettura.glb cartella` rende i fotogrammi con Blender Cycles (`--part 0/4` divide il lavoro).
2. `python team/tools/3d/impacchetta.py cartella team/assets/auto-seq` crea i WebP in due misure, le maschere per i colori e `seq.json`.
3. Nella pagina `team/src/3d/sequenza.js` prende il posto di `auto3d.js`: stessa interfaccia, in più serve `base` (indirizzo della cartella). Togliere il precaricamento di `auto.glb`.

Il file del modello acquistato non va mai messo in questo repository, che è pubblico.
