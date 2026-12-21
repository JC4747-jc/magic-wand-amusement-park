from prepare import launchers,Path

def scale():
    scripts=launchers()
    src=scripts['tree_replay.py'].replace("for spec in plan['models']:","for spec in plan['models'][:1]:").replace('for row in (rows if spec["name"]=="contrast" else rows[-8:]):','for row in rows[88:106]:').replace('imgsz=640','imgsz=960').replace("'training_started': False","'imgsz':960, 'training_started': False")
    return {'tree_replay960.py':src,'tree_replay960_bounded.ps1':scripts['tree_replay_bounded.ps1'].replace('tree_replay.py','tree_replay960.py')}

if __name__=='__main__':
    for name,text in scale().items():
        path=Path('Tools')/name
        if path.exists():assert path.read_bytes()==text.encode()
        else:path.write_bytes(text.encode())
