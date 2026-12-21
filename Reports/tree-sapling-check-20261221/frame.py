from prepare import scripts,root,sha,here,build,read

def framed():
    assert sha(here/'prepare.py')=='9a8ed9a103a07553f6b38543f3497d356caad59b2dc748d30689b7c87ec90a53'
    src=scripts()
    runner=src['tree_sapling_check.py']
    before='                result = model.predict('
    assert runner.count(before)==1
    runner=runner.replace(before,"""                # Offline 4:3 input sensitivity test, no source files modified.
                import cv2
                cv2.setNumThreads(1)
                w,h=row['size']
                ratio=min(640/w,480/h)
                tw,th=round(w*ratio),round(h*ratio)
                dx,dy=(640-tw)//2,(480-th)//2
                canvas=np.full((480,640,3),114,dtype=np.uint8)
                canvas[dy:dy+th,dx:dx+tw]=cv2.resize(rgb,(tw,th),interpolation=cv2.INTER_LINEAR)
                rgb=canvas
                report.setdefault('frames',{})[row['image_id']]=[tw,th,dx,dy]
"""+before)
    return {'tree_sapling_frame.py':runner,'tree_sapling_frame_bounded.ps1':src['tree_sapling_check_bounded.ps1'].replace('tree_sapling_check.py','tree_sapling_frame.py')}

if __name__=='__main__':
    assert build()==read(here/'plan.json')
    for name,text in framed().items():
        path=root/'Tools'/name
        if not path.exists():path.write_bytes(text.encode())
        assert path.read_bytes()==text.encode()
