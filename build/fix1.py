import re

p = 'compositions/s1.html'
s = open(p).read()
s = s.replace('    #s1-black { position: absolute; inset: 0; background: #0a0b12; }\n', '')
s = s.replace('      <div id="s1-black"></div>\n\n', '')
s = s.replace('    #s1-vig {', '    #s1-endblack { position: absolute; inset: 0; background: #0a0b12; opacity: 0; }\n    #s1-vig {')
s = s.replace('      <div id="s1-vig"></div>', '      <div id="s1-endblack"></div>\n      <div id="s1-vig"></div>')
s = s.replace('''      // 0.0 scissors snip: black holds, a thin slice of light
      tl.fromTo("#s1-black", { opacity: 1 }, { opacity: 0.72, duration: 0.18, ease: "steps(2)" }, 0.10);
      tl.to("#s1-black", { opacity: 0, duration: 0.22, ease: "steps(2)" }, 0.30);

''', '''      // 0.0 black holds; the scissors snip is heard, then the sky sheet drops
''')
s = s.replace('''      tl.fromTo("#s1-sub", { opacity: 0, y: 16, letterSpacing: "0.72em" },
        { opacity: 0.9, y: 0, letterSpacing: "0.58em", duration: 0.7, ease: "power2.out" }, 4.35);''',
              '''      tl.fromTo("#s1-sub", { opacity: 0, y: 16 }, { opacity: 0.9, y: 0, duration: 0.7, ease: "power2.out" }, 3.85);''')
s = s.replace('tl.to("#s1-sub", { opacity: 0, duration: 0.2 }, 5.35);', 'tl.to("#s1-sub", { opacity: 0, duration: 0.22 }, 5.66);')
s = s.replace('tl.to("#s1-black", { opacity: 1, duration: 0.3 }, 6.90);', 'tl.to("#s1-endblack", { opacity: 1, duration: 0.3 }, 6.90);')
s = s.replace('color: #f3e6cf; text-transform: uppercase;', 'color: #6b2a1e; text-transform: uppercase;')
open(p, 'w').write(s)

p = 'compositions/s2.html'
s = open(p).read()
s = s.replace('}, 3.46);\n      tl.to(mee.querySelector(".mb-r")', '}, 3.52);\n      tl.to(mee.querySelector(".mb-r")')
s = s.replace('}, 3.5);\n      tl.to(mee.querySelector(".ma-r")', '}, 3.56);\n      tl.to(mee.querySelector(".ma-r")')
s = s.replace('}, 4.6);\n      tl.to(kit, { rotation: -7', '}, 4.66);\n      tl.to(kit, { rotation: -7')
s = s.replace('}, 4.6);\n      tl.to(th, { attr: { x2: 1360', '}, 4.66);\n      tl.to(th, { attr: { x2: 1360')
open(p, 'w').write(s)

p = 'index.html'
s = open(p).read()
for d in ('10.1', '5.4', '4.5', '9.3'):
    s = s.replace(' data-duration="%s"' % d, '')
open(p, 'w').write(s)
print('ok')
