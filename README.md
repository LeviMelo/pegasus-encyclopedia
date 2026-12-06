# Pegasus Encyclopedia

An atlas of Brazilian public health data: what each dataset observes, what every column means and where that meaning
comes from, and how the datasets connect — through shared identifiers, shared vocabularies, crosswalks and record
linkage.

Generated from the map of [pegasus_data](https://github.com/LeviMelo/pegasus_data) (PEGAr dados do SUS). Each build
is a dated edition pinned to the pegasus_data commit that produced it (`edition/edition.json`).

The site is in English at the root and in Portuguese under `/pt/`.

## Publishing a new edition

After the map in the pegasus_data home has been rebuilt, run, from this folder:

```powershell
C:/Users/Galaxy/miniconda3/envs/pegasus/python.exe tools/publish_edition.py
```

It is safe to run at any time, by hand or on a schedule. When the map and the code tables hold exactly what the latest
edition holds, it prints "Nothing to publish" and changes nothing. Otherwise it publishes the next edition as a GitHub
Release, and the site rebuilds from it.

- Design: [DESIGN.md](DESIGN.md)
- Working on this repository: [CLAUDE.md](CLAUDE.md)

Author: Levi de Melo Amorim — NEES and FAMED, Universidade Federal de Alagoas (UFAL).
Licence: MIT (code). The described data are public data of the Brazilian Ministry of Health, IBGE and the other
publishers named on each page.
