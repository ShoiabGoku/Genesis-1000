// GENESIS-1000 interactive 3D model.
// Every mesh is generated from window.G1K.data.geometry (metres), the same block that drives the 2D drawings,
// so the model is the engineering baseline at true proportion: nothing here is typed by hand except colours.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const TAU = Math.PI * 2, DEG = Math.PI / 180;

export function createViewer(host, G1K, hooks = {}) {
  const D = G1K.data, G = D.geometry, ST = G.stations;
  const C = Object.fromEntries(G.comps.map(c => [c.id, c]));
  const [RH, RA] = G.rings;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------------------------------------------------------------- renderer, scene, camera
  const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.localClippingEnabled = true;
  renderer.domElement.className = 'gl';
  host.appendChild(renderer.domElement);
  const labLayer = document.createElement('div');
  labLayer.className = 'labs';
  host.appendChild(labLayer);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x07090c);
  const camera = new THREE.PerspectiveCamera(40, 1, 0.3, 80000);
  camera.position.set(600, 1700, 4200);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = !reduce;
  controls.dampingFactor = 0.09;
  controls.zoomSpeed = 1.2;
  controls.maxDistance = 30000;
  controls.minDistance = 2;
  controls.target.set(2433, 0, 0);

  scene.add(new THREE.HemisphereLight(0xd6dde8, 0x20262e, 1.25));
  const sun = new THREE.DirectionalLight(0xffffff, 2.1);
  sun.position.set(-0.6, 1.0, 0.8);
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0x9fb7d0, 0.5);
  fill.position.set(0.7, -0.4, -0.6);
  scene.add(fill);

  { // star field: illumination is for legibility, the stars are only a backdrop
    const n = 2400, p = new Float32Array(n * 3);
    let s = 7;
    const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < n; i++) {
      const u = rnd() * 2 - 1, t = rnd() * TAU, r = Math.sqrt(1 - u * u);
      p.set([r * Math.cos(t) * 50000, u * 50000, r * Math.sin(t) * 50000], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0x8c96a6, size: 1.4, sizeAttenuation: false })));
  }

  // ---------------------------------------------------------------- materials and cut planes
  const mats = [];
  const M = (color, kind = 'straight', extra = {}) => {
    const m = new THREE.MeshStandardMaterial({ color, roughness: 0.78, metalness: 0.12, side: THREE.DoubleSide, ...extra });
    mats.push({ m, kind });
    return m;
  };
  const LM = (color, kind = 'straight') => {
    const m = new THREE.LineBasicMaterial({ color });
    mats.push({ m, kind });
    return m;
  };
  const half = new THREE.Plane(new THREE.Vector3(0, 0, -1), 0);            // keeps z <= 0
  const WEDGE = 30 * DEG;                                                   // half-angle of the ring cutaway, centred on +z
  const t = Math.tan(WEDGE);
  const wedge = [new THREE.Plane(new THREE.Vector3(0, 1, -t).normalize(), 0), new THREE.Plane(new THREE.Vector3(0, -1, -t).normalize(), 0)];

  // ---------------------------------------------------------------- geometry helpers (ship axis = +x, forward tip at x = 0)
  const rp = (ax, psi, r) => new THREE.Vector3(ax, r * Math.sin(psi), -r * Math.cos(psi));   // ring angle psi from -z toward +y
  const cylX = (r0, r1, x0, x1, seg = 48, open = false) => {
    const g = new THREE.CylinderGeometry(r1, r0, x1 - x0, seg, 1, open);
    g.rotateZ(-Math.PI / 2);
    g.translate((x0 + x1) / 2, 0, 0);
    return g;
  };
  const band = (R, w, psi0, dpsi, ax = 0) => {   // cylindrical band about the x axis: deck floors, racks, roofs
    const seg = Math.max(2, Math.ceil(dpsi / (1.2 * DEG)));
    const g = new THREE.CylinderGeometry(R, R, w, seg, 1, true, psi0 + Math.PI, dpsi);
    g.rotateZ(-Math.PI / 2);
    g.translate(ax, 0, 0);
    return g;
  };
  const lathe = (pts, seg = 64) => {          // pts: [x, r]
    const g = new THREE.LatheGeometry(pts.map(([x, r]) => new THREE.Vector2(Math.max(r, 0.001), x)), seg);
    g.rotateZ(-Math.PI / 2);
    return g;
  };
  const inPlane = (g, psi, centre) => {        // place an XY-plane shape in the plane (x, radial at psi)
    g.rotateX(psi - Math.PI / 2);
    if (centre) g.translate(centre.x, centre.y, centre.z);
    return g;
  };
  const paint = (g, color) => {
    const c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3);
    g.setAttribute('color', new THREE.BufferAttribute(a, 3));
    return g;
  };
  const mesh = (g, m, mod) => { const o = new THREE.Mesh(g, m); o.userData.module = mod; return o; };

  // ---------------------------------------------------------------- module registry
  const modules = {};
  const order = ['fwd_shield', 'fwd', 'ringH', 'core', 'spine', 'ringA', 'power', 'tanks2', 'tanks1', 'shadow', 'truss', 'engrad', 'engine'];
  const addModule = (id, name, group, x0, x1, label, extra = {}) => {
    group.userData.module = id;
    scene.add(group);
    modules[id] = { id, name, group, x0, x1, base: group.position.x, label, ...extra };
    return modules[id];
  };

  // ---------------------------------------------------------------- rings
  const NONCROP = /air plant|Bioprocessing|Circulation|Emergency|Food processing|Growth reserve|Seed lab|Working food|Mushrooms/;
  function buildRing(R) {
    const id = R.id === 'hab' ? 'ringH' : 'ringA';
    const grp = new THREE.Group();
    grp.position.x = R.x;
    const spin = new THREE.Group();
    grp.add(spin);
    const ringMats = {};
    const RM = (k, color, extra, kind = 'ring') => (ringMats[k] = M(color, kind, extra));

    // outer shield skin: MLI/bumper, with the variable-emittance radiator band on the outboard face (rad_frac of the area)
    const gs = new THREE.TorusGeometry(R.Rc, R.r_out, 48, 384);
    gs.rotateY(Math.PI / 2);
    {
      const p = gs.attributes.position, col = new Float32Array(p.count * 3), a = new THREE.Color(0xc9d0d8), b = new THREE.Color(0x4d5967);
      for (let i = 0; i < p.count; i++) {
        const x = p.getX(i), rho = Math.hypot(p.getY(i), p.getZ(i));
        const v = Math.atan2(x, rho - R.Rc);
        const c = Math.abs(v) < Math.PI * R.rad_frac ? b : a;
        col.set([c.r, c.g, c.b], i * 3);
      }
      gs.setAttribute('color', new THREE.BufferAttribute(col, 3));
    }
    const shell = mesh(gs, RM('shell', 0xffffff, { vertexColors: true, roughness: 0.55, metalness: 0.35 }), id);
    spin.add(shell);
    const gw = new THREE.TorusGeometry(R.Rc, R.r_w1, 32, 384); gw.rotateY(Math.PI / 2);
    const water = mesh(gw, RM('water', 0x2f6fae, { roughness: 0.3 }), id);
    spin.add(water);
    const gh = new THREE.TorusGeometry(R.Rc, R.r_hull, 32, 384); gh.rotateY(Math.PI / 2);
    spin.add(mesh(gh, RM('hull', 0x8e99a6, { roughness: 0.85 }), id));

    // deck floors coloured by function, one merged mesh; ranges kept for highlighting
    const bays = R.id === 'hab' ? D.hab.bays_H : D.hab.bays_A;
    const floorG = [], ranges = [];
    let start = 0;
    const racks = [], roofs = [];
    for (const b of bays) {
      const dk = R.decks[b.deck - 1];
      let psi = (90 + 30 * b.index) * DEG;
      for (const p of b.parts) {
        const dpsi = 30 * DEG * p.share;
        if (dpsi > 1e-4) {
          const g = paint(band(dk.R, dk.w, psi, dpsi).toNonIndexed(), p.color);
          floorG.push(g);
          ranges.push({ start, count: g.attributes.position.count, part: p, bay: b, color: new THREE.Color(p.color), psi0: psi, dpsi, deck: dk });
          start += g.attributes.position.count;
          if (R.id === 'ag' && !NONCROP.test(p.name)) {          // two-tier racks, rows as in G1K-D07
            let y = 1.2;
            while (y + 1.5 + 1.2 <= dk.w - 2.4) {
              const ax = -dk.w / 2 + y + 0.75;
              for (const h of [0.55, 2.45]) racks.push(paint(band(dk.R - h, 1.5, psi + 0.002, dpsi - 0.004, ax).toNonIndexed(), p.color));
              y += 2.7;
            }
          }
          if (R.id === 'hab' && p.fn === 'dwell') {              // dwelling rows either side of the 3 m main street
            const dd = (dk.w - 3) / 2;
            for (const s of [-1, 1]) roofs.push(band(dk.R - 2.8, dd, psi + 0.003, dpsi - 0.006, s * (1.5 + dd / 2)).toNonIndexed());
          }
        }
        psi += dpsi;
      }
    }
    const floors = mesh(mergeGeometries(floorG), RM('floor', 0xffffff, { vertexColors: true, roughness: 0.95, side: THREE.DoubleSide }, 'ringIn'), id);
    spin.add(floors);
    if (racks.length) spin.add(mesh(mergeGeometries(racks), RM('racks', 0xffffff, { vertexColors: true, roughness: 0.9, emissive: 0x15240f, side: THREE.DoubleSide }, 'ringIn'), id));
    if (roofs.length) spin.add(mesh(mergeGeometries(roofs), RM('roofs', 0xd9c39d, { roughness: 0.9, side: THREE.DoubleSide }, 'ringIn'), id));

    // sector bulkheads (12) and spokes (6, on every second bulkhead)
    const bh = [];
    for (let k = 0; k < R.n_sectors; k++) {
      const psi = (90 + 30 * k) * DEG;
      bh.push(inPlane(new THREE.CircleGeometry(R.r_hull, 40), psi, rp(0, psi, R.Rc)));
    }
    spin.add(mesh(mergeGeometries(bh), RM('bulk', 0x6d7682, { transparent: true, opacity: 0.55 }), id));
    const sp = [];
    for (let k = 0; k < R.n_spokes; k++) {
      const psi = (90 + 60 * k) * DEG, r0 = R.hub_r, r1 = R.Rc - R.r_out + 0.5;
      const g = new THREE.CylinderGeometry(R.spoke_d / 2, R.spoke_d / 2, r1 - r0, 16);
      g.translate(0, (r0 + r1) / 2, 0);
      g.rotateX(psi - Math.PI / 2);
      sp.push(g);
    }
    spin.add(mesh(mergeGeometries(sp), RM('spokes', 0xb4bdc8, { metalness: 0.4 }), id));
    spin.add(mesh(cylX(R.hub_r, R.hub_r, -R.hub_len / 2, R.hub_len / 2, 40), RM('hub', 0xa9b2bd, { metalness: 0.4 }), id));
    // despun bearing stacks at both hub ends (do not rotate)
    for (const s of [-1, 1]) grp.add(mesh(cylX(R.hub_r + 3, R.hub_r + 3, s * (R.hub_len / 2) - 2 + s * 2, s * (R.hub_len / 2) + 2 + s * 2, 40), M(0x3d444d, 'straight', { metalness: 0.5 }), id));

    // cut faces: solid layer caps at both edges of the cutaway wedge (they do not rotate: the section is axisymmetric)
    const caps = new THREE.Group();
    caps.visible = false;
    const layers = [[R.r_hull, R.r_hdpe0, 0x8e99a6, 'Pressure hull'], [R.r_hdpe0, R.r_w0, 0xe6dcc0, 'HDPE liner'], [R.r_w0, R.r_w1, 0x4f8fcf, 'Water shield'],
      [R.r_w1, R.r_wall, 0x46505c, 'Outer tank wall'], [R.r_wall, R.r_out, 0xd9dee4, 'MLI + Whipple bumper']];
    for (const psi of [Math.PI - WEDGE, Math.PI + WEDGE]) {
      const c = rp(0, psi, R.Rc);
      for (const [a, b, col] of layers) caps.add(mesh(inPlane(new THREE.RingGeometry(a, b, 72), psi, c), new THREE.MeshStandardMaterial({ color: col, side: THREE.DoubleSide, roughness: 0.8 }), id));
      for (const dk of R.decks) {
        const g = new THREE.PlaneGeometry(dk.w, 0.45);
        g.translate(0, dk.d, 0);
        caps.add(mesh(inPlane(g, psi, c), new THREE.MeshStandardMaterial({ color: 0x59636e, side: THREE.DoubleSide }), id));
      }
    }
    grp.add(caps);

    // apparent-gravity arrows (view C): radial and outward, drawn in the open cutaway wedge. They do not turn with
    // the ring: in the rotating frame apparent gravity points straight out from the axis wherever a person stands.
    const grav = new THREE.Group();
    grav.visible = false;
    for (const a of [151.5, 208.5]) {
      const psi = a * DEG, dir = rp(0, psi, 1).normalize(), r0 = 100;
      grav.add(new THREE.ArrowHelper(dir, rp(0, psi, r0), R.decks[0].R - r0 - 1, 0xff5b3a, 16, 9));
    }
    grp.add(grav);

    const name = R.id === 'hab' ? 'Ring H — residential' : 'Ring A — agricultural';
    const mod = addModule(id, name, grp, R.x - R.r_out, R.x + R.r_out, [new THREE.Vector3(0, R.Rc + R.r_out, 0)],
      { ring: R, spin, caps, grav, floors, ranges, mats: ringMats, theta: 0, kind: 'ring' });
    return mod;
  }
  const ringH = buildRing(RH), ringA = buildRing(RA);

  // ---------------------------------------------------------------- forward erosion shield and forward section
  {
    const c = C.fwd_shield, g = new THREE.Group();
    g.add(mesh(cylX(c.r, c.r, c.x0 + 1.5, c.x1, 64), M(0x8f99a5, 'straight', { metalness: 0.5, roughness: 0.4 }), 'fwd_shield'));
    g.add(mesh(cylX(c.r * 0.96, c.r * 0.96, c.x0, c.x0 + 0.3, 64), M(0xc7ced6), 'fwd_shield'));     // Whipple sheet on the standoff
    g.add(mesh(cylX(3, 3, c.x1, C.fwd.x0, 16), M(0x9aa4b0), 'fwd_shield'));
    addModule('fwd_shield', 'Forward erosion shield', g, c.x0, C.fwd.x0, [new THREE.Vector3(2, c.r, 0)]);
  }
  {
    const c = C.fwd, g = new THREE.Group(), r = c.r;
    g.add(mesh(lathe([[c.x0, 0], [c.x0, r * 0.6], [c.x0 + 10, r], [c.x1, r], [c.x1, 0]]), M(0xc3cad2, 'straight', { metalness: 0.3 }), 'fwd'));
    const cn = new THREE.BoxGeometry(40, 26, 26); cn.translate(c.x0 + 35, 0, 0);
    g.add(mesh(cn, M(0x7f97b3), 'fwd'));                                         // command & navigation centre, shielded
    g.add(mesh(cylX(19, 19, c.x0 + 70, c.x1 - 5, 40, true), M(0x59616b), 'fwd'));  // hangar bay
    const craft = [];
    for (let i = 0; i < 4; i++) craft.push(cylX(3, 3, c.x0 + 74 + i * 15, c.x0 + 86 + i * 15, 16).translate(0, 9, -6));
    for (let i = 0; i < 6; i++) { const k = new THREE.ConeGeometry(4.5, 11, 18); k.rotateZ(-Math.PI / 2); k.translate(c.x0 + 76 + i * 10.5, -9, 5); craft.push(k); }
    g.add(mesh(mergeGeometries(craft.map(x => x.toNonIndexed())), M(0xe8b16a), 'fwd'));
    g.add(mesh(cylX(4, 4, c.x0 - 6, c.x0, 16), M(0x9aa4b0), 'fwd'));               // docking port
    addModule('fwd', 'Forward section: command & navigation', g, c.x0, c.x1, [new THREE.Vector3(c.x0 + 70, r, 0)]);
  }
  // ---------------------------------------------------------------- spine, core, power
  {
    const c = C.spine, g = new THREE.Group();
    g.add(mesh(cylX(c.r, c.r, c.x0, c.x1, 32), M(0xaab3be, 'straight', { metalness: 0.35 }), 'spine'));
    g.add(mesh(cylX(4, 4, c.x0, c.x1, 24, true), M(0x2c333b), 'spine'));          // pressurised transit tube
    addModule('spine', 'Central spine (despun)', g, c.x0, c.x1, [new THREE.Vector3(365, c.r, 0)]);
  }
  {
    const c = C.core, g = new THREE.Group(), x0 = c.x0, x1 = c.x1;
    g.add(mesh(cylX(c.r, c.r, x0, x1, 64), M(0xc0c8d1, 'straight', { metalness: 0.3 }), 'core'));
    g.add(mesh(cylX(c.r - 6, c.r - 6, x0 + 6, x1 - 6, 64, true), M(0x4f8fcf), 'core'));   // inner face of the 6 m water jacket
    const zones = [[x0 + 6, x0 + 30, 0x9aa5b1], [x0 + 30, x0 + 70, 0xd9b98a], [x0 + 70, x0 + 90, 0xa68fd0], [x0 + 90, x0 + 125, 0x8d99a6], [x0 + 125, x1 - 6, 0x7fb0d9]];
    for (const [a, b, col] of zones) g.add(mesh(cylX(20, 20, a + 1, b - 1, 40), M(col), 'core'));
    addModule('core', 'Core module: workshops, vault, stores, storm refuge', g, x0, x1, [new THREE.Vector3((x0 + x1) / 2, c.r, 0)]);
  }
  {
    const c = C.power, f = C.reactor_rad, g = new THREE.Group();
    g.add(mesh(cylX(c.r, c.r, c.x0, c.x1, 48), M(0xc9a48e, 'straight', { metalness: 0.25 }), 'power'));
    for (let i = 0; i < 5; i++) {
      const b = new THREE.BoxGeometry(16, 18, 18); b.translate(c.x0 + 20 + i * 25, 0, 0);
      g.add(mesh(b, M(i < 4 ? 0xd06a4a : 0x8a929c), 'power'));
    }
    const fins = [];
    for (let k = 0; k < f.n; k++) {
      const pg = new THREE.PlaneGeometry(f.x1 - f.x0, f.w);
      pg.translate((f.x0 + f.x1) / 2, c.r + f.w / 2, 0);
      pg.rotateX((45 + 90 * k) * DEG - Math.PI / 2);
      fins.push(pg);
    }
    g.add(mesh(mergeGeometries(fins), M(0x6c7a89, 'straight', { metalness: 0.5, roughness: 0.4 }), 'power'));
    addModule('power', 'Power section: 4 + 1 fission units, Brayton radiators', g, c.x0, c.x1, [new THREE.Vector3((c.x0 + c.x1) / 2, c.r + f.w * 0.72, 0)]);
  }
  // ---------------------------------------------------------------- tank farm (two phases)
  function tanks(id, name, xa, xb, color) {
    const t = C.tankfarm, g = new THREE.Group(), rt = t.r_tank, m = M(color, 'straight', { metalness: 0.25, roughness: 0.6 });
    const pos = [[0, 0]];
    for (let k = 0; k < t.n - 1; k++) pos.push([t.r - rt, (90 + 60 * k) * DEG]);
    const shells = [], frames = [];
    for (const [r, psi] of pos) {
      const o = r ? rp(0, psi, r) : new THREE.Vector3();
      const body = lathe([[xa, 0], ...Array.from({ length: 9 }, (_, i) => [xa + rt - rt * Math.cos(i / 8 * Math.PI / 2), rt * Math.sin(i / 8 * Math.PI / 2)]),
        ...Array.from({ length: 9 }, (_, i) => [xb - rt + rt * Math.sin(i / 8 * Math.PI / 2), rt * Math.cos(i / 8 * Math.PI / 2)]), [xb, 0]], 40);
      body.translate(0, o.y, o.z);
      shells.push(body);
      for (let x = xa + 100; x < xb - 40; x += 100) frames.push(cylX(rt + 0.8, rt + 0.8, x - 1.2, x + 1.2, 40, true).translate(0, o.y, o.z));
    }
    g.add(mesh(mergeGeometries(shells), m, id));
    g.add(mesh(mergeGeometries(frames), M(0x7b8794), id));
    for (const x of [xa + 2, xb - 2]) g.add(mesh(cylX(t.r, t.r, x - 1.5, x + 1.5, 64, true), M(0x7b8794), id));
    addModule(id, name, g, xa, xb, [new THREE.Vector3((xa + xb) / 2, t.r, 0)], { kind: 'tanks' });
  }
  tanks('tanks2', 'Tank farm, phase 2 (kept for braking)', C.tankfarm.x0, C.tankfarm.split, 0xd3d9e0);
  tanks('tanks1', 'Tank farm, phase 1 (jettisoned after burn 1)', C.tankfarm.split, C.tankfarm.x1, 0xb7c3cf);
  // ---------------------------------------------------------------- shadow shield, truss, radiators, engine
  const hot = [];
  {
    const c = C.shadow, g = new THREE.Group();
    g.add(mesh(lathe([[c.x0 - 6, 0], [c.x0 - 6, c.r * 0.35], [c.x0, c.r], [c.x1, c.r], [c.x1 + 4, 0]], 96), M(0x3c434c, 'straight', { metalness: 0.45, roughness: 0.5 }), 'shadow'));
    const face = new THREE.CircleGeometry(c.r * 0.98, 96); face.rotateY(Math.PI / 2); face.translate(c.x1 + 0.3, 0, 0);
    const fm = new THREE.MeshBasicMaterial({ color: 0xff7a3d, transparent: true, opacity: 0.55, side: THREE.DoubleSide });
    mats.push({ m: fm, kind: 'straight' });
    const fo = mesh(face, fm, 'shadow'); hot.push(fo); g.add(fo);           // C-C face at ~2,000 K during the burns
    addModule('shadow', 'Shadow shield', g, c.x0 - 6, c.x1 + 4, [new THREE.Vector3(c.x0, c.r, 0)]);
  }
  {
    const c = C.truss, g = new THREE.Group(), lon = [];
    const ang = [90, 210, 330].map(a => a * DEG);
    for (const a of ang) { const o = rp(0, a, c.r); lon.push(cylX(0.9, 0.9, c.x0, c.x1, 8).translate(0, o.y, o.z)); }
    g.add(mesh(mergeGeometries(lon), M(0xaab3be, 'straight', { metalness: 0.5 }), 'truss'));
    const pts = [];
    for (let x = c.x0; x < c.x1 - 1; x += 40) {
      for (let i = 0; i < 3; i++) {
        const a = rp(x, ang[i], c.r), b = rp(Math.min(x + 40, c.x1), ang[(i + 1) % 3], c.r), e = rp(x, ang[(i + 1) % 3], c.r);
        pts.push(a, b, a, e);
      }
    }
    const lg = new THREE.BufferGeometry().setFromPoints(pts);
    const ls = new THREE.LineSegments(lg, LM(0x8a95a3)); ls.userData.module = 'truss';
    g.add(ls);
    addModule('truss', 'Standoff truss', g, c.x0, c.x1, [new THREE.Vector3(c.x1 - 120, c.r, 0)]);
  }
  {
    const c = C.engrad, g = new THREE.Group(), r0 = C.truss.r, sheets = [];
    for (let k = 0; k < c.n; k++) {
      const pg = new THREE.PlaneGeometry(c.x1 - c.x0, c.w);
      pg.translate((c.x0 + c.x1) / 2, r0 + c.w / 2, 0);
      pg.rotateX((90 * k) * DEG - Math.PI / 2);
      sheets.push(pg);
    }
    const m = new THREE.MeshBasicMaterial({ color: 0xff6a2a, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false });
    mats.push({ m, kind: 'straight' });
    g.add(mesh(mergeGeometries(sheets), m, 'engrad'));
    const edge = [];
    for (let k = 0; k < c.n; k++) {
      const psi = (90 * k) * DEG;
      const a = rp(c.x0, psi, r0), b = rp(c.x0, psi, r0 + c.w), e = rp(c.x1, psi, r0 + c.w), f = rp(c.x1, psi, r0);
      edge.push(a, b, b, e, e, f);
    }
    const el = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(edge), LM(0xff8a4f));
    el.userData.module = 'engrad';
    g.add(el);
    addModule('engrad', 'Engine liquid-droplet radiators (4 sheets, 1,500 K)', g, c.x0, c.x1, [new THREE.Vector3((c.x0 + c.x1) / 2, r0 + c.w, 0)]);
  }
  {
    const e = C.engine, g = new THREE.Group(), rn = e.r, x0 = e.x0, x1 = e.x1;
    g.add(mesh(lathe([[x0, 0], [x0, 30], [x0 + 40, 38], [x0 + 70, rn * 0.55], [x1, rn], [x1 - 1, rn - 1], [x0 + 70, rn * 0.55 - 2]], 72), M(0xd7dbe0, 'straight', { metalness: 0.55, roughness: 0.35 }), 'engine'));
    const coils = [];
    for (const [xc, rc] of [[x0 + 50, 42], [x0 + 95, 62], [x0 + 140, 78]]) { const tg = new THREE.TorusGeometry(rc, 4, 12, 72); tg.rotateY(Math.PI / 2); tg.translate(xc, 0, 0); coils.push(tg); }
    g.add(mesh(mergeGeometries(coils), M(0x5b6470, 'straight', { metalness: 0.6 }), 'engine'));
    const core = new THREE.SphereGeometry(9, 24, 16); core.translate(x0 + 55, 0, 0);
    const cm = new THREE.MeshBasicMaterial({ color: 0xffb37a }); mats.push({ m: cm, kind: 'straight' });
    const co = mesh(core, cm, 'engine'); hot.push(co); g.add(co);
    addModule('engine', 'D-3He fusion engine + magnetic nozzle', g, x0, x1, [new THREE.Vector3(x1 - 20, rn, 0)]);
  }

  // shadow cone (overlay): apex at the engine reaction point, edge through the shadow-shield rim, out to the bow
  const cone = new THREE.Group();
  {
    const xe = ST.engine + 20, xs = ST.shadow, rs = D.layout.r_ss;
    const r = x => rs * (xe - x) / (xe - xs);
    const cg = cylX(r(0), r(xs), 0, xs, 96, true);
    cone.add(new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ color: 0xff5b3a, transparent: true, opacity: 0.05, side: THREE.DoubleSide, depthWrite: false })));
    const ln = [];
    for (let k = 0; k < 12; k++) { const psi = k * 30 * DEG; ln.push(rp(xe, psi, 0), rp(0, psi, r(0))); }
    cone.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(ln), new THREE.LineBasicMaterial({ color: 0xff5b3a, transparent: true, opacity: 0.35 })));
    cone.visible = false;
    scene.add(cone);
  }

  // ---------------------------------------------------------------- state
  const S = { view: 'A', cut: false, explode: 0, spin: true, speed: 1, phase: 'burn', labels: true, selected: null, cone: false, frames: 0 };
  const EXPLODE_GAP = 340;
  const ref = order.indexOf('spine');
  order.forEach((id, i) => { modules[id].dx = (i - ref) * EXPLODE_GAP; });

  function applyCut() {
    for (const { m, kind } of mats) {
      if (!S.cut || kind === 'ringIn') { m.clippingPlanes = []; m.clipIntersection = false; }   // decks, racks, roofs stay: the cut opens the hull onto them
      else if (kind === 'ring') { m.clippingPlanes = wedge; m.clipIntersection = true; }
      else { m.clippingPlanes = [half]; m.clipIntersection = false; }
      m.needsUpdate = true;
    }
    ringH.caps.visible = ringA.caps.visible = S.cut;
  }
  function applyExplode() { for (const id of order) modules[id].group.position.x = modules[id].base + S.explode * modules[id].dx; }
  function applyPhase() {
    const burn = S.phase === 'burn';
    hot.forEach(o => { o.visible = burn; });
    modules.engrad.group.visible = burn && modules.engrad.on !== false;
  }
  function setVisible(id, on) {
    const m = modules[id];
    if (!m) return;
    m.on = on;
    m.group.visible = on && (id !== 'engrad' || S.phase === 'burn');
  }

  // ring floor highlighting: matching parts keep their colour, the rest fade toward the hull grey
  const grey = new THREE.Color(0x3a414a);
  function highlight(mod, pred) {
    const col = mod.floors.geometry.attributes.color;
    for (const r of mod.ranges) {
      const c = pred && !pred(r.part, r.bay) ? r.color.clone().lerp(grey, 0.78) : r.color;
      for (let i = r.start; i < r.start + r.count; i++) col.setXYZ(i, c.r, c.g, c.b);
    }
    col.needsUpdate = true;
  }
  function centreSector(mod, k) {          // turn a ring so sector k sits in the middle of the cutaway (psi = 180 deg)
    mod.theta = Math.PI - (90 + 30 * k + 15) * DEG;
    mod.spin.rotation.x = mod.theta;
  }

  // ---------------------------------------------------------------- labels
  const labels = [];
  const addLabel = (text, obj, local, opt = {}) => {
    const el = document.createElement('div');
    el.className = 'lab' + (opt.hi ? ' hi' : '') + (opt.sub ? ' sub' : '');
    el.textContent = text;
    labLayer.appendChild(el);
    const L = { el, obj, local: local.clone(), mod: opt.mod, detail: !!opt.detail, prio: opt.prio ?? 1, w: 0, h: 0 };
    labels.push(L);
    return L;
  };
  for (const id of order) {
    const m = modules[id];
    m.labelObj = addLabel(m.name, m.group, m.label[0], { mod: id, prio: 2 });
  }
  function clearDetail() {
    for (let i = labels.length - 1; i >= 0; i--) if (labels[i].detail) { labels[i].el.remove(); labels.splice(i, 1); }
  }
  const tmp = new THREE.Vector3();
  let W = 1, H = 1;
  function placeLabels() {
    const placed = [];
    const list = labels.slice().sort((a, b) => b.prio - a.prio);
    for (const L of list) {
      let ok = S.labels && L.obj.visible !== false && (!L.mod || modules[L.mod].group.visible);
      if (ok) {
        let o = L.obj; while (o) { if (o.visible === false) { ok = false; break; } o = o.parent; }
      }
      if (ok) {
        tmp.copy(L.local); L.obj.localToWorld(tmp); tmp.project(camera);
        ok = tmp.z < 1 && tmp.z > -1 && Math.abs(tmp.x) < 1.05 && Math.abs(tmp.y) < 1.05;
      }
      if (!ok) { L.el.style.display = 'none'; continue; }
      let x = (tmp.x + 1) / 2 * W;
      const y = (1 - tmp.y) / 2 * H;
      L.el.style.display = '';
      if (!L.w) { L.w = L.el.offsetWidth; L.h = L.el.offsetHeight; }
      const flip = x + L.w > W - 4;              // keep the label inside the view: hang it left of its point
      L.el.classList.toggle('flip', flip);
      if (flip) x = Math.max(2, x - L.w);
      const r = [x, y - L.h / 2, x + L.w + 10, y + L.h / 2];
      if (placed.some(q => r[0] < q[2] && q[0] < r[2] && r[1] < q[3] && q[1] < r[3])) { L.el.style.display = 'none'; continue; }
      placed.push(r);
      L.el.style.transform = `translate(${x.toFixed(1)}px,${(y - L.h / 2).toFixed(1)}px)`;
    }
  }

  // ---------------------------------------------------------------- views A to M
  const all = order.slice();
  const ringOnly = id => ['spine', id];
  const isFn = (...f) => p => f.includes(p.fn);
  const isName = re => p => re.test(p.name || '');
  const sectorOf = (bays, re) => (bays.find(b => re.test(b.title || '') || b.parts.some(p => re.test(p.name || ''))) || { index: 0 }).index;
  const H12 = sectorOf(D.hab.bays_H.filter(b => b.parts.some(p => p.fn === 'util')).reverse(), /Life-support/);
  const AIR = sectorOf(D.hab.bays_A, /air plant/);
  const BIO = sectorOf(D.hab.bays_A, /Bioprocessing/);
  const MED = sectorOf(D.hab.bays_H, /Medical centre/);
  const VIEWS = {
    A: { title: 'Complete spacecraft exterior', show: all, cut: false, explode: 0, spin: true, cam: [[-1400, 1500, 3900], [2433, 0, 0]] },
    B: { title: 'Complete interior cutaway', show: all, cut: true, explode: 0, spin: true, cam: [[250, 380, 1300], [560, 0, 0]] },
    C: { title: 'Habitat ring with artificial gravity', show: ringOnly('ringH'), cut: true, spin: true, grav: true, cam: [[-120, 160, 520], [300, 0, 180]] },
    D: { title: 'Agricultural ring and greenhouse decks', show: ringOnly('ringA'), cut: true, spin: false, rot: { A: 4 }, cam: [[690, -80, 160], [640, 44.5, 209.3]] },
    E: { title: 'Command and navigation section', show: ['fwd_shield', 'fwd', 'spine'], cut: true, cam: [[30, 80, 170], [95, 0, 0]] },
    F: { title: 'Main propulsion system', show: ['tanks2', 'tanks1', 'shadow', 'truss', 'engrad', 'engine', 'spine', 'power'], cut: false, cone: true, cam: [[5200, 1500, 2900], [2900, 0, 0]] },
    G: { title: 'Nuclear power section', show: ['power', 'spine', 'tanks2'], cut: true, cam: [[735, 95, 175], [830, 0, 0]] },
    H: { title: 'Oxygen production and air recycling', show: ['ringH', 'ringA', 'spine', 'core'], cut: true, spin: false, rot: { H: H12, A: AIR },
      hi: { H: isFn('util'), A: isName(/air plant|Leafy|Wheat|Rice|Soybean|Potato|Pulses|Peanut|Canola|Fruit|Root|Sweet|Spirulina/) }, cam: [[60, 330, 700], [470, 0, 150]] },
    I: { title: 'Water purification and recycling', show: ['ringH', 'ringA', 'spine', 'core'], cut: true, spin: false, rot: { H: H12, A: AIR }, water: true,
      hi: { H: isFn('util'), A: isName(/air plant|Food processing/) }, cam: [[60, 330, 700], [470, 0, 150]] },
    J: { title: 'Waste management and recycling', show: ['ringH', 'ringA', 'spine', 'core'], cut: true, spin: false, rot: { H: H12, A: BIO },
      hi: { H: isFn('util'), A: isName(/Bioprocessing|Mushrooms|Food processing/) }, cam: [[60, 330, 700], [470, 0, 150]] },
    K: { title: 'Radiation shielding cross-section', show: ringOnly('ringH'), cut: true, spin: false, rot: { H: 0 }, layers: true,
      cam: [[268, 52, 226], [300, 107.25, 185.8]] },
    L: { title: 'Residential and medical facilities', show: ringOnly('ringH'), cut: true, spin: false, rot: { H: MED }, hi: { H: isFn('med', 'dwell', 'park', 'edu') },
      cam: [[150, 90, 430], [300, -10, 196]] },
    M: { title: 'Complete exploded assembly', show: all, cut: false, explode: 1, spin: false, cam: [[400, 2600, 6400], [2900, 0, 0]] },
  };
  // what each view must keep in frame: 'visible' (all shown modules) or [centre, radius] in metres.
  // The camera keeps the preset's direction and backs off until this fits the viewport, whatever its shape.
  const FIT = { A: 'visible', B: [[560, 0, 30], 420], C: [[300, 0, 165], 150], D: null, E: [[85, 0, 0], 85], F: 'visible', G: [[830, 0, 0], 95],
    H: [[470, 0, 150], 270], I: [[470, 0, 150], 270], J: [[470, 0, 150], 270], K: [[300, 107.25, 185.8], 20], L: [[300, -10, 196], 46], M: 'visible' };
  function frameView(id, v) {
    const dir = new THREE.Vector3(...v.cam[0]).sub(new THREE.Vector3(...v.cam[1])).normalize();
    if (!FIT[id]) { flyTo(...v.cam); return; }
    let c, r;
    if (FIT[id] === 'visible') {
      const box = new THREE.Box3();
      for (const m of order) if (modules[m].group.visible) box.expandByObject(modules[m].group);
      const sph = box.getBoundingSphere(new THREE.Sphere());
      c = sph.center; r = sph.radius * (camera.aspect < 1 ? 1.0 : 0.8);
    } else { c = new THREE.Vector3(...FIT[id][0]); r = FIT[id][1]; }
    const vf = camera.fov * DEG, hf = 2 * Math.atan(Math.tan(vf / 2) * camera.aspect);
    const d = r / Math.sin(Math.min(vf, hf) / 2);
    flyTo(c.clone().addScaledVector(dir, d).toArray(), c.toArray());
  }

  let fly = null;
  function flyTo(pos, tgt) {
    const p1 = new THREE.Vector3(...pos), t1 = new THREE.Vector3(...tgt);
    if (reduce) { camera.position.copy(p1); controls.target.copy(t1); controls.update(); return; }
    fly = { p0: camera.position.clone(), t0: controls.target.clone(), p1, t1, t: 0 };
  }

  function setView(id) {
    const v = VIEWS[id];
    if (!v) return;
    S.view = id;
    clearDetail();
    for (const m of order) setVisible(m, v.show.includes(m));
    S.cut = !!v.cut; applyCut();
    S.explode = v.explode || 0; applyExplode();
    S.spin = v.spin !== false && !v.rot;
    S.cone = !!v.cone; cone.visible = S.cone;
    ringH.grav.visible = !!v.grav;
    highlight(ringH, v.hi?.H); highlight(ringA, v.hi?.A);
    for (const [k, mod] of [['H', ringH], ['A', ringA]]) if (v.rot && v.rot[k] != null) centreSector(mod, v.rot[k]);
    for (const mod of [ringH, ringA]) {
      mod.mats.shell.transparent = !!v.water; mod.mats.shell.opacity = v.water ? 0.18 : 1; mod.mats.shell.depthWrite = !v.water; mod.mats.shell.needsUpdate = true;
      mod.mats.water.emissive.setHex(v.water ? 0x0d2a4a : 0x000000);
    }
    detailLabels(id, v);
    frameView(id, v);
    hooks.onState?.(state());
  }

  function ringPoint(mod, k, deckIdx, frac = 0.5, lift = 0) {   // label anchor inside a ring sector (spinner-local)
    const dk = mod.ring.decks[deckIdx];
    return rp(0, (90 + 30 * k + 30 * frac) * DEG, dk.R - lift);
  }
  function detailLabels(id, v) {
    const add = (text, obj, p, o = {}) => addLabel(text, obj, p, { detail: true, prio: 3, ...o });
    const g = D.grav;
    if (id === 'C') {
      add(`Deck 1: ${(1).toFixed(2)} g at R ${RH.decks[0].R.toFixed(0)} m`, ringH.group, rp(0, 209 * DEG, RH.decks[0].R), { hi: true });
      add(`Deck 5: ${(RH.decks[4].R / RH.decks[0].R).toFixed(2)} g at R ${RH.decks[4].R.toFixed(0)} m`, ringH.group, rp(0, 151 * DEG, RH.decks[4].R), { hi: true });
      add('Apparent gravity a = ω²r, outward from the spin axis', ringH.group, rp(0, 208.5 * DEG, 130), { sub: true });
      add(`ω = ${g.omega.toFixed(3)} rad/s · ${g.rpm.toFixed(2)} rpm · rim ${g.v_rim.toFixed(1)} m/s`, ringH.group, new THREE.Vector3(0, -RH.Rc - RH.r_out, 0), { sub: true });
    }
    if (id === 'D' || id === 'H' || id === 'I' || id === 'J') {
      const seen = new Set();
      const pickA = id === 'D' ? null : v.hi.A;
      for (const r of ringA.ranges) {
        const nm = r.part.name.split(' (')[0];
        const sectorInView = r.bay.index === (v.rot?.A ?? -1);
        if (!sectorInView || seen.has(nm) || (pickA && !pickA(r.part))) continue;
        seen.add(nm);
        add(`${nm} · deck ${r.bay.deck}`, ringA.spin, rp(0, r.psi0 + r.dpsi / 2, r.deck.R - 1.5), { hi: !!pickA });
      }
    }
    if (id === 'H' || id === 'I' || id === 'J' || id === 'L') {
      const seen = new Set();
      for (const r of ringH.ranges) {
        if (r.bay.index !== v.rot.H || !v.hi.H(r.part) || seen.has(r.part.fn + r.bay.deck)) continue;
        seen.add(r.part.fn + r.bay.deck);
        add(`${r.part.name.split(' (')[0]} · ${r.bay.sector} deck ${r.bay.deck}`, ringH.spin, rp(0, r.psi0 + r.dpsi / 2, r.deck.R - 1.5), { hi: true });
      }
    }
    if (id === 'I') add(`Shield water reservoir: ${(D.rad.water / 1e9).toFixed(2)} Mt in both rings`, ringA.group, new THREE.Vector3(0, -(RA.Rc + RA.r_out), 0), { hi: true });
    if (id === 'K') {
      const psi = Math.PI - WEDGE, c = rp(0, psi, RH.Rc);
      const lay = [['Pressure hull Al 2219', (RH.r_hull + RH.r_hdpe0) / 2], [`HDPE liner ${(RH.r_w0 - RH.r_hdpe0).toFixed(2)} m`, (RH.r_hdpe0 + RH.r_w0) / 2],
        [`Water ${RH.t_w.toFixed(2)} m (${D.rad.hab.sigma.toFixed(0)} g/cm² total)`, (RH.r_w0 + RH.r_w1) / 2], ['Outer tank wall 8 mm Al', (RH.r_w1 + RH.r_wall) / 2],
        ['MLI + Whipple bumper', (RH.r_wall + RH.r_out) / 2]];
      lay.forEach(([t, r], i) => {
        const a = (-70 + i * 32) * DEG;                       // spread round the section
        const p = c.clone().add(new THREE.Vector3(r * Math.sin(a), 0, 0)).add(rp(0, psi, r * Math.cos(a)));
        add(t, ringH.group, p, { hi: i === 2 });
      });
      RH.decks.forEach((dk, i) => add(`Deck ${dk.deck}: ${dk.w.toFixed(1)} m wide, ${(dk.R / RH.decks[0].R).toFixed(2)} g`, ringH.group, c.clone().add(rp(0, psi, dk.d)), { sub: true, prio: 2 - i * 0.01 }));
    }
    if (id === 'E') {
      const c = C.fwd;
      add('Command & navigation centre (shielded)', modules.fwd.group, new THREE.Vector3(c.x0 + 35, 13, 0), { hi: true });
      add('Arrival-fleet hangar: orbiters, landers', modules.fwd.group, new THREE.Vector3(c.x0 + 110, -14, 0));
      add('Erosion shield: Be + Whipple standoff', modules.fwd_shield.group, new THREE.Vector3(0, -C.fwd_shield.r, 0));
    }
    if (id === 'G') {
      const c = C.power;
      for (let i = 0; i < 5; i++) add(i < 4 ? `R${i + 1} · ${D.power.unit.toFixed(0)} MWe` : 'Cold spare', modules.power.group, new THREE.Vector3(c.x0 + 20 + i * 25, 9, 0), { hi: i < 4 });
      add(`Brayton radiator fins · ${(D.power.A_reactor_rad / 1e3).toFixed(1)}k m² at 480 K`, modules.power.group, new THREE.Vector3(810, -(c.r + 30) * 0.707, -(c.r + 30) * 0.707), { sub: true });
    }
    if (id === 'L') add('Medical centre: hospital, surgery, maternity', ringH.spin, ringPoint(ringH, MED, 0, 0.3, 1.5), { hi: true, prio: 4 });
    if (id === 'F') add(`Shadow cone: everything forward lies inside it`, cone, new THREE.Vector3(1200, D.layout.r_ss * (ST.engine + 20 - 1200) / (ST.engine + 20 - ST.shadow), 0), { sub: true });
    if (id === 'M') for (const mid of order) {
      const m = modules[mid];
      if (m.mass) add(`${(m.mass / 1e6).toLocaleString('en-US', { maximumFractionDigits: 1 })} kt`, m.group, m.label[0].clone().add(new THREE.Vector3(0, -2 * (m.label[0].y || 10) - 6, 0)), { sub: true, prio: 1.5 });
    }
  }

  // ---------------------------------------------------------------- picking
  const ray = new THREE.Raycaster();
  ray.params.Line = { threshold: 3 };
  const ndc = new THREE.Vector2();
  let down = null;
  renderer.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const r = renderer.domElement.getBoundingClientRect();
    ndc.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObjects(order.map(id => modules[id].group).filter(g => g.visible), true);
    const hit = hits.find(h => {
      let o = h.object; while (o) { if (!o.visible) return false; o = o.parent; }
      if (!S.cut) return true;
      const p = h.point, mod = h.object.userData.module;
      if (mod === 'ringH' || mod === 'ringA') return !(p.z > 0 && Math.abs(p.y) < p.z * t);
      return p.z <= 0.01;
    });
    select(hit ? hit.object.userData.module : null);
  });
  function select(id) {
    S.selected = id;
    for (const mid of order) {
      const on = mid === id;
      modules[mid].group.traverse(o => { if (o.material && o.material.emissive && !o.material.vertexColors) { o.material.emissive.setHex(on ? 0x5a1c10 : (o.material.userData.e0 ?? 0)); } });
      modules[mid].labelObj.el.classList.toggle('hi', on);
    }
    hooks.onPick?.(id);
  }
  // remember original emissive colours so de-selection restores them
  for (const { m } of mats) if (m.emissive) m.userData.e0 = m.emissive.getHex();

  function focus(id) {
    const m = modules[id];
    if (!m) return;
    const box = new THREE.Box3().setFromObject(m.group), c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3()).length();
    const d = Math.max(s * 0.9, 40);
    flyTo([c.x - d * 0.45, c.y + d * 0.35, c.z + d * 0.8], [c.x, c.y, c.z]);
  }

  // ---------------------------------------------------------------- loop
  const clock = new THREE.Clock();
  let running = true, inView = true;
  function resize() {
    W = host.clientWidth || 1; H = host.clientHeight || 1;
    renderer.setSize(W, H, false);
    camera.aspect = W / H; camera.updateProjectionMatrix();
    labels.forEach(L => { L.w = 0; });
  }
  const ro = new ResizeObserver(resize); ro.observe(host);
  const io = new IntersectionObserver(es => { inView = es[0].isIntersecting; }); io.observe(host);
  const omega = D.grav.omega;
  function frame() {
    if (!running) return;
    requestAnimationFrame(frame);
    const dt = Math.min(clock.getDelta(), 0.1);
    if (!inView || document.hidden) return;
    if (fly) {
      fly.t = Math.min(1, fly.t + dt / 0.9);
      const k = fly.t < 0.5 ? 2 * fly.t * fly.t : 1 - (-2 * fly.t + 2) ** 2 / 2;
      camera.position.lerpVectors(fly.p0, fly.p1, k); controls.target.lerpVectors(fly.t0, fly.t1, k);
      if (fly.t >= 1) fly = null;
    }
    if (S.spin && !reduce) {
      ringH.theta += omega * dt * S.speed * RH.spin; ringA.theta += omega * dt * S.speed * RA.spin;
      ringH.spin.rotation.x = ringH.theta; ringA.spin.rotation.x = ringA.theta;
    }
    controls.update();
    renderer.render(scene, camera);
    placeLabels();
    S.frames++;
  }

  // ---------------------------------------------------------------- mass per module, from the mass budget
  const MATCH = {
    ringH: /^Residential ring/, ringA: /^Agricultural ring/, spine: /^Central spine|^Two despun hub|^Attitude control/,
    core: /^Core module hull|^Core crewed|^Spares|^Strategic food|^LOX reserve|^Settlement cargo/, fwd_shield: /^Forward erosion/,
    fwd: /^Forward section|^Arrival fleet/, power: /^Power section/, shadow: /^Shadow shield/, truss: /^Standoff truss/,
    engrad: /^Engine liquid-droplet/, engine: /^Fusion engine/, tanks2: /^Deceleration-phase tanks/,
  };
  for (const id of order) {
    const items = D.mass.items.filter(i => MATCH[id] && MATCH[id].test(i.name));
    modules[id].items = items;
    modules[id].mass = items.reduce((s, i) => s + i.m, 0);
  }
  modules.tanks1.mass = D.prop.base.Mt1;
  modules.tanks1.items = [{ name: 'Acceleration-phase tanks (jettisoned after burn 1, not in dry mass)', m: D.prop.base.Mt1 }];
  modules.tanks1.propellant = D.prop.base.Mp1;
  modules.tanks2.propellant = D.prop.base.Mp2;

  function state() {
    const vis = {};
    for (const id of order) vis[id] = modules[id].group.visible;
    return { view: S.view, title: VIEWS[S.view].title, cut: S.cut, explode: S.explode, spin: S.spin, speed: S.speed, phase: S.phase, labels: S.labels,
      cone: S.cone, selected: S.selected, visible: vis, frames: S.frames,
      camera: { pos: camera.position.toArray().map(v => +v.toFixed(1)), target: controls.target.toArray().map(v => +v.toFixed(1)) } };
  }
  // geometric self-check used by verify: measured from the meshes, not from the data
  function measure() {
    const prev = S.explode; S.explode = 0; applyExplode();
    const box = new THREE.Box3();
    for (const id of order) if (id !== 'engrad') box.expandByObject(modules[id].group);
    const rb = new THREE.Box3().setFromObject(ringH.spin.children[0], true);
    const fl = ringH.floors.geometry; fl.computeBoundingSphere();
    let rmax = 0; const p = fl.attributes.position;
    for (let i = 0; i < p.count; i++) rmax = Math.max(rmax, Math.hypot(p.getY(i), p.getZ(i)));
    S.explode = prev; applyExplode();
    return { length: box.max.x - box.min.x, x_min: box.min.x, x_max: box.max.x, ring_diameter: rb.max.y - rb.min.y, deck1_radius: rmax,
      ringH_x: ringH.group.position.x, ringA_x: ringA.group.position.x, shadow_r: new THREE.Box3().setFromObject(modules.shadow.group).max.y,
      tankfarm_r: new THREE.Box3().setFromObject(modules.tanks2.group).max.y };
  }

  const api = {
    views: Object.entries(VIEWS).map(([id, v]) => ({ id, title: v.title })),
    modules: order.map(id => modules[id]),
    setView,
    setCut(b) { S.cut = !!b; applyCut(); hooks.onState?.(state()); },
    setExplode(f) { S.explode = Math.max(0, Math.min(1, +f)); applyExplode(); hooks.onState?.(state()); },
    setSpin(b) { S.spin = !!b; hooks.onState?.(state()); },
    setSpeed(k) { S.speed = +k || 1; hooks.onState?.(state()); },
    setPhase(p) { S.phase = p === 'cruise' ? 'cruise' : 'burn'; applyPhase(); hooks.onState?.(state()); },
    setLabels(b) { S.labels = !!b; hooks.onState?.(state()); },
    setCone(b) { S.cone = !!b; cone.visible = S.cone; hooks.onState?.(state()); },
    setVisible(id, b) { setVisible(id, !!b); hooks.onState?.(state()); },
    isolate(ids) { for (const id of order) setVisible(id, ids.includes(id)); hooks.onState?.(state()); },
    select, focus, state, measure,
    settle() {                       // test hook: finish any camera move and draw one frame now
      if (fly) { camera.position.copy(fly.p1); controls.target.copy(fly.t1); fly = null; }
      controls.update(); renderer.render(scene, camera); placeLabels();
      return state();
    },
    pause() { running = false; }, resume() { if (!running) { running = true; clock.getDelta(); frame(); } },
    dispose() { running = false; ro.disconnect(); io.disconnect(); renderer.dispose(); host.innerHTML = ''; },
  };
  resize();
  setView('A');
  frame();
  return api;
}
