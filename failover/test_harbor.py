import unittest, tempfile, threading
from pathlib import Path
from unittest.mock import patch
from benchmark import Handler, HTTPServer, LABELS
from harbor import Local, classify

class Checks(unittest.TestCase):
    def test_checkpoint(self):
        with HTTPServer(('127.0.0.1',0), Handler) as server, tempfile.TemporaryDirectory() as temp:
            server.calls=0
            server.scene=(503,503,200)
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                opts=dict(primary=Local('nb',server.server_port),backup=Local('cosine',server.server_port),
                          allow_repeat=True,policy='switch',checkpoint=str(Path(temp)/'results.db'))
                self.assertEqual(classify('need invoice',LABELS,**opts)['codes'],[503,200])
                self.assertTrue(classify('need invoice',LABELS,**opts)['cached'])
                self.assertEqual(server.calls,2)
                server.scene=(200,200,200)
                self.assertEqual(classify('reset password',LABELS,**opts)['label'],'login')
                self.assertEqual(server.calls,3)
            finally:
                server.shutdown()
                thread.join()

    def test_limits(self):
        a,b=Local('A'),Local('B')
        with self.assertRaises(ValueError):
            classify('test',LABELS,a,policy='switch',backup=b)
        with self.assertRaises(ValueError):
            classify('test',LABELS,a,policy='switch',backup=a,allow_repeat=True)
        for status in (400,401,403,429,'deferred','invalid'):
            with patch('harbor._predict',return_value=(None,status)) as call:
                r=classify('test',LABELS,a,policy='switch',backup=b,allow_repeat=True)
                self.assertFalse(r['switched'])
                self.assertEqual(call.call_count,1)
        with patch('harbor._predict',return_value=(None,503)) as call:
            self.assertIsNone(classify('test',LABELS,a)['label'])
            self.assertEqual(call.call_count,1)

if __name__=='__main__':
    unittest.main()
