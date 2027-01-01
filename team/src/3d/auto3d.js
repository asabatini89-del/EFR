/* Interactive race car for the team site.
   Base body: "(FREE) Porsche 911 Carrera 4S" by Karol Miklas, CC BY-SA 4.0. Race parts and mechanicals are ours.
   Bundle with: see README, section "Vettura 3D". */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = t => t * t * (3 - 2 * t), rad = d => d * Math.PI / 180;

/* camera and car state for each stop of the page. az 0 = from the front, el = height, d = distance,
   x = transparent body, e = exploded view, w = wheel pulled out, f = highlighted group */
const STOPS = [
  { o: 0, t: [0, .56, 0], az: -58, el: 9, d: 7.9, x: 0, e: 0, w: 0, f: '' },
  { o: .23, t: [0, .34, -1.0], az: -108, el: 30, d: 3.7, x: 1, e: 0, w: 0, f: 'gearbox' },
  { o: .24, t: [0, .42, -1.62], az: -206, el: 21, d: 3.1, x: 1, e: 0, w: 0, f: 'engine' },
  { o: .24, t: [-.45, .46, 1.22], az: -52, el: 13, d: 3.1, x: 1, e: 0, w: .0, f: 'damper' },
  { o: .235, t: [0, .80, 0], az: -128, el: 20, d: 11.6, x: 0, e: 1, w: 0, f: '' },
  { o: .22, t: [-1.25, .40, 1.28], az: -62, el: 5, d: 3.7, x: .0, e: 0, w: 1, f: 'wheelFR' },
];
export const FINISH = {
  silver: [0xb4b7ba, 0x94989c, .92, .34], white: [0xe6e6e3, 0xc9cbcc, .0, .30], red: [0x8f0907, 0x6b0605, .45, .30], graphite: [0x1f2124, 0x34373b, .75, .36],
};

/* photographic studio: long soft boxes over and beside the car, dark elsewhere */
function studio(renderer) {
  const s = new THREE.Scene(), add = (i, p, sz, at = [0, .4, 0], c = 0xffffff, soft = .35) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(...sz), new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { c: { value: new THREE.Color(c).multiplyScalar(i) }, s: { value: soft } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: 'varying vec2 u;uniform vec3 c;uniform float s;void main(){vec2 e=smoothstep(vec2(0.),vec2(s),min(u,1.-u));gl_FragColor=vec4(c*e.x*e.y,1.);}' }));
    m.position.set(...p); m.lookAt(...at); s.add(m);
  };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(30, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p;void main(){float h=p.y;vec3 c=mix(vec3(.10,.105,.115),vec3(.020,.021,.025),smoothstep(-.02,.10,h));c=mix(c,vec3(.17,.17,.175),smoothstep(-.02,-.35,h));gl_FragColor=vec4(c,1.);}' })));
  add(7, [0, 9, 0], [3.2, 15]); add(9, [-11, 4.6, 1], [15, 1.5]); add(9, [11, 4.6, -1], [15, 1.5]); add(.75, [-12, 2.3, 0], [18, 2.6], undefined, 0xf3f6ff, .5); add(.75, [12, 2.3, 0], [18, 2.6], undefined, 0xf3f6ff, .5);
  add(6, [3.5, 4.2, 12], [7, 1.3]); add(6, [-3.5, 4.2, -12], [7, 1.3]); add(1.0, [0, 1.6, 13], [12, 3], undefined, 0xfff6ec, .5); add(1.0, [0, 1.6, -13], [12, 3], undefined, 0xfff6ec, .5);
  const g = new THREE.PMREMGenerator(renderer), t = g.fromScene(s, .008, .1, 60, { size: 512 }).texture; g.dispose(); return t;
}

