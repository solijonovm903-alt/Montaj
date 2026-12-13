import sys
sys.path.insert(0,'/home/claude/ep1'); sys.path.insert(0,'/home/claude/ep2'); sys.path.insert(0,'/home/claude/ac/scripts')
import ep2x, animkit
import importlib.util
spec = importlib.util.spec_from_file_location('ak', '/home/claude/ac/scripts/animkit.py')
ak = importlib.util.module_from_spec(spec); spec.loader.exec_module(ak)
w, h = (int(x) for x in sys.argv[3].split('x')) if len(sys.argv) > 3 else (1080, 1920)
ak.render(sys.argv[1], sys.argv[2], workers=4, size=(w, h))
