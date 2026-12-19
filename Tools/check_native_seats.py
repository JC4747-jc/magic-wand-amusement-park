"""Compare matched source views only. Images are not new samples."""
from check_seats960 import compare,Path,json,pinned,require,baseline
from indoor_hard import save,canonical
run='six-win-compare-native960-20261219-1'
pin='42aa071b7e4c8fa10c5469a25e85c84cae197bf789095d07750e4fbaf665aefc'
def main():
    compare(run,pin,True)
    reports=[json.loads(pinned(Path('Reports')/d/'comparison.json',h)) for d,h in [
        (baseline,'569999ad6f08c38523c5bd02e61253cf9ec6ed120fc908a402daa7ab1a25ea8d'),
        ('six-win-compare-seats960-20261219-1','023a3e55aa6442b0168a136c6a179c817683e4da4f49a2174bca4f0be3ce7403'),
        (run,pin)]]
    result={}
    for tag,m in reports[-1]['models'].items():
        keys=list(m['frames'])
        require(set(keys)=={'78836084','39268571','83777134','121494099'},tag)
        stats=[]
        for doc in reports:
            other=doc['models'][tag]
            require(other['best']==m['best'] and doc['inputs']==reports[0]['inputs'],tag)
            fs=[other['frames'][k] for k in keys]
            row=[[sum(z[a] for z in f['counts'].values()) for a in ('tp','fp','fn')] for f in fs]
            total=list(map(sum,zip(*row)))
            require(total[0]+total[2]==16,tag)
            stats.append(dict(total=total,perImage=dict(zip(keys,row))))
        result[tag]=stats
        print(tag,[x['total'] for x in stats],stats[-1]['perImage'])
    save(Path('Reports')/run/'paired.json',canonical(result))
if __name__=='__main__':main()
