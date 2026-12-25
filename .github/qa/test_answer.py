from answer import run, BOT, PREFIX
env = dict(GH_TOKEN='fake-gh',OPENAI_API_KEY='fake-api',GITHUB_REPOSITORY='demo/test')
user = dict(type='User')
issue = dict(number=4,id=20,title='Game engine',body='C4?',user=user,state='open',author_association='OWNER')
event = dict(issue=issue,sender=user)
rows,posted,inputs = [],[],[]
def fake(url, token, data=None):
    if 'api.openai.com' in url:
        assert token=='fake-api' and data['store'] is False
        inputs.append(data['input'])
        return dict(output=[dict(content=[dict(type='output_text',text='Hello @test')])])
    assert token=='fake-gh' and url.startswith('https://api.github.com/repos/demo/test/issues/4')
    if data:
        assert url.endswith('/4/comments') and '@test' not in data['body']
        posted.append(data['body'])
        return {}
    return rows if '?' in url else issue

def check(e, expected, config=env):
    before=len(inputs)
    assert run(e,config,fake)==expected
    assert len(inputs)-before == (expected=='posted')
    print('PASS',expected)

check(event,'posted')
rows.append(dict(user=dict(login=BOT),body=posted[0],id=30))
check(event,'duplicate')
c=dict(issue,id=31,body='/ask ADR')
follow=dict(event,comment=c)
check(follow,'posted')
assert 'Hello' in inputs[-1] and 'ADR' in inputs[-1]
check(dict(event,sender=dict(type='Bot')),'ignored')
check(dict(event,issue=dict(issue,pull_request={})),'ignored')
check(dict(event,comment=dict(c,body='Thanks')),'ignored')
external=dict(event,comment=dict(c,author_association='NONE'))
check(external,'restricted')
check(external,'posted',dict(env,QA_AUDIENCE='ALL'))
rows *= 8
check(follow,'reply limit')
assert len(posted)==3
