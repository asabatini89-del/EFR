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

## Pubblicazione

GitHub Pages, da branch, cartella root. Nessun passaggio di build sul server: le pagine generate sono già nella repository.

## Font EGOSTA Next

Il sito usa EGOSTA Next (Skillyas Studio), con licenza web. I file sono in `assets/fonts/`: `egosta-300.woff2` (Light), `egosta-400.woff2` (Regular), `egosta-700.woff2` (Bold).
Quando il font è caricato, i titoli vengono ridotti di circa il 20% perché EGOSTA è più larga di Archivo, che resta come riserva.
La versione araba usa Cairo, perché EGOSTA non ha caratteri arabi.
