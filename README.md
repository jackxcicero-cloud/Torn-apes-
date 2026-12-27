# Grubby VR
A VR ape horror game that runs in the browser.

**Lobby:** portals, cosmetics room, and a computer for your name, color, settings and server. Around the house is a whole town (`town.js`): Grubbies with its parking lot to the east, the lake and the fishing dock behind it (you can swim), the Toy Factory to the south-west, Grub Central Station to the north-west. Signposts outside the house point the way.
**Modes:** Be the Monster (1 monster hunts 20 grubs for 3 minutes in a huge three-floor play place that fills the whole building: grab a net and tear a hole in it, punch foam until it dents, splits and bursts, ride slides and tubes; it picks grubs up, pulls parts off and throws them; losing ears or eyes makes you deaf or blind), Lock the Doors, Night School (cheat on the test, distract the teacher), Broken Carnival (win three tickets before the clown takes you apart), Stitched (you are sewn to another grub by the hand; one player is the Butcher and walks with the joystick).
**Hidden in the neighborhood:** a white van, a house that keeps glitching, somebody in a window, and a trail with no sign.
**Night School:** five classes a night in a room of 20 desks, a different mix every time: copy a letter, add up two students' numbers, pass a note, bring her an apple, find the fake student, and always her own desk last. Between classes you pick one of three things: telescope (hold it to your eye), big eraser, quiet shoes, hall pass, chatter teeth or alarm clock. Surprises: Teacher Says (computer: hold Q for hands up) and lights out.

**Broken Carnival:** each booth has two games and every visit picks a different set (knock em down / feed the clown, bop / copy the clowns, find the eye / steal his teeth). Between games the clown starts a surprise: freeze dance, hide and seek or red balloons. Winning one gives a second chance.

**Together:** you join the public lobby with the most people. Every mode shows the friends who are in it with you. Be the Monster, Stitched, Your Turn To Be Dead, The Thing Wearing Steve, The Sleepover, Grubbies and The Toy Factory are full multiplayer rounds. Lock the Doors has one shared monster and shared locks, Night School one shared teacher, and in the carnival everybody's tickets count together. In FREE CANDY and the television you can see and hear each other, but each player has their own scares. Computer players fill in when you are alone.

**Voice chat:** off until you switch it on at the computer (SETTINGS, VOICE CHAT). It works in private rooms; PUBLIC VOICE lets you talk to strangers too. Press SETTINGS twice to mute someone. Mouths move when people talk.

**Monster copies me:** in The Thing Wearing Steve the monster moves and talks like the player it took. For that your own headset remembers how you moved for the last two minutes and your last ten sentences in this room. It stays in memory on your headset, is never saved, and is gone when you change rooms or close the game. The server and database keep none of it. If the monster takes you, your headset plays it to the friends in that round. It is on by default; switch it off in SETTINGS (MONSTER COPIES ME).

**Moving:** push off floors and walls with your hands. Push down hard to jump, pull back with one hand after the other to run, push off walls to climb. The joystick only turns you. On a computer: WASD and mouse.

## Run it with multiplayer
Host this folder anywhere that runs Node.js (for example a Render "Web Service"):

- Build command: `npm install`
- Start command: `npm start`

Open the address it gives you. The game and its multiplayer come from the same place, so there is nothing else to set up.
On plain web hosting (GitHub Pages) the game works, but solo. To connect it to a server running elsewhere, put that address in `SERVER` at the top of `net.js`.

## Change things
Speeds, timers, brightness and difficulty are in `TUNE` at the top of `engine.js`. The 3D art is built by the scripts in `art/`. `maps.js` holds walking routes: run an art script with 0 samples for a plan, then `tools/nav.py`. The gore is modeled in Blender (`art/gore.py`); `gore.js` gives it physics.

Escape the butcher (get in the FREE CANDY van and get back out) to win the milk carton body in the cosmetics room. Touch its stand to change whose face is missing.

## Secrets

