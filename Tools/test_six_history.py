"""Check historical credit joins and split guard failures without opening images."""
from six_history import conflicts,dest,read,require,defaultdict,Counter
from urllib.parse import urlsplit

def main():
    rows=read(dest/'credits.json')
    checks=read(dest/'checks.json')
    require(len(rows)==len(set(t['key'] for t in rows))==730 and not conflicts(rows),'rows')
    sources=defaultdict(list)
    for t in rows:
        sources[t['original']].append(t)
        if t['key'] in checks['versionsPending']:
            require(urlsplit(t['photoPage']).hostname=='www.inaturalist.org',t['key'])
    require(len(sources)==718 and Counter(map(len,sources.values()))=={1:708,2:9,4:1},'source multiplicities')
    for group in sources.values():
        if len(group)>1:
            require(group[0]['side']=='train','shared source side')
            require(conflicts(group[:-1]+[dict(group[-1],side='valid')]),'split')
            try:conflicts(group[:-1]+[dict(group[-1],license='changed')])
            except ValueError:pass
            else:raise AssertionError('inconsistent credit')
    train=next(t for t in rows if t['side']=='train' and t.get('photoPage'))
    valid=next(t for t in rows if t['side']=='valid' and t['author'])
    for key in ['image','page','author','photoPage']:
        require(conflicts([train,dict(valid,**{key:train[key]})]),key)
    require(conflicts([dict(train,page='https://flickr.com/photos/A/1'),
                       dict(valid,page='https://www.flickr.com/photos/a/2')]),'account')
    print('730 records, 718 sources, 10 split changes, 10 credit changes, 5 identity collisions passed')
if __name__=='__main__':main()
