"""Wall-cap tiles in the LimeZu room-builder idiom: #f8f8f8 top surface, 2px #3a3a50 edge lines.
Lets a builder close a room shell (corners, bottom wall, door ends) with consistent line weights."""
from pxlib import *

CAP_WHITE = '#f8f8f8'


def cap(top=False, bottom=False, left=False, right=False, right_from=0, left_from=0,
        nub_tl=False, nub_tr=False):
    c = Canvas(32, 32)
    c.rect(0, 0, 31, 31, CAP_WHITE)
    if top: c.rect(0, 0, 31, 1, OUT)
    if bottom: c.rect(0, 30, 31, 31, OUT)
    if left: c.rect(0, left_from, 1, 31, OUT)
    if right: c.rect(30, right_from, 31, 31, OUT)
    if nub_tl: c.rect(0, 0, 1, 1, OUT)
    if nub_tr: c.rect(30, 0, 31, 1, OUT)
    return c


CAPS = {
    'cap_T': lambda: cap(top=True),                               # top wall, outer edge
    'cap_TL': lambda: cap(top=True, left=True),                   # outer corners
    'cap_TR': lambda: cap(top=True, right=True),
    'cap_L_face': lambda: cap(left=True, right=True, right_from=10),   # side wall next to the upper face tile
    'cap_R_face': lambda: cap(right=True, left=True, left_from=10),
    'cap_LR': lambda: cap(left=True, right=True),                 # side walls
    'cap_BL': lambda: cap(left=True, bottom=True, nub_tr=True),   # bottom corners (inner nub joins the bottom wall line)
    'cap_BR': lambda: cap(right=True, bottom=True, nub_tl=True),
    'cap_TB': lambda: cap(top=True, bottom=True),                 # bottom wall
    'cap_TB_endR': lambda: cap(top=True, bottom=True, right=True),  # bottom wall ends at a door gap
    'cap_TB_endL': lambda: cap(top=True, bottom=True, left=True),
}
