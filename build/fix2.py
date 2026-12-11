import re, sys

K = '/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/'

def patch(name, pairs):
    p = K + name
    s = open(p).read()
    for a, b in pairs:
        if a not in s:
            print('MISS', name, a[:70].replace('\n', ' '))
            continue
        s = s.replace(a, b)
    open(p, 'w').write(s)

# ---------------------------------------------------------------- index: VO durations
p = K + 'index.html'
s = open(p).read()
s = s.replace('<audio id="vo1" class="clip" src="assets/audio/vo1.wav" data-start="11.2"\n',
              '<audio id="vo1" class="clip" src="assets/audio/vo1.wav" data-start="11.2" data-duration="10.1"\n')
s = s.replace('<audio id="vo2" class="clip" src="assets/audio/vo2.wav" data-start="25.2"\n',
              '<audio id="vo2" class="clip" src="assets/audio/vo2.wav" data-start="25.2" data-duration="5.4"\n')
s = s.replace('<audio id="vo3" class="clip" src="assets/audio/vo3.wav" data-start="62.4"\n',
              '<audio id="vo3" class="clip" src="assets/audio/vo3.wav" data-start="62.4" data-duration="4.5"\n')
s = s.replace('<audio id="vo4" class="clip" src="assets/audio/vo4.wav" data-start="74.6"\n',
              '<audio id="vo4" class="clip" src="assets/audio/vo4.wav" data-start="74.6" data-duration="9.3"\n')
open(p, 'w').write(s)

# ---------------------------------------------------------------- s2: sequential flight
patch('compositions/s2.html', [
    ('{ x: 1010, y: 330, duration: 0.6, ease: "power2.out" }, 4.05);', '{ x: 1010, y: 330, duration: 0.6, ease: "power2.out" }, 4.1);'),
    ('eyes("wide", 4.05);', 'eyes("wide", 4.1);'),
    ('{ rotation: 10, duration: 0.25, ease: "steps(3)" }, 4.05);', '{ rotation: 10, duration: 0.25, ease: "steps(3)" }, 4.1);'),
    ('{ x: 1210, y: 286, duration: 0.65, ease: "sine.inOut" }, 4.66);', '{ x: 1210, y: 286, duration: 0.65, ease: "sine.inOut" }, 4.7);'),
    ('{ rotation: -7, duration: 0.65, ease: "sine.inOut" }, 4.6);', '{ rotation: -7, duration: 0.65, ease: "sine.inOut" }, 4.7);'),
    ('{ x: 1330, y: 372, duration: 0.75, ease: "sine.inOut" }, 5.25);', '{ x: 1330, y: 372, duration: 0.75, ease: "sine.inOut" }, 5.35);'),
    ('{ rotation: 8, duration: 0.75, ease: "sine.inOut" }, 5.25);', '{ rotation: 8, duration: 0.75, ease: "sine.inOut" }, 5.35);'),
    ('{ x: 1120, y: 300, duration: 0.85, ease: "sine.inOut" }, 6.0);', '{ x: 1120, y: 300, duration: 0.85, ease: "sine.inOut" }, 6.1);'),
    ('{ rotation: -6, duration: 0.85, ease: "sine.inOut" }, 6.0);', '{ rotation: -6, duration: 0.85, ease: "sine.inOut" }, 6.1);'),
    ('{ x: 1256, y: 228, duration: 0.8, ease: "sine.inOut" }, 6.85);', '{ x: 1256, y: 228, duration: 0.8, ease: "sine.inOut" }, 6.95);'),
    ('{ rotation: 0, duration: 0.5, ease: "sine.inOut" }, 7.1);', '{ rotation: 0, duration: 0.45, ease: "sine.inOut" }, 7.75);'),
    ('{ y: 258, duration: 0.9, ease: "sine.inOut" }, 7.65);', '{ y: 258, duration: 0.9, ease: "sine.inOut" }, 7.75);'),
    ('{ attr: { x2: 1040, y2: 520 }, duration: 0.6, ease: "power2.out" }, 4.05);', '{ attr: { x2: 1040, y2: 520 }, duration: 0.6, ease: "power2.out" }, 4.1);'),
    ('{ attr: { x2: 1240, y2: 490 }, duration: 0.65, ease: "sine.inOut" }, 4.66);', '{ attr: { x2: 1240, y2: 490 }, duration: 0.65, ease: "sine.inOut" }, 4.7);'),
    ('{ attr: { x2: 1360, y2: 570 }, duration: 0.75, ease: "sine.inOut" }, 5.25);', '{ attr: { x2: 1360, y2: 570 }, duration: 0.75, ease: "sine.inOut" }, 5.35);'),
    ('{ attr: { x2: 1148, y2: 505 }, duration: 0.85, ease: "sine.inOut" }, 6.0);', '{ attr: { x2: 1148, y2: 505 }, duration: 0.85, ease: "sine.inOut" }, 6.1);'),
    ('{ attr: { x2: 1290, y2: 440 }, duration: 0.8, ease: "sine.inOut" }, 6.85);', '{ attr: { x2: 1290, y2: 440 }, duration: 0.8, ease: "sine.inOut" }, 6.95);'),
])

