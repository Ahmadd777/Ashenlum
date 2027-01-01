"""All of it: python3 make.py [Name ...] writes Effects/. sfx.py: hero, birds, people. weigher.py: the first boss. world.py: the sleeping bird, fire, menus, powers."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import HERE, main
import sfx, weigher, world
def go(names): o = os.environ.get('OUT'); main(o or os.path.join(HERE, 'Effects'), names or None, None if o else os.path.join(HERE, 'used.json'))
if __name__ == '__main__': go(sys.argv[1:])
