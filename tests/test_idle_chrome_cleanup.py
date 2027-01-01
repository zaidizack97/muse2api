import os, sys, types, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.modules.setdefault('websocket', types.ModuleType('websocket'))
from engine import MuseEngine

class FakeBrowser:
    def __init__(self, contexts): self.contexts=list(contexts); self.disposed=[]
    def send(self, method, params=None):
        if method=="Target.getBrowserContexts":
            return {"result":{"browserContextIds":list(self.contexts)}}
        if method=="Target.disposeBrowserContext":
            cid=params["browserContextId"]; self.disposed.append(cid); self.contexts.remove(cid); return {}
        raise AssertionError(method)

def make(contexts, active=()):
    e=MuseEngine.__new__(MuseEngine)
    e.cfg=types.SimpleNamespace(max_idle_contexts=2, idle_context_ttl=120)
    e.browser=FakeBrowser(contexts); e._active_contexts=set(active)
    e._idle_context_seen={}; e._last_idle_cleanup=0.0
    import threading; e._contexts_lock=threading.Lock()
    return e

class IdleCleanup(unittest.TestCase):
    def test_disposes_only_excess_idle_oldest_never_active(self):
        e=make(["a1","i1","i2","i3","i4"], active=["a1"])
        # first sighting: ttl not met
        self.assertEqual(e.cleanup_idle_contexts(now=1000, force=True),0)
        e._idle_context_seen.update({"i1":800,"i2":850,"i3":900,"i4":990})
        # idle=4 limit=2 excess=2, oldest ttl-met i1,i2
        self.assertEqual(e.cleanup_idle_contexts(now=1000, force=True),2)
        self.assertEqual(e.browser.disposed,["i1","i2"])
        self.assertIn("a1", e.browser.contexts)
    def test_under_limit_noop(self):
        e=make(["i1","i2"]); e._idle_context_seen={"i1":0,"i2":0}
        self.assertEqual(e.cleanup_idle_contexts(now=1000, force=True),0)
    def test_throttle(self):
        e=make(["i1","i2","i3"]); e._last_idle_cleanup=990
        self.assertEqual(e.cleanup_idle_contexts(now=1000),0)
if __name__=="__main__": unittest.main()
