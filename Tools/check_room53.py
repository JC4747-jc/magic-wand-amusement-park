"""Compare the new edge-chair cohort separately from the discovery images."""
from check_room42 import pins,run as table,pin as table_pin,build,pool,summarize,Path,json,pinned,save,canonical,require

run='six-win-compare-edge11-20261219-1'
pin='2b6e6782df3cdc22257b41dd42ec33ae3bc49d8cb57d04f22a891c637321ca8e'
out=Path('Reports')/run
archive='Reports/edge-chair-20261219/supplement63.zip'

def main():
    build(run,pin,edge=True)
    sources=pins|{table:table_pin,run:pin}
    pool(sources,out,archive,[8,17,8,9,11],90,3)
    chairs=summarize(sources,out,archive,61)
    old=json.loads(pinned(Path('Reports')/table/'chairs.json','63d40b788f31173b2465a963711ae9e438960558b6bdf0f8e9536ac0a6d57306'))
    models=json.loads(pinned(out/'comparison.json',pin))['models']
    result={}
    for tag,items in chairs.items():
        require(items[:49]==old[tag],tag)
        frames=models[tag]['frames']
        groups={}
        for scope,rows in [('new',items[49:]),('all',items)]:
            for edge in (True,False):
                group=scope+('_edge' if edge else '_interior')
                cohort=[r for r in rows if r['edge']==edge and not r['dense'] and not r['small']]
                require(len(cohort)=={'new_edge':7,'new_interior':5,'all_edge':19,'all_interior':23}[group],group)
                missed=[[r['key'],r['index']] for r in cohort if r['miss']]
                groups[group]=dict(total=len(cohort),hits=len(cohort)-len(missed),missed=missed)
        require(all(r['key'] in frames for r in items[49:]),tag)
        require(sum(r['miss'] for r in items[49:])==models[tag]['totals']['chair']['fn'],tag)
        result[tag]=groups
        print(tag,[(k,v['hits'],v['total']) for k,v in groups.items()])
    save(out/'edge.json',canonical(result))

if __name__=='__main__':main()

