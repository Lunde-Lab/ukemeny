# Ukemeny

Middagsplaner som statiske sider på GitHub Pages. Data ligger i `uker/*.json`, `build.py` genererer `docs/`. Logo og hjemskjerm-ikoner ligger i `assets/` og kopieres til `docs/`. Forsiden viser alltid nyeste uke.

## Oppskriftsbibliotek
- `oppskrifter.json` er **fasiten** for alle oppskrifter (`nr`, `rett`, `stjerne`, `likte_ikke`, `tid`, `personer`, `alternativ`, `ingredienser`, `steg`). Ukefilene viser bare til dem med `nr`. `build.py` lager siden `docs/oppskrifter/` med alle.
- **Nummer:** hver oppskrift har et fast nummer. Ny oppskrift får høyeste nummer + 1. Nummer endres eller gjenbrukes aldri, og oppskrifter slettes ikke.
- **Endre en oppskrift** (brukeren viser gjerne til nummeret): rediger den i `oppskrifter.json`, kjør `python3 build.py`, commit og push. Endringen vises i alle uker der den er brukt. Handlelisten i ukefilene oppdateres ikke av seg selv, så juster den i nåværende og kommende uker.
- **Stjerne:** når brukeren sier at barna likte en rett, sett `"stjerne": true`, bygg, commit og push. Stjernen vises på siden. Fjern den med `false` hvis brukeren angrer.
- **Høytid:** retter med `"hoytid": true` skal bare brukes til høytider, aldri foreslås i en vanlig ukemeny.
- **Justerbar:** `"justerbar": true` gir knapper for antall personer og skalerer alle tall i ingredienslisten. Brukes bare der brukeren ber om det.
- **Likte ikke:** retter med `"likte_ikke": true` skal ikke foreslås igjen. Sett det når brukeren sier at barna ikke liker en rett.

## Bakst
`bakst.json` er egne oppskrifter for siden `docs/bakst/`, uten nummer og adskilt fra middagene. Bananmuffins med 1 egg er et bevisst unntak fra regelen om mat uten egg. Unntaket gjelder bare den oppskriften.

## Lage ny uke
1. Spør bare om det som mangler: hvilke dager. Antall personer er alltid **2 voksne og yngste barn** (`"2 voksne, 1 barn"`), med mindre brukeren sier at eldste barn er med (da `"2 voksne, 2 barn"`, og husk at begge barna tåler ikke nøtter). Ikke spør om antall personer.
   Se først i `oppskrifter.json`: foreslå gjerne stjernemerkede retter og retter som ikke er brukt på en stund (se hvilke `nr` ukefilene viser til), og gjenbruk oppskriften i stedet for å lage ny. Passer ikke mengdene til antall personer (se `personer`), skaler dem i handlelisten, og sjekk at alternativet for allergisk voksen fortsatt passer. Lag nye retter bare når biblioteket ikke har noe passende.
2. Foreslå planen som en kort tabell i svaret først (dag, middag, alternativ for allergisk voksen), med en kort næringsmerknad under (se «Næring»). Lag **ikke** filer før brukeren har godkjent.
3. Når planen er godkjent: lag `uker/ÅÅÅÅ-MM-DD.json` (dato for første dag), samme format som de eksisterende filene. Nye retter legges først inn i `oppskrifter.json`.
4. Kjør `python3 build.py`, sjekk at `docs/` ser riktig ut, commit og push til `main`. GitHub Pages publiserer fra `main` / `docs`.

