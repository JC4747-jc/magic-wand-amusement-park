"""Derive temporary seat/plant replay from the pinned bounded linked worker."""
from prepare_bug_floor import derive
if __name__=='__main__':
    derive('local_linked_replay.py','local_seat_replay.py','907e03cd2776c095e484924e143bf1b58b5578174fc118c9c88138f7b0130346',[
        ('six-win-compare-linked-', 'six-win-compare-seat-'),
        ('from review_linked import','from review_seat import'),
        ('cc463de29061a6796a904ee951909c8612e3ca957f706c83e46ad48b11d38170','290acd60a3669bbe31f0eaeb19d70e04f6f9ce350922f0657e132dbe0c46e20f'),
        ('624db2e739571679aa344561d2b7706d048c246574254bcc7a01df6d6f8192a1','5c6f8fc895ab087fe63eb4f2387f699fdfb3da597dce7e7926ce62eae90ec09b'),
        ('[701:]','[713:]'),
        ('len(rows)==12 and all(', "len(rows)==8 and all(r['change']=='seat' and "),
        ('for profile,pin in pins.items():',"del pins['tree']\n        for profile,pin in pins.items():")])
    derive('local_linked_replay.ps1','local_seat_replay.ps1','7be70bf678093ac2c63eee5f49436804a47753e2dd92ad9f195012876dabe9ff',[
        ('local_linked_replay.py','local_seat_replay.py')])
