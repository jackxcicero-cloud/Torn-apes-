# Grubby VR
A VR ape horror game that runs in the browser.

**Lobby:** portals, cosmetics room, and a computer for your name, color, settings and server.
**Modes:** Be the Monster (multiplayer: 1 monster hunts 20 grubs for 3 minutes, computer grubs fill empty spots), Lock the Doors, Night School (cheat on the test, distract the teacher), Broken Carnival (win three tickets before the clown takes you apart), Survive. Two more are hidden in the neighborhood: a white van, and a house across the street that keeps glitching (push the door open).
**Outside:** a white van drives around the neighborhood. Do not get in.

**Voice chat:** off until you switch it on at the computer (SETTINGS, VOICE CHAT). It works in private rooms; PUBLIC VOICE lets you talk to strangers too. Press SETTINGS twice to mute someone. Mouths move when people talk.

**Moving:** push off floors and walls with your hands. Push down hard to jump, pull back with one hand after the other to run, push off walls to climb. The joystick only turns you. On a computer: WASD and mouse.

## Run it with multiplayer
Host this folder anywhere that runs Node.js (for example a Render "Web Service"):

- Build command: `npm install`
- Start command: `npm start`

Open the address it gives you. The game and its multiplayer come from the same place, so there is nothing else to set up.
On plain web hosting (GitHub Pages) the game works, but solo. To connect it to a server running elsewhere, put that address in `SERVER` at the top of `net.js`.

## Change things
Speeds, timers, brightness and difficulty are in `TUNE` at the top of `engine.js`. The 3D art is built by the scripts in `art/`.

Escape the butcher (get in the FREE CANDY van and get back out) to win the milk carton body in the cosmetics room. Touch its stand to change whose face is missing.