# ---------------------------------------------------------------- s3: tugs back to back
patch('compositions/s3.html', [
    ('rotation: -18, duration: 0.3, ease: "power3.out" }, 4.3);', 'rotation: -18, duration: 0.3, ease: "power3.out" }, 4.39);'),
    ('{ attr: { x2: 1434, y2: 604 }, duration: 0.3, ease: "power3.out" }, 4.3);', '{ attr: { x2: 1434, y2: 604 }, duration: 0.3, ease: "power3.out" }, 4.39);'),
    ('rotation: -9, duration: 0.72, ease: "sine.inOut" }, 4.6);', 'rotation: -9, duration: 0.72, ease: "sine.inOut" }, 4.69);'),
    ('{ attr: { x2: 1420, y2: 700 }, duration: 0.72, ease: "sine.inOut" }, 4.6);', '{ attr: { x2: 1420, y2: 700 }, duration: 0.72, ease: "sine.inOut" }, 4.69);'),
    ('rotation: -22, duration: 0.4, ease: "power4.out" }, 5.34);', 'rotation: -22, duration: 0.4, ease: "power4.out" }, 5.41);'),
    ('{ x: 1116, y: 330, duration: 0.5, ease: "sine.inOut" }, 5.74);', '{ x: 1116, y: 330, duration: 0.5, ease: "sine.inOut" }, 5.81);'),
    ('{ rotation: -14, duration: 0.5, ease: "sine.inOut" }, 5.74);', '{ rotation: -14, duration: 0.5, ease: "sine.inOut" }, 5.81);'),
])

# ---------------------------------------------------------------- s4
patch('compositions/s4.html', [
    ('tl.to(kit, { rotation: -6, duration: 0.16, ease: "steps(2)" }, 8.4);', 'tl.to(kit, { rotation: -6, duration: 0.16, ease: "steps(2)" }, 8.55);'),
    ('tl.to("#s4-dark", { opacity: 1, duration: 0.6 }, 17.2);', 'tl.to("#s4-dark", { opacity: 1, duration: 0.6 }, 17.4);'),
])

# ---------------------------------------------------------------- s5: scissor chain
patch('compositions/s5.html', [
    ('{ x: 26, duration: 0.12, ease: "steps(2)" }, 10.6);', '{ x: 26, duration: 0.12, ease: "steps(2)" }, 10.65);'),
    ('{ x: -6, duration: 0.12, ease: "steps(2)" }, 10.74);', '{ x: -6, duration: 0.12, ease: "steps(2)" }, 10.79);'),
    ('{ x: 22, duration: 0.12, ease: "steps(2)" }, 10.88);', '{ x: 22, duration: 0.12, ease: "steps(2)" }, 10.93);'),
])

