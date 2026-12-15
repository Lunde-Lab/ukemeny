# Ukemeny

Middagsplaner som statiske sider på GitHub Pages. Data ligger i `uker/*.json`, `build.py` genererer `docs/`. Logo og hjemskjerm-ikoner ligger i `assets/` og kopieres til `docs/`. Forsiden viser alltid nyeste uke.

## Lage ny uke
1. Spør bare om det som mangler: hvilke dager og hvor mange voksne/barn per dag.
2. Foreslå planen som en kort tabell i svaret først (dag, middag, alternativ for allergisk voksen). Lag **ikke** filer før brukeren har godkjent.
3. Når planen er godkjent: lag `uker/ÅÅÅÅ-MM-DD.json` (dato for første dag), samme format som de eksisterende filene.
4. Kjør `python3 build.py`, sjekk at `docs/` ser riktig ut, commit og push til `main`. GitHub Pages publiserer fra `main` / `docs`.

## Allergier (gjelder all mat)
- Alt felles er **uten nøtter** og **uten egg**.
- Én voksen tåler ikke egg, sjømat (inkl. fisk) eller fjørkre.
- Ett barn tåler ikke egg. Begge barna tåler ikke nøtter.
- Fisk og kylling går fint til barn og den andre voksne. Da får den allergiske voksne et eget alternativ (svin, storfe eller vegetar) med samme tilbehør. Skriv alternativet i feltet `alternativ`, ellers `"Samme"`.
- Ikke nevn navn på personer i filene. Siden er offentlig tilgjengelig.

## Stil
- Norsk, kort og direkte.
- Lettvint og barnevennlig. Én kjapp dag (maks ca. 20 min) hvis brukeren ber om det.
- Ikke gjenta samme rett ofte. Se på forrige ukers filer.
- Siden skal ikke ha «Sjekk»-merker eller allergi-bokser. Handlelisten ligger i en nedtrekksmeny (det gjør `build.py` allerede).
- Mengder er anslag, tilpasset antall personer.

## JSON-format
`tittel`, `dager[]` (`dag`, `personer`, `rett`, `alternativ`, `tid`, `ingredienser[]`, `steg[]`), `handleliste` (kategori → liste av `[vare, mengde]`).
