# Piste Folgarida Marilleva e Campiglio

Mappa 3D delle piste, con GPS, percorsi, orario limite per il rientro, rifugi e uso senza rete. Non è una mappa ufficiale: sulle piste vale la segnaletica.

**Aprila qui:** https://pier21q.github.io/mappa-sci-folgarida/

## Metterla sul telefono (iPhone)

1. Apri il link in Safari con la rete attiva e aspetta che la mappa compaia.
2. Condividi → Aggiungi alla schermata Home.
3. Aprila dall'icona e tocca il mirino per attivare il GPS.

Da quel momento si apre anche senza rete. Le aperture mostrate sono le ultime scaricate, con l'ora.

## Come si aggiorna

Ogni mezz'ora, tra le 7 e le 17, `strumenti/stato.py` legge [piste](https://www.ski.it/it/live/piste) e [impianti](https://www.ski.it/it/live/impianti-aperti) da ski.it e salva il risultato nel ramo `stato`. GitHub può far partire il controllo con qualche minuto di ritardo.

## Dati

- Tracciati, edifici, laghi e strade: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Il lato Campiglio è ricavato dalla resa di [OpenSnowMap](https://www.opensnowmap.org).
- Aperture, lunghezze, dislivelli e orari: [ski.it](https://www.ski.it).
- Quote: Terrain Tiles (Mapzen/AWS).
- Bosco: [Sentinel-2 cloudless](https://s2maps.eu) di EOX IT Services GmbH (contiene dati Copernicus Sentinel modificati, 2016), CC BY 4.0.
- Foto (cartella `foto/`): Wikimedia Commons, ritagliate. Autore, licenza e pagina originale di ciascuna sono in `luoghi.json` e `c/luoghi.json`, campo `f`, e nella mappa sotto la foto ingrandita. Restano con la loro licenza.
- Grafica 3D: [three.js](https://threejs.org), MIT. Caratteri Barlow, OFL.
