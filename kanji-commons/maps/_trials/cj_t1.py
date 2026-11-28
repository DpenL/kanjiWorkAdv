import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-KanKyouKen/c7ffb529-6d00-5a67-943b-eb0431a6c49a/scratchpad/kc-world/maps/_trials")
import wamlib as wl
K = wl.K
MI = "LimeZu Modern Interior"
KJ = "KC Japanese"
w = wl.load(f"{K}/maps/_trials/orig/common-jp.wam")

# 1 meeting table -> one zataku, six zaisu re-spaced (offsets as in the washitsu)
TX, TY = 512, 160
t1 = wl.find(w, "Japanese Wood Table:#AF6349", 519, 165)
t2 = wl.find(w, "Japanese Wood Table:#AF6349", 565, 165)
wl.swap(w, t1, f"{KJ}:Zataku Long Table:#B06D4A:Down", TX, TY)
del w["entities"][t2]
wl.move(w, wl.find(w, "Japanese Chair:#B48F54:Down", 544, 122), TX + 18, TY - 44)
wl.move(w, wl.find(w, "Japanese Chair:#B48F54:Down", 576, 122), TX + 78, TY - 44)
wl.move(w, wl.find(w, "Japanese Chair:#B48F54:Up", 544, 188), TX + 18, TY + 19)
wl.move(w, wl.find(w, "Japanese Chair:#B48F54:Up", 576, 188), TX + 78, TY + 19)
wl.move(w, wl.find(w, "Japanese Chair:#B48F54:Right", 505, 151), TX - 32, TY - 17)
wl.move(w, wl.find(w, "Japanese Chair:#B48F54:Left", 615, 168), TX + 128, TY)

# 2 cushions: four colours side by side for comparison
cols = ["#9DA3B7", "#8D736D", "#9C7944", "#845D39"]
for (x, y, c, col) in [(40, 170, (56, 180), cols[0]), (120, 170, (136, 180), cols[1]), (80, 130, (96, 140), cols[2]),
                       (80, 204, (96, 214), cols[3])]:
    k = wl.find(w, "Japanese Sitting Cushion", x, y)
    pid = f"{MI}:Japanese Pillow:{col}:Down"
    wl.swap(w, k, pid, *wl.centre_xy(pid, *c))

# 3 lamps
wl.swap(w, wl.find(w, "Standing Lamp", 192, 236), f"{KJ}:Paper Floor Lamp:#FFF59A:Down", 192, 256)
wl.swap(w, wl.find(w, "Standing Lamp", 32, 284), f"{KJ}:Andon Lamp:#FFE57B:Down", 32, 288)

# 4 guest book: low table + open book + ink
k = wl.find(w, "Book Stand Full", 416, 360)
wl.swap(w, k, f"{MI}:Japanese Wood Table:#AF6349:Down", 416, 384)
wl.insert_after(w, k, wl.new_key("common-jp", "guestbook"), wl.ent(f"{MI}:Book Open:#A03258:Right", 420, 362))
wl.insert_after(w, wl.new_key("common-jp", "guestbook"), wl.new_key("common-jp", "ink"),
                wl.ent(f"{MI}:Stationery:#39A9B4:Left", 446, 394))
wl.save(w, f"{K}/maps/_trials/out/cj_t1.wam")
print(wl.render("common-jp", f"{K}/maps/_trials/out/cj_t1.wam", f"{K}/maps/_trials/out/cj_t1"))
print(wl.walk_check(f"{K}/maps/common-jp/common-jp.tmj", w)[0])
