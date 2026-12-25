# How the art is made
Blender runs from Python: `pip install bpy numpy scipy scikit-image opencv-python-headless`

    python art/textures.py assets/tex
    python art/lobby.py assets/tex assets 24     # also house.py, room.py (the warehouse), candy.py and basement.py
    python art/cosmetics.py assets               # hats and accessories
    python art/ape.py assets preview.png         # player ape
    python art/monster.py out preview.png        # writes out/ape.glb; copy it to assets/monster.glb
    python art/man.py out                        # the candy man; copy man.glb and man_*.jpg to assets/
    python art/lite.py assets                    # lighter player ape for crowds

`kit.py` holds the shared walls, furniture and light baking.
