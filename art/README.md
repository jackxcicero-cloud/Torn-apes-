# How the art is made
Blender runs from Python: `pip install bpy numpy scipy scikit-image opencv-python-headless`

    python art/textures.py assets/tex
    python art/lobby.py assets/tex assets 24     # also house.py, play.py (the play place; softplay.py makes the nets and foam that break, tools/nav.py the routes), nurse.py (the morgue nurse), room.py (the old warehouse, not used now), school.py, carnival.py, candy.py, basement.py, den.py (the string room), sitcom.py, street.py, bedroom.py and station.py. `python art/ape.py OUT preview.png faceless` makes the dead one (saved as assets/faceless.glb) and `python art/halves.py assets/faceless.glb assets` tears it in two. host.py makes the man in the television, and `python art/ape.py OUT preview.png cast` the TV family (saved as assets/cast.glb)
    python art/cosmetics.py assets               # hats and accessories
    python art/rewards.py assets                 # prizes for beating the big modes, and their stand
    python art/fun.py assets                    # school upgrades, balloons, false teeth and the note
    python art/town.py assets/tex assets 24 diner   # the town: diner, lake, works, depot (one at a time)
    python art/train.py assets/tex assets 32     # the night train; conductor.py the Conductor
    python art/ring.py assets/tex assets 32      # the fighting ring; referee.py Mr. Bell
    python art/dock.py assets/tex assets 32      # the fishing dock; toy.py the toy factory, plush.py the sculpted toys in it
    python art/angler.py out                     # the Angler; copy angler.glb and angler_*.jpg to assets/
    python art/ape.py assets preview.png         # player ape
    python art/monster.py out preview.png        # writes out/ape.glb; copy it to assets/monster.glb
    python art/man.py out                        # the candy man; copy man.glb and man_*.jpg to assets/
    python art/teacher.py out                    # the teacher; copy teacher.glb and teacher_*.jpg to assets/
    python art/clown.py out                      # the clown; copy clown.glb and clown_*.jpg to assets/
    python art/lite.py assets                    # lighter player ape for crowds

    python art/voices.py joe.onnx assets/voice   # spoken lines

Voices: the butcher, the clown and the monster start from the Piper voice `en_US-joe-medium` (CC0), the teacher from SVOX Pico `en-GB` (Apache 2.0).
`van.py` is the candy van, used by lobby.py. `kit.py` holds the shared walls, furniture and light baking.

Player ape looks: `python art/ape.py OUT preview.png [tank|bones|stuffy|gloop|bolt]` (bodies in looks.py)
