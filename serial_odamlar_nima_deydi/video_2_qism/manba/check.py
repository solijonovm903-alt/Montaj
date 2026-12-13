import sys
sys.path.insert(0,'/home/claude/ep1'); sys.path.insert(0,'/home/claude/ep2')
import ep2x
from animkit.scene import load_episode, continuity_report
ep = load_episode('/home/claude/ep2/episode.json')
w = [x for x in continuity_report(ep) if 'subtitr juda uzun' not in x]
print('duration %.2f' % ep.duration)
for x in w: print('OGOHLANTIRISH', x)
print(len(w), 'warnings')
