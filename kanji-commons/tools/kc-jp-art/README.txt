Generators for tilesets/kc-jp (pure PIL, integer pixel grid, no anti-aliasing).
  python3 -I tools/kc-jp-art/kcjp_build.py   -> tilesets/kc-jp/*.png|.tsj|pieces.json, entities/, public/kc-jp-entities/
  python3 -I tools/kc-jp-art/specimen.py     -> maps/jp-specimen/jp-specimen.tmj|.wam  (env JP_WALL/JP_TATAMI/JP_CHAIR/JP_TABLE)
  python3 -I tools/kc-jp-art/inv.py          -> docs/art-jp/*.png contact sheets
p_*.py hold the pieces; pxlib.py the LimeZu palette + primitives. Paths are set in pxlib.py (SP/K).
