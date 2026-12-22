"""Where things are: the repository, the game, and the work folder for photos and half-finished files (not saved in git)."""
import os
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; GAME=REPO+'game/'; WORK=os.path.abspath(os.environ.get('WORK') or REPO+'work')+'/'
os.makedirs(WORK,exist_ok=True)
