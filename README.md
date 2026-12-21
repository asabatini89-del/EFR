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

Il sito usa EGOSTA Next (Skillyas Studio), un font commerciale. Finché i file non ci sono, il sito usa Archivo.

Per attivarlo, metti i file webfont della licenza in `assets/fonts/`, in formato `.woff2`, con questi nomi:

| Peso | File |
| --- | --- |
| Light | `egosta-300.woff2` |
| Regular | `egosta-400.woff2` |
| Medium | `egosta-500.woff2` |
| SemiBold | `egosta-600.woff2` |
| Bold | `egosta-700.woff2` |
| ExtraBold / Black | `egosta-800.woff2` |

La versione araba resta in Cairo: EGOSTA, da quanto risulta, non include caratteri arabi.
