# How the art is made
Blender runs from Python: `pip install bpy numpy scipy scikit-image opencv-python-headless`

    python art/textures.py assets/tex
    python art/room.py assets/tex assets 24      # warehouse + baked light (about 2 min)
    python art/ape.py assets preview.png         # player ape
    python art/monster.py out preview.png        # writes out/ape.glb; copy it to assets/monster.glb

Colours are the 6-digit codes in the "paint" section of ape.py. Game speeds and brightness are in TUNE at the top of game.js.
