import retryharbor as rh
from unittest.mock import patch, MagicMock
from io import BytesIO

assert rh.retry_delay(429, None) is None
assert rh.retry_delay(429, 'Thu, 01 Jan 1970 00:00:03 GMT', 0) == 3
assert rh.retry_delay(503, 'bad') is None
for seq, after, ok, allow in [
    ([503,200],None,True,True), ([502,502],None,False,True),
    ([429,200],'1',True,True), ([429],'120',False,True),
    ([401],None,False,True), ([503],None,False,False), ([200],None,True,False)]:
    with patch.object(rh, 'build_opener') as mock, patch('time.sleep'):
        out = MagicMock()
        out.__enter__.return_value = BytesIO(b'{}')
        out.__enter__.return_value.status = 200
        mock.return_value.open.side_effect = [out if s==200 else rh.HTTPError('https://example.org',s,'',{'Retry-After':after},None) for s in seq]
        result = rh.read_json('https://example.org',free_to_repeat=allow)
        assert result['codes']==seq and result['ok']==ok
        assert mock.return_value.open.call_count==len(seq)
print('Python retry checks passed')