function blob(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

const LIVERY = `
  vec3 q = vCar; float aw; float side = smoothstep(.35,.7,abs(vN.x)); float up = smoothstep(.45,.7,vN.y); float ax = abs(q.x);
  #define BOX(p,c,s,r) (length(max(abs((p)-(c))-(s)+(r),0.))-(r))
  #define CUT(d) (1.-smoothstep(-fwidth(d)-.0004,fwidth(d)+.0004,d))
  // tone on tone chevrons: thin at the back, wide at the front
  float f = q.z + .75*abs(q.y-.56) ; float k = f*8.5; float duty = mix(.12,.62,smoothstep(-1.5,1.3,q.z)); aw = fwidth(k);
  float tri = abs(fract(k)-.5)*2.; float st = smoothstep(1.-duty-aw,1.-duty+aw,tri);
  st *= side * smoothstep(-1.62,-1.5,f) * (1.-smoothstep(.78,.80,f)) * step(q.y,1.0);
  float fr = q.z - .55*ax; float k2 = fr*8.5; aw = fwidth(k2); float st2 = smoothstep(.62-aw,.62+aw,abs(fract(k2)-.5)*2.) * up * step(1.02,q.y) * step(-1.1,fr) * step(fr,.32);
  st = max(st,st2);
  float b = 0.;
`;

export async function create(el, { onReady, model, shadow: shadowUrl }) {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches, rtl = document.documentElement.dir === 'rtl';
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.setClearColor(0, 0);
  const canvas = renderer.domElement; el.append(canvas);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .1, 60);
  scene.environment = studio(renderer);
  const key = new THREE.DirectionalLight(0xffffff, 1.1); key.position.set(-3, 6, 4); scene.add(key);

  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(model);
  const car = gltf.scene.getObjectByName('car'), G = {}; const world = new THREE.Group(); world.add(car); scene.add(world);
  car.children.forEach(c => { G[c.name] = c; c.userData.p = c.position.clone(); });

  /* one set of uniforms for each group: uX transparent, uG glow, uD dimmed */
  const U = {}, inv = { value: new THREE.Matrix4() }, mats = new Map(), paint = { a: { value: new THREE.Color() }, b: { value: new THREE.Color() } };
  const xKey = n => /^(shell|wing|splitter)/.test(n) ? 'body' : n.replace(/(F|R)(L|R)$/, '');
  let paintMat, tyreMats = [];
  const wear = { value: 0 }, open = { value: 0 };
  Object.values(G).forEach(g => {
    const kk = g.name === 'wheelFR' ? 'wheelFR' : xKey(g.name), u = U[kk] ||= { uX: { value: 0 }, uG: { value: 0 }, uD: { value: 0 } };
    g.traverse(o => {
      if (!o.isMesh) return;
      const id = kk + o.material.name;
      if (!mats.has(id)) {
        const n = o.material.name; let m = o.material.clone();
        if (n === 'm_paint') { const p = new THREE.MeshPhysicalMaterial({ clearcoat: 1, clearcoatRoughness: .03, vertexColors: true }); m = p; paintMat = p; }
        if (n === 'm_glass' || n === 'm_gloss') m = new THREE.MeshPhysicalMaterial({ color: n === 'm_glass' ? 0x050607 : 0x08080a, roughness: n === 'm_glass' ? .02 : .16, vertexColors: true });
        if (n === 'm_lens') { m.transparent = true; m.depthWrite = false; }
        m.side = /glass|lens|paint|black|gloss|carbon/.test(n) ? THREE.DoubleSide : m.side; m.name = n;
        m.userData.t = m.transparent; mats.set(id, m);
        const isP = n === 'm_paint', isT = n === 'm_tyre';
        if (isT) tyreMats.push(m);
        m.onBeforeCompile = s => {
          Object.assign(s.uniforms, u, { uInv: inv, uA: paint.a, uB: paint.b, uWear: wear, uOpen: open });
          s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uInv; varying vec3 vCar; varying vec3 vN; varying vec2 vTU;' + (isT ? '\nattribute vec2 uv1x;' : ''))
            .replace('#include <project_vertex>', `#include <project_vertex>\nvCar=(uInv*modelMatrix*vec4(transformed,1.)).xyz; vN=normalize(mat3(uInv)*mat3(modelMatrix)*normal); ${isT ? 'vTU=uv;' : 'vTU=vec2(0.);'}`).replace('\nattribute vec2 uv1x;', isT ? '' : '');
          s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uX,uG,uD,uWear,uOpen; uniform vec3 uA,uB; varying vec3 vCar; varying vec3 vN; varying vec2 vTU; float gB=0.;\nfloat hs(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+1.),f.x),f.y);}')
            .replace('#include <color_fragment>', `float ao=1.;\n#ifdef USE_COLOR\nao=vColor.r;\n#endif\n#if defined(USE_COLOR_ALPHA)\nao=vColor.r;\n#endif\n${isP ? LIVERY + ' gB=b; diffuseColor.rgb=mix(mix(uA,uB,st*.75),vec3(.012),b);' : ''}${isT ? `
              float tread=smoothstep(.36,.42,vTU.y)*(1.-smoothstep(.58,.64,vTU.y)); float sh=smoothstep(.27,.36,vTU.y)*(1.-smoothstep(.64,.73,vTU.y));
              float gr=ns(vec2(vTU.x*900.,vTU.y*110.)); float pk=smoothstep(.72,.86,ns(vec2(vTU.x*260.,vTU.y*70.))); float gB2=sh*uWear;
              diffuseColor.rgb=mix(diffuseColor.rgb, mix(vec3(.052,.049,.047),vec3(.016),gr*.75)*(1.-pk*.6), gB2); gB=gB2*(.35+gr*.65);` : ''}`)
            .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${isP ? 'roughnessFactor=mix(roughnessFactor,.55,gB);' : ''}${isT ? 'roughnessFactor=mix(roughnessFactor,1.,gB);' : ''}`)
            .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${isP ? 'metalnessFactor*=1.-gB;' : ''}`)
            .replace('#include <opaque_fragment>', `
              float fz=pow(1.-abs(dot(normalize(normal),normalize(vViewPosition))),2.2);
              outgoingLight*=mix(1.,ao*(.35+.65*ao),${isP ? '.9' : '(.72-.52*uOpen)'});
              outgoingLight=mix(outgoingLight,outgoingLight*.10+vec3(.018),uD); outgoingLight+=vec3(1.,.42,.03)*uG*(.02+fz*.75);
              ${isP ? 'if(uX>.001 && !gl_FrontFacing) discard;' : ''}
              diffuseColor.a*=mix(1.,${isP ? 'fz*.30+.010+st*.022' : 'fz*.17+.008'},uX); outgoingLight=mix(outgoingLight,vec3(.50,.55,.63),uX*.85);
              #include <opaque_fragment>`);
        };
        m.customProgramCacheKey = () => n;
      }
      o.material = mats.get(id); o.userData.body = kk === 'body';
    });
  });
  const of = re => [...mats].filter(([k]) => re.test(k)).map(([, m]) => m), sets = [[of(/^body/), false], [of(/^wheel/), false], [of(/^(damper|arm)/), false]];
  const setGhost = (i, g) => { if (g === sets[i][1]) return; sets[i][1] = g; sets[i][0].forEach(m => { m.transparent = g || m.userData.t; m.depthWrite = !g && !m.userData.t; m.needsUpdate = true; }); };
  let finish = 'silver'; const ca = new THREE.Color(), cb = new THREE.Color();
  const setFinish = (n, now) => { finish = n; const [a, b] = FINISH[n]; ca.set(a); cb.set(b); paintMat.metalness = FINISH[n][2]; paintMat.roughness = FINISH[n][3]; if (now) { paint.a.value.copy(ca); paint.b.value.copy(cb); } wake(); };

  /* floor: contact shadow and a pool of light for the dark part */
  const plane = (w, h, t, o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false, ...o })); m.rotation.x = -Math.PI / 2; scene.add(m); return m; };
  const pool = plane(13, 13, blob(256, 256, (c, w) => { const g = c.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); g.addColorStop(0, 'rgba(190,196,208,.50)'); g.addColorStop(.35, 'rgba(140,146,160,.24)'); g.addColorStop(1, 'rgba(120,120,130,0)'); c.fillStyle = g; c.fillRect(0, 0, w, w); }), { opacity: 0 });
  pool.position.y = -.004; pool.renderOrder = -2;
  const shadow = plane(3.6, 6.4, new THREE.TextureLoader().load(shadowUrl, () => wake()), {});
  shadow.position.y = .002; shadow.renderOrder = -1;

  /* speed streaks */
  const streaks = new THREE.Group(), sm = [new THREE.MeshBasicMaterial({ color: 0x0d0d0e, transparent: true, toneMapped: false }), new THREE.MeshBasicMaterial({ color: 0xf7a40f, transparent: true, toneMapped: false })];
  for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(.012, .012, 1.4 + (i * 37 % 10) / 5), sm[i % 3 ? 0 : 1]); m.position.set((i % 2 ? 1 : -1) * (1.15 + (i * 53 % 10) / 9), .12 + (i * 29 % 11) / 10, (i * 71 % 17) - 8); streaks.add(m); }
  scene.add(streaks); streaks.visible = false;

  let W = 1, H = 1, side = 0;
  const size = () => { const r = el.getBoundingClientRect(); W = Math.max(1, r.width); H = Math.max(1, r.height); renderer.setPixelRatio(Math.min(devicePixelRatio, W < 700 ? 2 : 1.75)); renderer.setSize(W, H, false); wake(); };
  new ResizeObserver(size).observe(el);

  let goal = 0, pos = 0, night = 0, dragA = 0, dragV = 0, dragE = 0, spin = 0, intro = RM ? 1 : 0, introOn = false, t0 = 0, vis = true, run = false, last = 0, gw = 0, lastZ = null, still = 0;
  const wake = () => { still = 0; if (!run && vis) { run = true; last = performance.now(); requestAnimationFrame(frame); } };
  const S = {}, tv = new THREE.Vector3();
  const frame = now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now; const ez = RM ? 1 : 1 - Math.exp(-dt * 7);
    const p0 = pos; pos = lerp(pos, goal, ez); wear.value = lerp(wear.value, gw, RM ? 1 : 1 - Math.exp(-dt * 5));
    paint.a.value.lerp(ca, ez); paint.b.value.lerp(cb, ez);
    const i = Math.min(STOPS.length - 2, Math.floor(pos)), k = smooth(clamp(pos - i)), A = STOPS[i], B = STOPS[i + 1];
    for (const n of ['o', 'az', 'el', 'd', 'x', 'e', 'w']) S[n] = lerp(A[n], B[n], k);
    tv.set(...A.t).lerp(new THREE.Vector3(...B.t), k);
    /* body between solid and transparent: no half-transparent paint */
    open.value = Math.max(S.x, S.e); U.body.uX.value = S.x; setGhost(0, S.x > .002);
    const wx = (/damper|gearbox/.test(A.f) ? 1 - k : 0) + (/damper|gearbox/.test(B.f) ? k : 0); U.wheel.uX.value = U.wheelFR.uX.value = wx; setGhost(1, wx > .002);
    const gx = (A.f === 'gearbox' ? 1 - k : 0) + (B.f === 'gearbox' ? k : 0); U.damper.uX.value = U.arm.uX.value = gx; setGhost(2, gx > .002);
    night = smooth(clamp((pos - .12) / .55));
    for (const n in U) if (n !== 'body') {
      const a = (A.f === n || (A.f === 'damper' && n === 'arm')) ? 1 - k : 0, b = (B.f === n || (B.f === 'damper' && n === 'arm')) ? k : 0, on = a + b, any = (A.f && A.f !== 'wheelFR' ? 1 - k : 0) + (B.f && B.f !== 'wheelFR' ? k : 0);
      U[n].uD.value = clamp(any - on) * .9; U[n].uG.value = n === 'wheelFR' || n === 'arm' ? 0 : on * (.12 + .05 * Math.sin(now / 420));
    }
    /* exploded view */
    const e = S.e, mv = (n, x, y, z) => G[n] && G[n].position.copy(G[n].userData.p).add(new THREE.Vector3(x * e, y * e, z * e));
    mv('shell', 0, .98, 0); mv('wing', 0, 1.28, -.55); mv('splitter', 0, .10, .75); mv('engine', 0, .0, -.95); mv('gearbox', 0, 0, -.30);
    for (const [s, x] of [['L', 1], ['R', -1]]) { for (const [a, z] of [['F', .1], ['R', -.1]]) { mv('wheel' + a + s, x * .78, 0, z); mv('brake' + a + s, x * .38, 0, z * .5); mv('damper' + a + s, x * .02, .10, 0); mv('arm' + a + s, x * .08, 0, 0); } }
    const wr = G.wheelFR; wr.position.x -= S.w * .62; wr.position.z += S.w * .04; wr.rotation.set(0, S.w * -.30, 0); 
    /* arrival */
    let z = 0; if (intro < 1 && introOn) { intro = clamp((now - t0) / 2100); z = -15 * Math.pow(1 - intro, 3); } else if (intro < 1) z = -15;
    z += RM ? 0 : smooth(clamp(pos * 1.6)) * 0; world.position.z = z; shadow.position.z = z;
    const v = lastZ === null ? 0 : (z - lastZ); lastZ = z; spin += v / .333 + (pos - p0) * 2.4;
    for (const n of ['FL', 'FR', 'RL', 'RR']) { const w = G['wheel' + n], r = n[1] === 'L'; w.children.forEach(c => { c.userData.q ||= c.quaternion.clone(); c.quaternion.setFromAxisAngle(X, r ? spin : -spin).multiply(c.userData.q); }); }
    for (const n of ['wheelFL', 'wheelRL', 'wheelRR']) G[n].rotation.set(0, n[6] === 'R' ? Math.PI : 0, 0); wr.rotation.y += Math.PI;
    const sp = clamp(Math.abs(v) / dt / 9); streaks.visible = sp > .02; if (streaks.visible) { sm.forEach(m => m.opacity = sp); streaks.children.forEach((m, j) => { m.position.z -= v * 2.2; if (m.position.z < -9) m.position.z += 17; }); }
    /* camera */
    if (!dragging) { dragV *= Math.pow(.04, dt); dragA += dragV * dt; if (pos > .15) { dragA = lerp(dragA, 0, ez * .5); } dragE = lerp(dragE, 0, ez * .3); }
    const asp = W / H, near = asp < 1.25, fit = S.d * (near ? clamp(1.42 / asp, 1, 1.9) * (S.d > 6 ? 1 - .24 * S.e : .86) : clamp(1.75 / asp, 1, 1.3));
    const idle = RM ? 0 : Math.sin(now / 2600) * 2.2 * (1 - clamp(pos)), az = rad(S.az + dragA + idle), elv = rad(clamp(S.el + dragE, 1.5, 60));
    cam.position.set(tv.x + fit * Math.sin(az) * Math.cos(elv), tv.y + fit * Math.sin(elv), tv.z + fit * Math.cos(az) * Math.cos(elv)); cam.lookAt(tv);
    cam.aspect = asp; const off = near ? 0 : (rtl ? 1 - .42 * S.e : -1) * W * S.o, oy = near ? 0 : -H * .17 * (1 - smooth(clamp(pos)));
    cam.setViewOffset(W, H, off, oy, W, H); cam.updateProjectionMatrix();
    scene.environmentIntensity = lerp(1.5, .95, night) + open.value * .55; key.intensity = lerp(.9, .5, night); pool.material.opacity = night; shadow.material.opacity = lerp(.85, .95, night) * (1 - e * .45);
    world.updateMatrixWorld(true); inv.value.copy(G.shell.matrixWorld).invert();
    renderer.render(scene, cam); api.onframe && api.onframe(night);
    const busy = Math.abs(goal - pos) > .0008 || intro < 1 || dragging || Math.abs(dragV) > .3 || Math.abs(gw - wear.value) > .004 || Math.abs(paint.a.value.r - ca.r) + Math.abs(paint.a.value.g - ca.g) > .002;
    still = busy ? 0 : still + 1;
    if (vis && (!RM || still < 3)) requestAnimationFrame(frame); else run = false;
  };
  const X = new THREE.Vector3(1, 0, 0);
  new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) wake(); }).observe(el);

  /* drag to turn: only sideways, so the page still scrolls with one finger */
  let dragging = false, lx = 0, ly = 0, lt = 0; canvas.style.touchAction = 'pan-y';
  canvas.addEventListener('pointerdown', e => { dragging = true; lx = e.clientX; ly = e.clientY; lt = e.timeStamp; dragV = 0; canvas.setPointerCapture(e.pointerId); el.classList.add('grab'); wake(); });
  canvas.addEventListener('pointermove', e => { if (!dragging) return; const dx = (e.clientX - lx) * -.32, d = Math.max(8, e.timeStamp - lt) / 1000; dragA += dx; dragV = lerp(dragV, dx / d, .4); if (e.pointerType === 'mouse') dragE += (e.clientY - ly) * .12; lx = e.clientX; ly = e.clientY; lt = e.timeStamp; wake(); });
  const end = () => { dragging = false; el.classList.remove('grab'); }; ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => canvas.addEventListener(n, end));

  const api = {
    go: p => { goal = clamp(p, 0, STOPS.length - 1); wake(); }, jump: p => { goal = pos = p; wake(); }, settle: () => { pos = goal; wake(); },
    finish: setFinish, used: v => { gw = v ? 1 : 0; wake(); }, turn: d => { dragV += d; wake(); }, onframe: null,
    debug: { STOPS, scene, renderer, set: (p, a = 0) => { intro = 1; goal = pos = p; dragA = a; wake(); } },
  };
  setFinish('silver', true); size(); await renderer.compileAsync(scene, cam); introOn = true; t0 = performance.now(); wake(); onReady && onReady(api); return api;
}