## Allergier (gjelder all mat)
- **All mat er alltid uten nøtter og uten egg**, også alternativet til den allergiske voksne. Ingen unntak. Sjekk også ferdigvarer (pasta, brød, lompe, pizzabunn, kjøttboller, fiskepinner, saus, majones osv.) og velg oppskrifter og varer som finnes uten egg og nøtter. Men **ikke skriv «uten egg» eller «uten nøtter»** i oppskrifter, handlelister eller andre filer på siden. Familien vet det. Skriv heller ikke i oppskriftene at noe skal settes av eller holdes adskilt for den allergiske voksne; ta bare med stegene som trengs for å lage alternativet.
- Yngste barn: allergisk mot egg og nøtter.
- Eldste barn: allergisk mot nøtter.
- Den allergiske voksne: allergisk mot sjømat (inkl. fisk), fjørkre og egg. Selv tåler vedkommende litt egg, men det brukes ikke, fordi maten alltid er uten egg (yngste barn).
- Fisk og kylling går fint til barna og den andre voksne. Da får den allergiske voksne et eget alternativ (svin, storfe eller vegetar) med samme tilbehør. Skriv alternativet i feltet `alternativ`, ellers `"Samme"`.
- Ikke nevn navn på personer i filene. Siden er offentlig tilgjengelig.

## Næring (sjekk hver ukeplan mot dette)
Basert på Helsedirektoratets kostråd og tallerkenmodellen. Gjelder uken som helhet, ikke strengt for hver dag. **Alt skal føles naturlig for retten**: ikke tving inn tilbehør som ikke hører til (f.eks. brokkoli ved siden av pizza). Grønnsaker kommer heller inn i selve retten: i sausen, i fyllet, på pizzaen, eller som tilbehør som passer til.
- Hver middag har en proteinkilde, karbohydrater (helst poteter, fullkorn/grov pasta eller ris) og grønnsaker, på den måten som passer retten.
- Fisk til middag 2–3 ganger i uken, minst én gang fet fisk (laks, ørret, makrell). Fisken er for barna og den andre voksne. Den allergiske voksne får alternativ som vanlig.
- Begrens rødt kjøtt (kjøttdeig, svin, storfe) og bearbeidet kjøtt (skinke, pølser, bacon): ca. 350 g tilberedt rødt kjøtt per person per uke er rådet. Velg heller fisk, kylling og bønner.
- Maks én «tung» rett i uken (pizza, lasagne, burger, pølser), og ikke flere dager på rad.
- Variasjon: ikke de samme grønnsakene hver dag.
- **Den allergiske voksne** får mer rødt kjøtt enn anbefalt, siden fisk og fjørkre er utelukket. Tell det ikke mot grensen for vedkommende. Der det er naturlig, bruk **vegetar** som alternativ (f.eks. taco med bønner, pasta med grønnsakssaus, grønnsaksgryte med bønner) for å få ned rødt kjøtt. Vegetaralternativet er også uten egg og nøtter.
- **Ikke bruk linser.** Ingen spiser det.
- Kontroller tallene mot Helsedirektoratets gjeldende kostråd hvis det er tvil.

## Stil
- Norsk, kort og direkte.
- **Lørdag er kosedag:** god og trivelig mat som barna ser frem til, og det er greit å bruke litt mer tid (maks ca. 1 time). Det er naturlig ukens ene tunge rett (f.eks. pizza, lasagne, burger eller en god ovnsrett).
- Lettvint og barnevennlig. Én kjapp dag (maks ca. 20 min) hvis brukeren ber om det.
- Ikke gjenta samme rett ofte. Se på forrige ukers filer.
- Siden skal ikke ha «Sjekk»-merker eller allergi-bokser. Handlelisten ligger i en nedtrekksmeny (det gjør `build.py` allerede).
- Familien har airfryer og bruker den mye. Grønnsaker som skal stekes (f.eks. potetbåter og rotgrønnsaker) lages i airfryer. Grønnsaker som skal kokes (f.eks. brokkoli) kokes. Kjøtt og fisk skal aldri i airfryer.
- Mengder er anslag, tilpasset antall personer.
- Handlelisten har ikke basisvarer: olje, salt, pepper, krydder, sukker, hvetemel og lignende. De står bare i oppskriftene.

## JSON-format
`tittel`, `dager[]` (`dag`, `personer`, `nr`), `handleliste` (kategori → liste av `[vare, mengde]`).
