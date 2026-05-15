from app import app
with app.test_client() as c:
    resp = c.get('/')
    text = resp.get_data(as_text=True)
    print('status', resp.status_code)
    print('degreeData exists', 'const degreeData' in text)
    print('studentsByDegree exists', 'const studentsByDegree' in text)
    i = text.find('const degreeData')
    print(text[i:i+300].replace('\n', '\\n'))
