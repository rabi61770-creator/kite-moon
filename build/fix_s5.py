import re

p = 'compositions/s5.html'
s = open(p).read()

# ---- flat kite: fit body + tail inside the frame
s = s.replace(
    '    #s5-flat { position: absolute; left: 610px; top: 150px; width: 700px; transform-origin: 50% 50%; }\n'
    '    #s5-flat .fbody, #s5-flat .ftorn { position: absolute; left: 0; top: 0; width: 700px; display: block; }\n'
    '    #s5-flat .ftorn { opacity: 1; }\n'
    '    #s5-flat .fbody { opacity: 0; }\n'
    '    #s5-flat .feye { position: absolute; width: 119px; top: 277px; opacity: 0; }\n'
    '    #s5-flat .f-l { left: 218px; }\n'
    '    #s5-flat .f-r { left: 372px; }\n'
    '    #s5-flat .f-shut { opacity: 1; }\n'
    '    #s5-flat .fcl { position: absolute; width: 185px; top: 704px; transform-origin: 92px 14px; opacity: 0.96; }\n'
    '    #s5-flat .fc1 { left: 204px; }\n'
    '    #s5-flat .fc2 { left: 204px; top: 812px; }\n'
    '    #s5-flat .fc3 { left: 204px; top: 920px; }\n',
    '    #s5-flat { position: absolute; left: 700px; top: 60px; width: 470px; transform-origin: 50% 50%; }\n'
    '    #s5-flat .fbody, #s5-flat .ftorn { position: absolute; left: 0; top: 0; width: 470px; display: block; }\n'
    '    #s5-flat .ftorn { opacity: 1; }\n'
    '    #s5-flat .fbody { opacity: 0; }\n'
    '    #s5-flat .feye { position: absolute; width: 80px; top: 186px; opacity: 0; }\n'
    '    #s5-flat .f-l { left: 146px; }\n'
    '    #s5-flat .f-r { left: 250px; }\n'
    '    #s5-flat .f-shut { opacity: 1; }\n'
    '    #s5-flat .fcl { position: absolute; width: 150px; left: 145px; transform-origin: 75px 12px; opacity: 0.96; }\n'
    '    #s5-flat .fc1 { top: 590px; }\n'
    '    #s5-flat .fc2 { top: 700px; }\n'
    '    #s5-flat .fc3 { top: 810px; }\n')

# ---- patches: absolute page coordinates around the 470-wide kite
s = s.replace(
    '    #s5-patches { position: absolute; left: 610px; top: 150px; width: 700px; }\n'
    '    .pat { position: absolute; opacity: 0; display: block; }\n'
    '    #s5-p1 { left: 150px; top: 250px; width: 250px; }\n'
    '    #s5-p2 { left: 386px; top: 170px; width: 250px; }\n'
    '    #s5-p3 { left: 178px; top: 512px; width: 236px; }\n'
    '    #s5-p4 { left: 392px; top: 470px; width: 220px; }\n'
    '    #s5-t1 { left: 176px; top: 300px; width: 180px; }\n'
    '    #s5-t2 { left: 392px; top: 236px; width: 150px; }\n'
    '    #s5-t3 { left: 380px; top: 540px; width: 165px; }\n'
    '    #s5-p5 { left: 380px; top: 900px; width: 120px; opacity: 0; }\n',
    '    #s5-patches { position: absolute; inset: 0; }\n'
    '    .pat { position: absolute; opacity: 0; display: block; }\n'
    '    #s5-p1 { left: 800px; top: 228px; width: 168px; }\n'
    '    #s5-p2 { left: 959px; top: 174px; width: 168px; }\n'
    '    #s5-p3 { left: 819px; top: 404px; width: 158px; }\n'
    '    #s5-p4 { left: 963px; top: 375px; width: 148px; }\n'
    '    #s5-t1 { left: 818px; top: 261px; width: 121px; }\n'
    '    #s5-t2 { left: 963px; top: 218px; width: 101px; }\n'
    '    #s5-t3 { left: 955px; top: 422px; width: 111px; }\n'
    '    #s5-p5 { left: 880px; top: 830px; width: 120px; opacity: 0; }\n')

