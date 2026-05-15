from app import app
import re, json
with app.test_client() as c:
    resp = c.get('/')
    text = resp.get_data(as_text=True)

match = re.search(r'const studentsByDegree = (\{.*?\});', text, re.S)
if not match:
    print('NO_MATCH')
else:
    data = json.loads(match.group(1))
    print('keys:', sorted(data.keys())[:10])
    print('BA count', len(data.get('BA', [])))
    print('BCA count', len(data.get('BCA', [])))
    print('sample', data.get('BA', [])[:1])
