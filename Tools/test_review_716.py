"""No reviewer records are written outside a disposable directory."""
from review_716 import template,page,out,intake,json,require,digest
from tempfile import TemporaryDirectory
from pathlib import Path

def test_receipts():
    report=json.loads((out/'audit.json').read_bytes())
    require(digest(page)==report['page'],'review page')
    data=template(page)[1]
    require(data['pin']==report['pin'] and len(data['rows'])==716,'version')
    require({r['key'] for r in data['rows'] if r['flag']}==set(report['errors']),'queue')
    row=data['rows'][0]
    key=row['key']
    item=dict(image=row['image'],label=row['label'],decision='unsure',note='TEST')
    with TemporaryDirectory() as temp:
        def example(name,entry=item,k=key,pin=data['pin']):
            p=Path(temp)/name
            p.write_text(json.dumps(dict(pin=pin,entries={k:entry})))
            return p
        ok=example('ok')
        result=intake(data,[ok])
        require(not result['independent_review_verified'] and
                sum(v['unsure'] for v in result['counts'].values())==1,'sample')
        invalid=[[example('wrong',pin='wrong')],[example('omitted',k=next(iter(report['excluded'])))],
                 [ok,example('disagree',dict(item,decision='ok'))]]
        for field in ['image','label','decision']:
            invalid.append([example(field,dict(item,**{field:'invalid'}))])
        for files in invalid:
            try:intake(data,files)
            except ValueError:continue
            raise AssertionError(files)
    print('PASS synthetic decision and six invalid receipts')
if __name__=='__main__':test_receipts()
