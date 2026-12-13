import sys
sys.path.insert(0,'/home/claude/ep1')
import odam
from animkit.scene import load_episode, continuity_report
ep = load_episode('/home/claude/ep1/episode.json')
w = [x for x in continuity_report(ep) if 'subtitr juda uzun' not in x]
print('duration %.2f' % ep.duration)
for x in w: print('OGOHLANTIRISH', x)
print(len(w), 'warnings')
