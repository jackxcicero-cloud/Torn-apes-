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

## It's a simulation

Six channels, played alone, in `sim.js` and `channels.js`. Losing puts you back at the start of the channel you reached.

1. **Sitcom**: do what the man in the television says, then pull his plug.
2. **Missing**: rip down the five posters of you, dressed as you are now. Rip the wrong one and he climbs out of the dead one that follows you.
3. **Bedtime**: hold the closet shut, wind the lamp, and reach under the bed only while the eyes are closed.
4. **Security Cameras**: he only shows up on the TV you carry. Hit it when the picture goes. Pull three levers.
5. **No Signal**: pull the cable out hand over hand. Let go when he yanks.
6. **The lobby**: you got out. (The game never says otherwise. Spoiler: look in the mirror, then smash it three times.)

Beating all six wins the TV head.

## Accounts and mods

Everyone gets an account by itself the first time they open the game: no password, no email. The headset keeps a random key and logs in with it. Cosmetics, progress and best scores are saved with it. To use the same account on another headset, press NAME twice on the lobby computer and ENTER for a code. Clearing the browser's data loses the key, and also makes a new account, so a ban is not perfect.

Set these in the host's environment settings (on Render: Environment). Never put them in this repository or in a chat.

- `OWNER_CODE`: at least 8 letters and numbers, hard to guess. Press NAME twice on the lobby computer and type it to become the owner. Change it to remove every owner.
- `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`: a free Upstash Redis database. Without it, accounts, mods and bans are kept in `data/`, which free hosts erase on every restart.

The menu opens with X on the left controller, or M on a computer. Mods can mute, kick and ban for a day. The owner can also ban forever, unban, pick mods and read the log. Nobody can use it on the owner, and mods cannot use it on each other. The server checks every button (`server.js`, `accounts.js`).