# ---- beat props keep clear of the kite
s = s.replace('    #s5-dry { left: 560px; top: 200px; width: 840px; opacity: 0; }',
              '    #s5-dry { left: 590px; top: 20px; width: 900px; opacity: 0; }')
s = s.replace('    #s5-paper { left: 300px; top: 150px; width: 720px; }',
              '    #s5-paper { left: 200px; top: 120px; width: 620px; }')
s = s.replace('    #s5-snip { left: 700px; top: 300px; width: 420px; }',
              '    #s5-snip { left: 420px; top: 230px; width: 330px; }')
s = s.replace('    #s5-draw { left: 640px; top: 200px; width: 560px; }',
              '    #s5-draw { left: 1240px; top: 330px; width: 470px; }')
s = s.replace('    #s5-kurta { left: 520px; top: 240px; width: 700px; }',
              '    #s5-kurta { left: 1200px; top: 90px; width: 520px; }')
s = s.replace('    #s5-glue { left: 1280px; top: 520px; width: 200px; }',
              '    #s5-glue { left: 1430px; top: 560px; width: 190px; }')
s = s.replace('    #s5-hl { left: 330px; top: 470px; }', '    #s5-hl { left: 420px; top: 400px; }')
s = s.replace('    #s5-hr { left: 1350px; top: 430px; }', '    #s5-hr { left: 1250px; top: 380px; }')
s = s.replace('    #s5-mirror { position: absolute; left: 1140px; top: 210px; width: 380px; opacity: 0; }',
              '    #s5-mirror { position: absolute; left: 1290px; top: 320px; width: 350px; opacity: 0; }')
s = s.replace('    #s5-tap { position: absolute; left: 700px; top: 430px; width: 260px; opacity: 0; }',
              '    #s5-tap { position: absolute; left: 820px; top: 380px; width: 250px; opacity: 0; }')

# ---- the flat kite was missing its tail
s = s.replace(
    '          <img class="feye f-l f-half" src="assets/ch/eye_half.png" alt="" />\n'
    '          <img class="feye f-r f-half" src="assets/ch/eye_half.png" alt="" />\n'
    '        </div>\n',
    '          <img class="feye f-l f-half" src="assets/ch/eye_half.png" alt="" />\n'
    '          <img class="feye f-r f-half" src="assets/ch/eye_half.png" alt="" />\n'
    '          <img class="fcl fc1" src="assets/ch/tail_blue.png" alt="" />\n'
    '          <img class="fcl fc2" src="assets/ch/tail_plain2.png" alt="" />\n'
    '          <img class="fcl fc3" src="assets/ch/tail_green.png" alt="" />\n'
    '        </div>\n')

# ---- new thread runs to the tail, not the middle of the body
s = s.replace('x1="980" y1="330" x2="700" y2="240"', 'x1="930" y1="620" x2="900" y2="900"')
s = s.replace('tl.to("#s5-threadline", { attr: { x1: 900, y1: 300 }, duration: 0.7, ease: "power2.out" }, 13.7);',
              'tl.to("#s5-threadline", { attr: { x1: 940, y1: 600 }, duration: 0.7, ease: "power2.out" }, 13.7);')

# ---- tail droop then wag actually moves
s = s.replace(
    '        tl.to(segs[i], { rotation: i % 2 ? 0 : 0, scaleY: 0.86, duration: 0.7, ease: "power2.out", transformOrigin: "50% 0%" }, 16.15 + i * 0.08);',
    '        tl.to(segs[i], { rotation: i % 2 ? 5 : -5, scaleY: 0.9, duration: 0.7, ease: "power2.out", transformOrigin: "50% 0%" }, 16.15 + i * 0.08);')
s = s.replace(
    '        tl.to(segs[i], { scaleY: 1, rotation: i % 2 ? 10 : -10, duration: 0.28, ease: "sine.inOut" }, 17.16 + i * 0.05);',
    '        tl.to(segs[i], { scaleY: 1, rotation: i % 2 ? 12 : -12, duration: 0.28, ease: "sine.inOut" }, 17.16 + i * 0.05);')

open(p, 'w').write(s)
print('patched s5')
