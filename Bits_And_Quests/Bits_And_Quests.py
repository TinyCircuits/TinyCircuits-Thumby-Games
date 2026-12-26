import gc, sys

GAME_DIR = "/Games/Bits_And_Quests"
if GAME_DIR not in sys.path:
    sys.path.append(GAME_DIR)

gc.collect()
import handoff
handoff.titulo_result = None
handoff.active = True
import title
handoff.titulo_result = title.run(GAME_DIR)
if "title" in sys.modules:
    del sys.modules["title"]
del title
del handoff
del GAME_DIR
del sys
gc.collect()
del gc
import game
