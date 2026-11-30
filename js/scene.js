/**
 * Rosie's Boutique Shillong — Interactive 3D Atelier Stage (Three.js)
 * Loads Draco-compressed Blender 5.2 sculpture (assets/3d/atelier-ensemble.glb),
 * builds the sculpted Keepsake Garment Box for Beat 4, and drives smooth
 * frame-rate-independent scroll choreography + Live 3D Customizer slot tracking.
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smoothstep = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};

export const CRAFT_PLATES = [
  {
    key: 'Dress_Bodice',
    num: '01',
    label: 'Draped Bodice',
    title: 'Draped Bodice',
    copy: 'Sculpted sweetheart cut with lustrous pearl placket buttons tailored for crisp hill evenings.',
    anchorOffset: [0.0, 0.02, 0.10],
  },
  {
    key: 'Dress_Skirt',
    num: '02',
    label: 'Pleated Skirt',
    title: 'Pleated Skirt',
    copy: 'Fourteen flowing A-line silk pleats with soft hem movement that layers effortlessly with ankle boots.',
    anchorOffset: [0.06, -0.04, 0.22],
  },
  {
    key: 'Sash_Bow',
    num: '03',
    label: 'Satin Waist Sash',
    title: 'Satin Waist Sash',
    copy: 'Blush-rose satin waist ribbon with a double-loop French bow that cinches and unties smoothly.',
    anchorOffset: [0.02, 0.02, 0.14],
  },
  {
    key: 'Boutique_Bag',
    num: '04',
    label: 'Structured Mini Bag',
    title: 'Structured Mini Bag',
    copy: 'Espresso leather silhouette with curved arch handle and brushed-brass turn-lock hardware.',
    anchorOffset: [0.0, 0.04, 0.08],
  },
  {
    key: 'Accessory_Set',
    num: '05',
    label: 'Pearl & Brass Hardware',
    title: 'Pearl & Brass Hardware',
    copy: 'Signature Korean-boutique camellia lapel brooch paired with a fine gold teardrop pearl pendant.',
    anchorOffset: [-0.02, 0.0, 0.06],
  },
  {
    key: 'Swing_Tag',
    num: '06',
    label: 'Rosie’s Swing Tag',
    title: 'Rosie’s Swing Tag',
    copy: 'Heavy cotton garment hangtag on silk cord stamped with our Rynjah atelier crest.',
    anchorOffset: [0.0, 0.0, 0.02],
  },
];

function createSwingTagTexture(size) {
  const c = document.createElement('canvas');
  c.width = size;
  c.height = Math.round(size * 1.55);
  const ctx = c.getContext('2d');
  const w = c.width;
  const h = c.height;

  // Heavy ivory cotton paper stock
  ctx.fillStyle = '#FBF6EE';
  ctx.fillRect(0, 0, w, h);

  // Subtle double hairline gold frame
  ctx.strokeStyle = '#B88F4A';
  ctx.lineWidth = Math.max(2, w * 0.012);
  ctx.strokeRect(w * 0.08, h * 0.06, w * 0.84, h * 0.88);
  ctx.lineWidth = Math.max(1, w * 0.004);
  ctx.strokeRect(w * 0.11, h * 0.085, w * 0.78, h * 0.83);

  // Eyelet dot at top center
  ctx.beginPath();
  ctx.arc(w * 0.5, h * 0.13, w * 0.045, 0, Math.PI * 2);
  ctx.fillStyle = '#C8A35A';
  ctx.fill();
  ctx.beginPath();
  ctx.arc(w * 0.5, h * 0.13, w * 0.022, 0, Math.PI * 2);
  ctx.fillStyle = '#3A2320';
  ctx.fill();

  // RB Monogram crest
  ctx.fillStyle = '#69172E';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `600 ${Math.round(w * 0.30)}px Georgia, serif`;
  ctx.fillText('RB', w * 0.5, h * 0.42);

  // Fine gold rule
  ctx.strokeStyle = '#B88F4A';
  ctx.lineWidth = Math.max(1.5, w * 0.008);
  ctx.beginPath();
  ctx.moveTo(w * 0.24, h * 0.56);
  ctx.lineTo(w * 0.76, h * 0.56);
  ctx.stroke();

  // Brand name & Shillong
  ctx.fillStyle = '#1B1417';
  ctx.font = `600 ${Math.round(w * 0.082)}px system-ui, sans-serif`;
  ctx.fillText('ROSIE’S BOUTIQUE', w * 0.5, h * 0.65);

  ctx.fillStyle = '#7E1D39';
  ctx.font = `600 ${Math.round(w * 0.068)}px system-ui, sans-serif`;
  ctx.fillText('RYNJAH · SHILLONG', w * 0.5, h * 0.75);

  ctx.fillStyle = '#6B585E';
  ctx.font = `500 ${Math.round(w * 0.056)}px system-ui, sans-serif`;
  ctx.fillText('CURATED ATELIER', w * 0.5, h * 0.84);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}

function createBoxLidTexture(size) {
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');

  ctx.fillStyle = '#F3E4E6';
  ctx.fillRect(0, 0, size, size);

  // Gold foil border
  ctx.strokeStyle = '#C49D52';
  ctx.lineWidth = Math.max(3, size * 0.012);
  ctx.strokeRect(size * 0.07, size * 0.07, size * 0.86, size * 0.86);

  // Inner seal circle
  ctx.beginPath();
  ctx.arc(size * 0.5, size * 0.43, size * 0.19, 0, Math.PI * 2);
  ctx.strokeStyle = '#C49D52';
  ctx.lineWidth = Math.max(2, size * 0.008);
  ctx.stroke();

  ctx.fillStyle = '#69172E';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `600 ${Math.round(size * 0.16)}px Georgia, serif`;
  ctx.fillText('RB', size * 0.5, size * 0.435);

  ctx.fillStyle = '#1B1417';
  ctx.font = `600 ${Math.round(size * 0.058)}px system-ui, sans-serif`;
  ctx.fillText('ROSIE’S BOUTIQUE', size * 0.5, size * 0.72);

  ctx.fillStyle = '#7E1D39';
  ctx.font = `500 ${Math.round(size * 0.044)}px system-ui, sans-serif`;
  ctx.fillText('RYNJAH · SHILLONG', size * 0.5, size * 0.80);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}

function createKeepsakeBox(isTouch) {
  const group = new THREE.Group();
  group.name = 'Keepsake_Box';

  const MatClass = isTouch ? THREE.MeshStandardMaterial : THREE.MeshPhysicalMaterial;
  const matBoxOuter = new MatClass({
    color: 0xf2e3e5,
    roughness: 0.62,
    metalness: 0.02,
  });
  const matBoxInner = new THREE.MeshStandardMaterial({
    color: 0xfbf5f6,
    roughness: 0.82,
    metalness: 0.0,
  });
  const matBrass = new THREE.MeshStandardMaterial({
    color: 0xdab66b,
    roughness: 0.34,
    metalness: 0.46,
    emissive: 0x3b290c,
    emissiveIntensity: 0.42,
  });
  const matRibbon = new THREE.MeshStandardMaterial({
    color: 0x6d1930,
    roughness: 0.40,
    metalness: 0.04,
  });
  const matTissue = new THREE.MeshStandardMaterial({
    color: 0xfffaf6,
    roughness: 0.9,
    metalness: 0.0,
    side: THREE.DoubleSide,
  });

  const W = 1.18;
  const H = 0.42;
  const D = 0.94;
  const T = 0.032;

  // Hollow box walls + floor
  const floor = new THREE.Mesh(new THREE.BoxGeometry(W, T, D), matBoxOuter);
  floor.position.y = -H * 0.5 + T * 0.5;
  group.add(floor);

  const wallFront = new THREE.Mesh(new THREE.BoxGeometry(W, H, T), matBoxOuter);
  wallFront.position.set(0, 0, D * 0.5 - T * 0.5);
  group.add(wallFront);

  const wallBack = new THREE.Mesh(new THREE.BoxGeometry(W, H, T), matBoxOuter);
  wallBack.position.set(0, 0, -D * 0.5 + T * 0.5);
  group.add(wallBack);

  const wallLeft = new THREE.Mesh(new THREE.BoxGeometry(T, H, D - T * 2), matBoxOuter);
  wallLeft.position.set(-W * 0.5 + T * 0.5, 0, 0);
  group.add(wallLeft);

  const wallRight = new THREE.Mesh(new THREE.BoxGeometry(T, H, D - T * 2), matBoxOuter);
  wallRight.position.set(W * 0.5 - T * 0.5, 0, 0);
  group.add(wallRight);

  // Gold foil trim band around lower body + signature bordeaux satin ribbon accent
  const trimFront = new THREE.Mesh(new THREE.BoxGeometry(W + 0.010, 0.020, D + 0.010), matBrass);
  trimFront.position.y = -H * 0.5 + 0.065;
  group.add(trimFront);

  const ribbonBand = new THREE.Mesh(new THREE.BoxGeometry(0.11, H + 0.004, D + 0.014), matRibbon);
  ribbonBand.position.y = 0;
  group.add(ribbonBand);

  // Soft sculpted pleated tissue-paper bed lining the interior
  const tissueGeo = new THREE.PlaneGeometry(W - T * 2.4, D - T * 2.4, 16, 12);
  tissueGeo.rotateX(-Math.PI / 2);
  const posAttr = tissueGeo.attributes.position;
  for (let i = 0; i < posAttr.count; i++) {
    const x = posAttr.getX(i);
    const z = posAttr.getZ(i);
    const edgeLift = (Math.abs(x) / (W * 0.45)) ** 2 * 0.09 + (Math.abs(z) / (D * 0.45)) ** 2 * 0.07;
    const ripple = Math.sin(x * 16 + z * 8) * 0.012;
    posAttr.setY(i, edgeLift + ripple);
  }
  tissueGeo.computeVertexNormals();
  const tissue = new THREE.Mesh(tissueGeo, matTissue);
  tissue.position.y = -H * 0.5 + T + 0.03;
  group.add(tissue);

  // Hinged lid pivot on the back top edge
  const lidPivot = new THREE.Group();
  lidPivot.position.set(0, H * 0.5, -D * 0.5);
  group.add(lidPivot);

  const lidW = W + 0.036;
  const lidD = D + 0.036;
  const lidRimH = 0.085;

  const lidTopMat = new MatClass({
    color: 0xffffff,
    roughness: 0.54,
    metalness: 0.04,
  });

  // Top plate (top face uses lidTopMat so RB gold crest shines when closed)
  const lidPlate = new THREE.Mesh(
    new THREE.BoxGeometry(lidW, T, lidD),
    [matBoxOuter, matBoxOuter, lidTopMat, matBoxInner, matBoxOuter, matBoxOuter]
  );
  lidPlate.position.set(0, T * 0.5, lidD * 0.5 - 0.018);
  lidPivot.add(lidPlate);

  // Lid skirt rims
  const rimF = new THREE.Mesh(new THREE.BoxGeometry(lidW, lidRimH, 0.022), matBoxOuter);
  rimF.position.set(0, -lidRimH * 0.5 + 0.01, lidD - 0.028);
  lidPivot.add(rimF);

  const rimL = new THREE.Mesh(new THREE.BoxGeometry(0.022, lidRimH, lidD), matBoxOuter);
  rimL.position.set(-lidW * 0.5 + 0.011, -lidRimH * 0.5 + 0.01, lidD * 0.5 - 0.018);
  lidPivot.add(rimL);

  const rimR = new THREE.Mesh(new THREE.BoxGeometry(0.022, lidRimH, lidD), matBoxOuter);
  rimR.position.set(lidW * 0.5 - 0.011, -lidRimH * 0.5 + 0.01, lidD * 0.5 - 0.018);
  lidPivot.add(rimR);

  // Gold foil trim on front lid lip
  const lidGold = new THREE.Mesh(new THREE.BoxGeometry(lidW + 0.004, 0.014, 0.026), matBrass);
  lidGold.position.set(0, -lidRimH + 0.018, lidD - 0.028);
  lidPivot.add(lidGold);

  group.visible = false;
  return {
    group,
    lidPivot,
    lidTopMat,
    lidTextureApplied: false,
  };
}

export function createAtelierScene({ canvas, onReady }) {
  const isTouch = window.matchMedia('(pointer: coarse)').matches;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const texSize = isTouch ? 256 : 512;

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance',
  });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));

  const scene = new THREE.Scene();

  // Studio environment IBL (Desktop uses RoomEnvironment; mobile uses lightweight directional+hemi rig for 4x CPU headroom)
  if (!isTouch) {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const room = new RoomEnvironment();
    scene.environment = pmrem.fromScene(room, 0.04).texture;
    scene.environmentIntensity = 0.62;
    room.dispose();
    pmrem.dispose();
  }

  // Calibrated 3-point couture studio lighting
  const hemi = new THREE.HemisphereLight(0xfffaf5, 0x8b7e82, isTouch ? 1.35 : 0.92);
  scene.add(hemi);

  const keyLight = new THREE.DirectionalLight(0xfff6ed, isTouch ? 2.15 : 1.85);
  keyLight.position.set(2.8, 3.6, 3.8);
  scene.add(keyLight);

  const fillLight = new THREE.DirectionalLight(0xd9ebe7, isTouch ? 0.95 : 0.72);
  fillLight.position.set(-3.2, 2.0, 2.6);
  scene.add(fillLight);

  const rimLight = new THREE.DirectionalLight(0xffe7d1, isTouch ? 1.15 : 1.05);
  rimLight.position.set(-1.4, 3.0, -3.4);
  scene.add(rimLight);

  // Camera
  const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.1, 40);
  camera.position.set(0, 0.88, 4.35);
  camera.lookAt(0, 0.84, 0);

  // Master roots
  const stageRoot = new THREE.Group();
  scene.add(stageRoot);

  const ensemblePivot = new THREE.Group();
  stageRoot.add(ensemblePivot);

  // Soft radial studio contact shadow beneath the stand
  const shadowCanvas = document.createElement('canvas');
  shadowCanvas.width = 128;
  shadowCanvas.height = 128;
  const sctx = shadowCanvas.getContext('2d');
  const grad = sctx.createRadialGradient(64, 64, 4, 64, 64, 62);
  grad.addColorStop(0, 'rgba(22, 16, 19, 0.34)');
  grad.addColorStop(0.55, 'rgba(22, 16, 19, 0.12)');
  grad.addColorStop(1, 'rgba(22, 16, 19, 0)');
  sctx.fillStyle = grad;
  sctx.fillRect(0, 0, 128, 128);
  const shadowTex = new THREE.CanvasTexture(shadowCanvas);
  shadowTex.colorSpace = THREE.SRGBColorSpace;
  const contactShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(1.15, 1.15),
    new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: 0.75 })
  );
  contactShadow.rotation.x = -Math.PI / 2;
  contactShadow.position.y = 0.004;
  ensemblePivot.add(contactShadow);

  // Keepsake box for Beat 4 + dedicated grounded elliptical shadow beneath box
  const keepsake = createKeepsakeBox(isTouch);
  stageRoot.add(keepsake.group);

  const boxShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(1.75, 1.38),
    new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: 0.58 })
  );
  boxShadow.rotation.x = -Math.PI / 2;
  boxShadow.visible = false;
  stageRoot.add(boxShadow);

  // Tracked GLB parts
  const parts = {};
  const restPos = {};
  const dressMaterials = [];
  const sashMaterials = [];
  let loaded = false;

  // Separate Hero canonical colors vs Customizer user colors (never clobber on scroll!)
  const heroDressColor = new THREE.Color('#69172E');
  const heroSashColor = new THREE.Color('#D89AA9');
  const customDressColor = new THREE.Color('#69172E');
  const customSashColor = new THREE.Color('#D89AA9');
  const currentDressColor = new THREE.Color('#69172E');
  const currentSashColor = new THREE.Color('#D89AA9');

  // Calm, orderly sculptural separation offsets for Beat 3 (clear architectural showcase, zero chaos)
  const EXPLODE_OFFSETS = {
    Atelier_Stand_Brass: new THREE.Vector3(0.0, -0.07, -0.14),
    Atelier_Mannequin_Bust: new THREE.Vector3(0.0, 0.08, -0.10),
    Dress_Bodice: new THREE.Vector3(0.0, 0.12, 0.08),
    Dress_Skirt: new THREE.Vector3(0.0, -0.14, 0.04),
    Waist_Sash: new THREE.Vector3(0.0, 0.01, 0.16),
    Sash_Bow: new THREE.Vector3(0.06, 0.01, 0.26),
    Drape_Jacket: new THREE.Vector3(0.0, 0.22, -0.18),
    Boutique_Bag: new THREE.Vector3(0.24, 0.04, 0.12),
    Accessory_Set: new THREE.Vector3(-0.18, 0.19, 0.16),
    Swing_Tag: new THREE.Vector3(-0.20, -0.02, 0.18),
  };

  // Purposeful presentation yaw for each of the 6 craft plates in Beat 3
  const PLATE_YAWS = [0.04, 0.26, -0.18, -0.44, 0.36, 0.46];

  // Load Draco GLB
  const loader = new GLTFLoader();
  const dracoLoader = new DRACOLoader();
  dracoLoader.setDecoderPath('./vendor/draco/');
  loader.setDRACOLoader(dracoLoader);

  loader.load(
    './assets/3d/atelier-ensemble.glb',
    (gltf) => {
      const model = gltf.scene;
      ensemblePivot.add(model);

      const tagTex = createSwingTagTexture(texSize);

      model.traverse((obj) => {
        if (!obj.isMesh) return;
        parts[obj.name] = obj;
        restPos[obj.name] = obj.position.clone();

        // Reset morph target influences cleanly
        if (obj.morphTargetInfluences) {
          for (let i = 0; i < obj.morphTargetInfluences.length; i++) {
            obj.morphTargetInfluences[i] = 0;
          }
        }

        // Convert to tuned materials per platform
        if (obj.material) {
          const srcMat = obj.material;
          if (isTouch && srcMat.isMeshPhysicalMaterial) {
            const std = new THREE.MeshStandardMaterial({
              color: srcMat.color.clone(),
              roughness: srcMat.roughness,
              metalness: srcMat.metalness,
              side: srcMat.side,
            });
            obj.material = std;
          }
          if (obj.name === 'Dress_Bodice' || obj.name === 'Dress_Skirt' || obj.name === 'Variant_Gown_Skirt') {
            obj.material.side = THREE.DoubleSide;
            dressMaterials.push(obj.material);
          }
          if (obj.name === 'Waist_Sash' || obj.name === 'Sash_Bow') {
            obj.material.side = THREE.DoubleSide;
            sashMaterials.push(obj.material);
          }
          if (obj.name === 'Drape_Jacket' || obj.name === 'Variant_Tweed_Coat') {
            obj.material.side = THREE.DoubleSide;
          }
          if (obj.name === 'Swing_Tag') {
            obj.material = new THREE.MeshStandardMaterial({
              map: tagTex,
              roughness: 0.78,
              metalness: 0.02,
            });
          }
        }
      });

      // Hide alternate customizer variant meshes by default
      ['Variant_Gown_Skirt', 'Variant_Tweed_Coat', 'Variant_Clutch'].forEach((n) => {
        if (parts[n]) parts[n].visible = false;
      });

      loaded = true;
      if (typeof onReady === 'function') onReady();
    },
    undefined,
    (err) => {
      console.error('Failed to load atelier-ensemble.glb:', err);
      if (typeof onReady === 'function') onReady();
    }
  );

  // Live state driven by main.js scroll triggers + customizer UI
  const state = {
    heroProgress: 0,      // 0 at y=0 -> 1 as #hero leaves
    storyProgress: 0,     // 0..1 across #story runway
    storyActive: false,
    customProgress: 0,    // 0..1 when #custom is active
    customActive: false,
    customSlotEl: null,
    dragYaw: 0,
    dragTargetYaw: 0,
    silhouette: 'cropped',
    bag: 'mini',
    pointerX: 0,
    pointerY: 0,
  };

  // Smooth damped values
  const smooth = {
    heroP: 0,
    storyP: 0,
    plateYaw: 0,
    customMix: 0,
  };

  let viewW = window.innerWidth;
  let viewH = window.innerHeight;
  let lastResizeW = viewW;
  let lastResizeH = viewH;

  function applyResize(force = false) {
    const nw = window.innerWidth;
    const nh = window.innerHeight;
    // Ignore mobile URL bar height jumps (< 160px) when width is unchanged
    if (!force && nw === lastResizeW && Math.abs(nh - lastResizeH) < 160) {
      return;
    }
    lastResizeW = nw;
    lastResizeH = nh;
    viewW = nw;
    viewH = nh;
    camera.aspect = viewW / Math.max(1, viewH);
    camera.updateProjectionMatrix();
    renderer.setSize(viewW, viewH, false);
  }
  applyResize(true);
  window.addEventListener('resize', () => applyResize(false), { passive: true });

  // Helper: convert normalized viewport coordinates (ndcX in [-1,1], ndcY in [-1,1]) to world X/Y at z=0
  const tmpVec = new THREE.Vector3();
  const tmpBox = new THREE.Box3();
  const tmpAnchor = new THREE.Vector3();

  function visibleDimsAtZ0() {
    const dist = camera.position.z;
    const vFov = THREE.MathUtils.degToRad(camera.fov);
    const h = 2 * Math.tan(vFov * 0.5) * dist;
    const w = h * camera.aspect;
    return { w, h };
  }

  function applyMorph(meshName, targetName, value) {
    const m = parts[meshName];
    if (!m || !m.morphTargetDictionary || !m.morphTargetInfluences) return;
    const idx = m.morphTargetDictionary[targetName];
    if (idx !== undefined) {
      m.morphTargetInfluences[idx] = clamp(value, 0, 1);
    }
  }

  // Pure visual helpers (NEVER overwrite user's Customizer state!)
  function applySilhouetteVisual(mode) {
    if (!loaded) return;
    const isCropped = mode === 'cropped';
    const isGown = mode === 'gown';
    const isCoat = mode === 'coat';
    if (parts.Drape_Jacket) parts.Drape_Jacket.visible = isCropped;
    if (parts.Dress_Skirt) parts.Dress_Skirt.visible = !isGown;
    if (parts.Variant_Gown_Skirt) parts.Variant_Gown_Skirt.visible = isGown;
    if (parts.Variant_Tweed_Coat) parts.Variant_Tweed_Coat.visible = isCoat;
    // Tuck waist sash neatly inside when Longline Coat is draped over the silhouette
    if (parts.Waist_Sash) parts.Waist_Sash.visible = !isCoat;
    if (parts.Sash_Bow) parts.Sash_Bow.visible = !isCoat;
  }

  function applyBagVisual(mode) {
    if (!loaded) return;
    const isMini = mode === 'mini';
    if (parts.Boutique_Bag) parts.Boutique_Bag.visible = isMini;
    if (parts.Variant_Clutch) parts.Variant_Clutch.visible = !isMini;
  }

  function setSilhouette(mode) {
    state.silhouette = mode;
    applySilhouetteVisual(mode);
  }

  function setBag(mode) {
    state.bag = mode;
    applyBagVisual(mode);
  }

  function setDressColor(dressHex, sashHex) {
    customDressColor.set(dressHex);
    if (sashHex) customSashColor.set(sashHex);
  }

  // Project live 3D screen position for Beat 3 SVG leader line
  function getPlateScreenAnchor(plateIndex) {
    const plate = CRAFT_PLATES[plateIndex] || CRAFT_PLATES[0];
    const obj = parts[plate.key];
    if (!obj) {
      return { x: viewW * 0.5, y: viewH * 0.46 };
    }
    obj.updateWorldMatrix(true, false);
    tmpBox.setFromObject(obj);
    tmpBox.getCenter(tmpAnchor);
    tmpAnchor.x += plate.anchorOffset[0];
    tmpAnchor.y += plate.anchorOffset[1];
    tmpAnchor.z += plate.anchorOffset[2];
    tmpAnchor.project(camera);
    return {
      x: (tmpAnchor.x * 0.5 + 0.5) * viewW,
      y: (-tmpAnchor.y * 0.5 + 0.5) * viewH,
    };
  }

  // Lazy-generate keepsake box lid crest texture when needed (deferred off Hero critical path)
  function ensureBoxTexture() {
    if (keepsake.lidTextureApplied) return;
    keepsake.lidTopMat.map = createBoxLidTexture(texSize);
    keepsake.lidTopMat.needsUpdate = true;
    keepsake.lidTextureApplied = true;
  }

  // Main render loop with frameDt-independent exponential damping
  let prevTime = performance.now();
  let running = true;
  let onFrameCallback = null;

  function tick(now) {
    if (!running) return;
    requestAnimationFrame(tick);

    const frameDt = Math.min(0.05, Math.max(0.001, (now - prevTime) * 0.001));
    prevTime = now;

    if (!loaded) return;

    const damp = (cur, tgt, k) => lerp(cur, tgt, 1 - Math.exp(-k * frameDt));

    smooth.heroP = damp(smooth.heroP, state.heroProgress, 12);
    smooth.storyP = damp(smooth.storyP, state.storyProgress, 11);
    smooth.customMix = damp(smooth.customMix, state.customActive ? 1 : 0, 14);
    state.dragYaw = damp(state.dragYaw, state.dragTargetYaw, 10);

    const isMobile = viewW <= 767;
    const isTablet = viewW > 767 && viewW <= 1120;
    const dims = visibleDimsAtZ0();

    // Determine active rendering mode cleanly (NEVER fall into Mode B while Customizer is exiting!)
    const heroStoryVisible = smooth.storyP < 0.992;
    const customVisible = smooth.customMix > 0.015;
    const inCustomMode = (!heroStoryVisible || smooth.customMix > 0.5) && customVisible && Boolean(state.customSlotEl);

    // Smooth colorway tinting (canonical Bordeaux in Hero/Story; user's colorway in Customizer)
    const activeDressTarget = inCustomMode ? customDressColor : heroDressColor;
    const activeSashTarget = inCustomMode ? customSashColor : heroSashColor;
    const colorAlpha = 1 - Math.exp(-10 * frameDt);
    currentDressColor.lerp(activeDressTarget, colorAlpha);
    currentSashColor.lerp(activeSashTarget, colorAlpha);
    // Keep deep dark colorways (Midnight Noir) sumptuous velvet-black, never silver-grey under studio IBL
    const lum = currentDressColor.r * 0.2126 + currentDressColor.g * 0.7152 + currentDressColor.b * 0.0722;
    const isDarkFabric = lum < 0.035;
    for (let i = 0; i < dressMaterials.length; i++) {
      const m = dressMaterials[i];
      m.color.copy(currentDressColor);
      m.roughness = isDarkFabric ? 0.72 : 0.44;
      m.metalness = isDarkFabric ? 0.0 : 0.04;
      if ('sheen' in m) m.sheen = isDarkFabric ? 0.08 : 0.28;
      if ('envMapIntensity' in m) m.envMapIntensity = isDarkFabric ? 0.22 : 1.0;
    }
    for (let i = 0; i < sashMaterials.length; i++) {
      sashMaterials[i].color.copy(currentSashColor);
    }

    const shouldRender = heroStoryVisible || inCustomMode;

    const canvasWrap = canvas.parentElement;
    if (!shouldRender) {
      boxShadow.visible = false;
      if (canvasWrap && canvasWrap.style.opacity !== '0') {
        canvasWrap.style.opacity = '0';
      }
      if (typeof onFrameCallback === 'function') {
        onFrameCallback({ storyP: smooth.storyP, heroP: smooth.heroP, isMobile });
      }
      return;
    }

    const tSec = now * 0.001;
    const idleBreath = reducedMotion ? 0 : Math.sin(tSec * 1.45) * 0.011;
    const idleSway = reducedMotion ? 0 : Math.sin(tSec * 0.72) * 0.04;

    // ---------------------------------------------------------
    // MODE A: LIVE 3D CUSTOMIZER (Exact Slot Tracking + Header-Safe Scissor)
    // ---------------------------------------------------------
    if (inCustomMode) {
      if (typeof onFrameCallback === 'function') {
        onFrameCallback({ storyP: smooth.storyP, heroP: smooth.heroP, isMobile });
      }
      const rect = state.customSlotEl.getBoundingClientRect();
      // Clamp scissor top cleanly below the 64px fixed header so 3D never ghosts behind frosted chrome
      const headerFloor = document.body.classList.contains('past-hero') ? 64 : 0;
      const sx = Math.max(0, Math.floor(rect.left));
      const syTop = Math.max(headerFloor, Math.floor(rect.top));
      const sx2 = Math.min(viewW, Math.ceil(rect.right));
      const sy2 = Math.min(viewH, Math.ceil(rect.bottom));
      const sw = Math.max(0, sx2 - sx);
      const sh = Math.max(0, sy2 - syTop);

      if (sw < 20 || sh < 20) {
        if (canvasWrap) canvasWrap.style.opacity = '0';
        return;
      }

      const customOpacity = clamp(smooth.customMix * 2.4, 0, 1);
      if (canvasWrap) canvasWrap.style.opacity = customOpacity.toFixed(3);

      // Reset story deformations cleanly for Customizer
      keepsake.group.visible = false;
      boxShadow.visible = false;
      contactShadow.visible = true;
      contactShadow.material.opacity = 0.55;
      applyMorph('Drape_Jacket', 'Open', 0);
      applyMorph('Waist_Sash', 'Untie', 0);
      applyMorph('Sash_Bow', 'Untie', 0);
      for (const key in EXPLODE_OFFSETS) {
        if (parts[key] && restPos[key]) {
          parts[key].position.copy(restPos[key]);
        }
      }
      applySilhouetteVisual(state.silhouette);
      applyBagVisual(state.bag);

      // Position ensemble dead-center inside customSlotEl, filling ~76% of slot height below badge!
      const slotCenterX = rect.left + rect.width * 0.5;
      const slotCenterY = rect.top + rect.height * (isMobile ? 0.55 : 0.52);
      const ndcX = (slotCenterX / viewW) * 2 - 1;
      const ndcY = -((slotCenterY / viewH) * 2 - 1);

      const targetModelH = (rect.height / viewH) * dims.h * 0.77;
      const modelScale = targetModelH / 1.68;

      ensemblePivot.visible = true;
      ensemblePivot.scale.setScalar(modelScale);
      ensemblePivot.position.set(
        ndcX * (dims.w * 0.5),
        camera.position.y + ndcY * (dims.h * 0.5) - 0.84 * modelScale + idleBreath * 0.5,
        0
      );
      ensemblePivot.rotation.set(0.04, -0.20 + state.dragYaw + idleSway * 1.1, 0);

      renderer.setScissorTest(true);
      renderer.setScissor(sx, viewH - sy2, sw, sh);
      renderer.render(scene, camera);
      renderer.setScissorTest(false);
      return;
    }

    // ---------------------------------------------------------
    // MODE B: HERO + BEATS 2–4 SCROLL STORY
    // ---------------------------------------------------------
    renderer.setScissorTest(false);

    // Always display canonical hero look in Mode B WITHOUT mutating Customizer state!
    applySilhouetteVisual('cropped');
    applyBagVisual('mini');

    const p = smooth.storyP;
    const hP = smooth.heroP;

    // Beat sub-progresses matching storyboard exact ranges
    const pReveal = smoothstep(0.00, 0.22, p);
    const pExplodeIn = smoothstep(0.22, 0.30, p);
    const pExplodeOut = 1 - smoothstep(0.64, 0.71, p);
    const pExplode = pExplodeIn * pExplodeOut;
    const pBoxEnter = smoothstep(0.68, 0.78, p);
    const pPackIn = smoothstep(0.73, 0.84, p);
    const pLidClose = smoothstep(0.81, 0.90, p);
    const pTilt = smoothstep(0.88, 0.95, p);
    const pExit = smoothstep(0.92, 0.995, p);

    if (p > 0.58) ensureBoxTexture();

    // Target hero framing (Dominant 3D on RIGHT on ALL viewports!)
    // Phones (<=767px): oversized on right (~52% viewport height, confident right bleed, 3/4 turn toward headline)
    // Tablet & Desktop: commanding on right (~76–80% viewport height)
    const heroHeightFrac = isMobile ? 0.53 : isTablet ? 0.74 : 0.78;
    const heroScale = (dims.h * heroHeightFrac) / 1.68;
    const heroNdcX = isMobile ? 0.34 : isTablet ? 0.36 : 0.34;
    const heroNdcY = isMobile ? -0.02 : -0.02;

    const storyHeightFrac = isMobile ? 0.50 : 0.66;
    const storyScale = (dims.h * storyHeightFrac) / 1.68;
    const storyNdcX = 0.0;
    const storyNdcY = isMobile ? -0.04 : -0.02;

    // Glide smoothly from Hero right to dead center across Hero exit + early Beat 2
    const centerGlide = clamp(hP * 0.45 + pReveal * 0.85, 0, 1);
    const baseNdcX = lerp(heroNdcX, storyNdcX, smoothstep(0, 1, centerGlide));
    const baseNdcY = lerp(heroNdcY, storyNdcY, smoothstep(0, 1, centerGlide));
    let curScale = lerp(heroScale, storyScale, smoothstep(0, 1, centerGlide));

    // Subtle zoom back during Beat 3 craft breakdown so exploded parts breathe cleanly inside viewport
    curScale *= lerp(1.0, isMobile ? 0.84 : 0.88, pExplode);

    // Beat 2 morphs: Drape_Jacket opens & Waist_Sash / Sash_Bow untie cleanly
    const morphOpenAmt = smoothstep(0.04, 0.18, p) * (1 - smoothstep(0.66, 0.74, p));
    const morphUntieAmt = smoothstep(0.02, 0.16, p) * (1 - smoothstep(0.66, 0.74, p));
    applyMorph('Drape_Jacket', 'Open', morphOpenAmt);
    applyMorph('Waist_Sash', 'Untie', morphUntieAmt);
    applyMorph('Sash_Bow', 'Untie', morphUntieAmt);

    // Beat 3 calm, orderly sculptural separation
    const explodeScale = isMobile ? 0.78 : 1.0;
    for (const key in EXPLODE_OFFSETS) {
      const obj = parts[key];
      const rp = restPos[key];
      if (!obj || !rp) continue;
      const off = EXPLODE_OFFSETS[key];
      obj.position.set(
        rp.x + off.x * pExplode * explodeScale,
        rp.y + off.y * pExplode * explodeScale,
        rp.z + off.z * pExplode * explodeScale
      );
    }

    // Beat 4: Pack gracefully into the hollow Keepsake Box
    const packScale = lerp(1.0, 0.34, pPackIn);
    const finalScale = curScale * packScale;

    let worldX = baseNdcX * (dims.w * 0.5);
    let worldY = camera.position.y + baseNdcY * (dims.h * 0.5) - 0.84 * finalScale + idleBreath;
    let worldZ = 0;

    // Beat 3 purposeful presentation yaw turning the active detail toward viewer
    const pPlateSpan = clamp((p - 0.22) / (0.68 - 0.22), 0, 1);
    const pStepT = clamp((pPlateSpan - 0.04) / 0.91, 0, 0.999);
    const activePlateIdx = Math.floor(pStepT * CRAFT_PLATES.length);
    const targetPlateYaw = pExplode > 0.05 ? PLATE_YAWS[activePlateIdx] * pExplode : 0;
    smooth.plateYaw = damp(smooth.plateYaw, targetPlateYaw, 8);

    // Rotation choreography: 3/4 Hero facing headline -> poised unveil turn -> per-plate detail turn -> box fold
    const pointerYaw = isTouch ? 0 : state.pointerX * 0.12;
    const pointerPitch = isTouch ? 0 : state.pointerY * 0.04;
    let rotY = lerp(isMobile ? -0.34 : -0.28, 0.14, pReveal) * (1 - pExplode * 0.85)
      + smooth.plateYaw
      + idleSway
      + pointerYaw;
    let rotX = pointerPitch;

    if (pBoxEnter > 0.002) {
      keepsake.group.visible = true;
      const boxScale = (dims.h * (isMobile ? 0.30 : 0.40)) / 1.18;
      keepsake.group.scale.setScalar(boxScale);

      // Position Keepsake Box comfortably below the Beat 4 header so open lid NEVER overlaps copy!
      const boxRestY = camera.position.y - (isMobile ? 0.34 : 0.22);
      const boxY = lerp(-dims.h * 0.68, boxRestY - pExit * 0.28, pBoxEnter);
      keepsake.group.position.set(0, boxY, 0);
      keepsake.group.rotation.set(
        lerp(0.28, 0.78, pTilt),
        lerp(-0.22, 0.10, pTilt) + idleSway * 0.3,
        0
      );

      // Hinged lid swings smoothly closed (-1.65 rad open -> 0 closed)
      keepsake.lidPivot.rotation.x = lerp(-1.62, 0.0, pLidClose);

      // Glide ensemble gracefully down into tissue bed before lid closes
      worldX = lerp(worldX, 0, pPackIn);
      worldY = lerp(worldY, boxY - 0.03, pPackIn);
      worldZ = lerp(0, 0.04, pPackIn);
      rotX = lerp(rotX, -Math.PI * 0.44, pPackIn);
      rotY = lerp(rotY, 0, pPackIn);

      // Hide ensemble cleanly once tucked under closed lid so zero Z-clipping occurs
      ensemblePivot.visible = pLidClose < 0.72;
      contactShadow.visible = pBoxEnter < 0.18;

      // Ground the Keepsake Box with a soft elliptical contact shadow directly underneath
      boxShadow.visible = true;
      boxShadow.scale.setScalar(boxScale);
      boxShadow.position.set(0, boxY - 0.30 * boxScale, -0.05);
      boxShadow.material.opacity = 0.52 * pBoxEnter * (1 - pExit);
    } else {
      keepsake.group.visible = false;
      boxShadow.visible = false;
      ensemblePivot.visible = true;
      contactShadow.visible = true;
      contactShadow.material.opacity = lerp(0.75, 0.32, pExplode);
    }

    ensemblePivot.scale.setScalar(finalScale);
    ensemblePivot.position.set(worldX, worldY, worldZ);
    ensemblePivot.rotation.set(rotX, rotY, 0);

    // Fade canvas cleanly at the very end of Beat 4 into #statement (zero pop, zero void)
    const stageOp = 1 - pExit;
    if (canvasWrap) {
      canvasWrap.style.opacity = stageOp.toFixed(3);
    }

    renderer.render(scene, camera);

    if (typeof onFrameCallback === 'function') {
      onFrameCallback({ storyP: p, heroP: hP, isMobile });
    }
  }

  requestAnimationFrame(tick);

  // Subtle desktop pointer parallax
  if (!isTouch && !reducedMotion) {
    window.addEventListener(
      'pointermove',
      (e) => {
        state.pointerX = (e.clientX / Math.max(1, viewW)) * 2 - 1;
        state.pointerY = (e.clientY / Math.max(1, viewH)) * 2 - 1;
      },
      { passive: true }
    );
  }

  return {
    state,
    setDressColor,
    setSilhouette,
    setBag,
    getPlateScreenAnchor,
    setOnFrame(fn) {
      onFrameCallback = fn;
    },
    forceResize() {
      applyResize(true);
    },
  };
}