# ---------------------------------------------------------------- s6
patch('compositions/s6.html', [
    ('tl.to(acam, { scale: 1.2, duration: 1.2, ease: "power2.in" }, 3.1);', 'tl.to(acam, { scale: 1.2, duration: 1.2, ease: "power2.in" }, 3.75);'),
    ('tl.to(kit, { x: 1160, y: 330, scale: 0.62, duration: 1.7, ease: "power2.inOut" }, 13.3);', 'tl.to(kit, { x: 1160, y: 330, scale: 0.62, duration: 1.32, ease: "power2.inOut" }, 13.3);'),
])

# ---------------------------------------------------------------- s7: retime the ending
patch('compositions/s7.html', [
    ('tl.to(kit, { rotation: 18, duration: 1.4, ease: "sine.inOut" }, 0.5);', 'tl.to(kit, { rotation: 18, duration: 0.65, ease: "sine.inOut" }, 0.5);'),
    ('tl.to("#s7-halo", { scale: 1.1, duration: 0.8, ease: "sine.inOut", transformOrigin: "50% 50%" }, 3.4);', 'tl.to("#s7-halo", { scale: 1.1, duration: 0.8, ease: "sine.inOut", transformOrigin: "50% 50%" }, 3.82);'),
    ('tl.to(scene, { scale: 0.6875, x: 300, y: 150, duration: 1.15, ease: "power2.inOut" }, 4.0);', 'tl.to(scene, { scale: 0.6875, x: 300, y: 150, duration: 1.05, ease: "power2.inOut" }, 3.8);'),
    ('tl.to(cam, { scale: 1, x: 0, y: 0, duration: 1.15, ease: "power2.inOut" }, 4.0);', 'tl.to(cam, { scale: 1, x: 0, y: 0, duration: 1.05, ease: "power2.inOut" }, 3.8);'),
    ('tl.fromTo("#s7-box", { opacity: 0 }, { opacity: 1, duration: 0.7, ease: "sine.inOut" }, 4.5);', 'tl.fromTo("#s7-box", { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "sine.inOut" }, 4.2);'),
    ('tl.to("#s7-vig", { opacity: 0.45, duration: 1.4, ease: "sine.inOut" }, 4.6);', 'tl.to("#s7-vig", { opacity: 0.45, duration: 1.4, ease: "sine.inOut" }, 4.4);'),
    ('tl.to("#s7-flap", { rotateX: 0, duration: 0.85, ease: "power2.in" }, 5.75);', 'tl.to("#s7-flap", { rotateX: 0, duration: 0.78, ease: "power2.in" }, 4.85);'),
    ('tl.to("#s7-flap", { rotateX: -1.2, duration: 0.12, ease: "steps(2)" }, 6.6);', 'tl.to("#s7-flap", { rotateX: -1.2, duration: 0.12, ease: "steps(2)" }, 5.63);'),
    ('tl.to("#s7-flap", { rotateX: 0, duration: 0.14, ease: "steps(2)" }, 6.72);', 'tl.to("#s7-flap", { rotateX: 0, duration: 0.14, ease: "steps(2)" }, 5.75);'),
    ('tl.to("#s7-grain", { opacity: 0.14, duration: 0.6 }, 6.5);', 'tl.to("#s7-grain", { opacity: 0.14, duration: 0.6 }, 5.6);'),
    ('tl.fromTo("#s7-end", { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "sine.out" }, 6.78);', 'tl.fromTo("#s7-end", { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "sine.out" }, 5.72);'),
    ('tl.fromTo("#s7-end .card", { y: 18, scale: 0.99 }, { y: 0, scale: 1, duration: 0.9, ease: "power2.out" }, 6.78);', 'tl.fromTo("#s7-end .card", { y: 18, scale: 0.99 }, { y: 0, scale: 1, duration: 0.9, ease: "power2.out" }, 5.72);'),
    ('tl.to("#s7-end", { opacity: 1, duration: 0.65 }, 7.35);', 'tl.to("#s7-end", { opacity: 1, duration: 0.35 }, 6.4);'),
])
print('done')
