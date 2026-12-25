# Torn Apes
A VR ape horror game that runs in the browser.

**Lobby:** portals, cosmetics room, and a computer for your name, color, settings and server.
**Modes:** Be the Monster (multiplayer: 1 monster hunts 20 apes for 3 minutes, computer apes fill empty spots), Lock the Doors, Survive.
**Outside:** a white van drives around the neighborhood. Do not get in.

## Run it with multiplayer
Host this folder anywhere that runs Node.js (for example a Render "Web Service"):

- Build command: `npm install`
- Start command: `npm start`

Open the address it gives you. The game and its multiplayer come from the same place, so there is nothing else to set up.
On plain web hosting (GitHub Pages) the game works, but solo. To connect it to a server running elsewhere, put that address in `SERVER` at the top of `net.js`.

## Change things
Speeds, timers, brightness and difficulty are in `TUNE` at the top of `engine.js`. The 3D art is built by the scripts in `art/`.
