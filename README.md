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