- **Your Turn To Be Dead** (`dead.js`): follow the trail at the edge of the neighborhood through the woods to the open grave. Lie on the slab, hold still while it looks at you, push other bodies off their tables to send it there, and get out of the red door.
- **The Thing Wearing Steve** (`steve.js`): wave at the man in the window across from yours (Q on a computer). Find out who it is wearing and vote at the board by the fireplace. Its body rots after a while and it takes somebody new.
- **The Sleepover** (`sleep.js`): climb from the loft into the attic and touch a card behind the spirit board to wake Tucker. You all wake up in different corners of a blanket fort (the play place, redressed) with 30 seconds to find each other, then last 3 minutes. Right trigger shoots foam darts, left grip stuffs a doorway with pillows (click and E on a computer). Three darts free a friend he has grabbed. Three levels, each one worse.
- **The Toy Factory** (`toy.js`): walk into the factory across the street from Grubbies. The belt carries you through a stamper, a fitter, a paint booth and an oven. Tear open the toys on the belt to find keys, put them in the four levers and pull. Rip off toy parts that get stuck to you: three and you are a toy, and friends have to wind up the key in your back. The Nutcracker only takes what is off the belt; the key in his own back stops him for a few seconds. With all four machines off, the loading door opens.
- **The Fishing Dock** (`dock.js`): walk to the end of the long pier at the lake. Touch a reel to drop a line, wait for the bell, crank it in, and stop cranking while it fights. The last catch is the boat key: pull the cord and get in. Count the lanterns: the extra one is the Angler, and he lunges at whoever is fishing there. When he walks the pier he only sees what moves. Smack his light to free a friend. A friend who went under can be fished out. You can swim: pull the water back with your hands (computer: W swims where you look, Space up, Shift down), look down to dive, press on the planks to climb out. Things lying on the bottom count as catches. The Angler comes for anyone in the water, but not if they lie still in the weeds.
- **The Night Train** (`train.js`): go through Grub Central Station and step into the open carriage. Five cars to the engine: find the key in the bunks (leave the snoring ones shut), then fight the Conductor for every car after that. He guards against wild swinging. Watch his arms: hold your weapon up to BLOCK (just in time knocks him off balance), step BACK from the slam, HIT HIM before he grabs, then hit him while he is open or get behind him. If he hits you there is no opening, and if he grabs you he heals. Knock him down right next to the fire to finish him, then pull the brake. Without a headset: click hits, R hits hard, F blocks.
- **Stitch Fight** (`ring.js`): the cellar door in the factory yard. Everybody against everybody, up to eight, last one standing wins; computer fighters fill the ring up to four. Hit an arm often enough and it comes off: throw it, hit somebody with it, or hold it to your shoulder (E on a computer) to sew it on, whoever it belonged to. Hands up (F) blocks, and a block at the last moment knocks the attacker off balance; a hard swing (R) breaks a block. Knocked out you are a crawling hand that can grab feet. Mr. Bell, the referee, pulls the levers: saws, fists out of the walls, a hole in the floor, darkness. The rules are `RingParty` in `party.js`.
- **Prizes** (`PRIZES` in `game.js`): beating the Sleepover, Grubbies, the Toy Factory, the Fishing Dock, the Night Train and a Stitch Fight wins a pet moon, a Grub of the Month apron, a wind-up key, a rubber raincoat and hat, a travel suitcase, and a champion belt. They stand with the cosmetics. Anyone who beat a mode before gets the prize too.
- **Grubbies** (`grub.js`): walk into the restaurant down the street. night shift from midnight to six (10 minutes). Touch ANSWER when the speaker rings and the camera shows a car, HANG UP when it does not. Touch the grill, fryer and shake machine to cook, touch again to pick up, put it in the bag and touch SERVE. Not everybody in a car is a grub: close the SHUTTER on those. Inside, take care of the freezer, the fryer, the breathing burger (trash it), the power (back room), Grubbie the mascot (keep looking at him or touch him) and any worker who should not be there (ALARM), the sink, the phone in the office, the front door and a grill fire (extinguisher). Rush hour, 3 AM and inspections happen to everybody at once: hold still while the Manager looks at you. Fired players come back at the next hour. Three mistakes bring out the Manager. The alarm chases him off and frees a friend.

The rounds of both are refereed by the server in `party.js`.

## It's a simulation

Six channels, in `sim.js` and `channels.js`. Losing puts you back at the start of the channel you reached.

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

The menu opens with X on the left controller, or M on a computer. Mods can mute, kick and ban for a day. The owner can also ban forever, unban, pick mods, read the log, and use the FUN page (fly, super speed, always be the monster, cannot be grabbed, invisible, big heads, moon jumps, confetti, bring everyone). Nobody can use it on the owner, and mods cannot use it on each other. The server checks every button (`server.js`, `accounts.js`).
