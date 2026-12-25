# How the art is made
Blender runs from Python: `pip install bpy numpy scipy scikit-image opencv-python-headless`

    python art/textures.py assets/tex
    python art/lobby.py assets/tex assets 24     # also house.py and room.py (the warehouse), 1 to 2 min each
    python art/cosmetics.py assets               # hats and accessories
    python art/ape.py assets preview.png         # player ape
    python art/monster.py out preview.png        # writes out/ape.glb; copy it to assets/monster.glb

`kit.py` holds the shared walls, furniture and light baking.
