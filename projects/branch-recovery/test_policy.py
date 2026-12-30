import unittest
from controller import Controller

def sample(a='primary', p='primary', b='backup'):
    return {name:dict(path=path,stage='ok' if path else 'http')
            for name,path in zip(('customer','primary','backup'),(a,p,b))}

class Tests(unittest.TestCase):
    def run_trace(self,*trace):
        moves, events = [], []
        data = iter(trace)
        c = Controller(lambda event,**kw: events.append(event),lambda: next(data),moves.append)
        while True:
            try:
                c.tick()
            except StopIteration:
                break
        return moves,events,c

    def test_transient(self):
        self.assertEqual(self.run_trace(sample(None,None),sample())[0],[])
    def test_local_client(self):
        self.assertEqual(self.run_trace(*[sample(None)]*4)[0],[])
    def test_blackout(self):
        moves,events,c = self.run_trace(*[sample(None,None,None)]*5)
        self.assertEqual(moves,[])
        self.assertEqual(events.count('escalate'),1)
        self.assertEqual(c.count,1)
    def test_rollback(self):
        moves,events,c=self.run_trace(sample(None,None),sample(None,None),sample(None))
        self.assertEqual(moves,['backup','primary'])
        self.assertIn('rollback',events)
        self.assertEqual(c.active,'primary')
    def test_failed_verification_backoff(self):
        outage = sample(None,None)
        moves, events, c = self.run_trace(*([outage]*11))
        self.assertEqual(moves,['backup','primary'])
        self.assertIn('escalate',events)
    def test_failback(self):
        moves,events,c=self.run_trace(*([sample(None,None)]*2+[sample('backup',None)]+[sample('backup')]*5+[sample()]))
        self.assertEqual(moves,['backup','primary'])
        self.assertEqual(events.count('resolved'),1)
        self.assertIn('failback',events)
    def test_unstable_primary(self):
        self.assertEqual(self.run_trace(*([sample(None,None)]*2+[sample('backup',None)]+[sample('backup')]*4+[sample('backup',None)]))[0],['backup'])

if __name__=='__main__':
    unittest.main()
