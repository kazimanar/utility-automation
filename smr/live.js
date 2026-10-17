const D = __DATA__;
__MODEL__
const stage = document.querySelector(".smr-stage");
const back = stage.querySelector(".smr-back");
const front = stage.querySelector(".smr-front");
const readout = document.querySelector("[data-readout]");
const still = matchMedia("(prefers-reduced-motion: reduce)");
const LIGHT = (stage.closest("[data-theme]")?.getAttribute("data-theme") ?? "dark") !== "dark" ? 1 : 0;
const DEG = Math.PI / 180;
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const SC = [2.5, 4.5];
const FIRE_OF_T = (t) => (t - D.tMin) / (D.tMax - D.tMin);

// The projection, in the page: the same numbers the build used.
const C = D.camera;
const [sinA, cosA, sinE, cosE] = C.cam;
const proj = ([x, y, z]) => [C.origin[0] + (x * cosA - y * sinA) * C.k, C.origin[1] + ((x * sinA + y * cosA) * sinE - z * cosE) * C.k];
const pathD = (pts) => pts.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`).join("");

// ---------- the parts that move ----------
const wheelEls = [...stage.querySelectorAll("[data-wheel]")].map((el) => ({ el, spokes: el.querySelector("[data-spokes]"), w: D.wheels.find((w) => w.drive === el.dataset.wheel) }));
const needle = stage.querySelector("[data-needle]");
const bars = Object.fromEntries([...stage.querySelectorAll("[data-bar]")].map((el) => [el.dataset.bar, el]));
const flameEls = [...stage.querySelectorAll("[data-flame]")];
const at3 = (F, s, r, a) => [F.o[0] + F.a[0] * s + r * (Math.cos(a) * F.u[0] + Math.sin(a) * F.v[0]), F.o[1] + F.a[1] * s + r * (Math.cos(a) * F.u[1] + Math.sin(a) * F.v[1]), F.o[2] + F.a[2] * s + r * (Math.cos(a) * F.u[2] + Math.sin(a) * F.v[2])];
function spokes(w, turn) {
  let d = "";
  for (let i = 0; i < 3; i++) {
    const a = turn + (i * 2 * Math.PI) / 3;
    d += pathD([proj(at3(w, 0, 1.1, a)), proj(at3(w, 0, w.r - 0.6, a))]);
  }
  return d;
}
function needleD(t) {
  // 270° sweep from 600 °C at −135° to 1000 °C at +135°, measured clockwise from −y seen from above.
  const share = clamp((t - 600) / 400, 0, 1);
  const a = (-135 + 270 * share) * DEG;
  const [x, y, z] = D.gauge.c;
  const tip = [x + Math.sin(a) * D.gauge.r, y - Math.cos(a) * D.gauge.r, z + 0.2];
  const tail = [x - Math.sin(a) * 1.8, y + Math.cos(a) * 1.8, z + 0.2];
  return pathD([proj(tail), proj(tip)]);
}

// ---------- flames: WebGL in the firebox, an SVG fallback underneath ----------
const FRAGMENT = `
uniform float uLen;
uniform float uFire;
uniform float uLight;
uniform float uTubes[${D.tubes.length}];
uniform vec2 uFlames[${D.flames.length}];
const float R0=${D.flame.r.toFixed(2)};
const float TOP=${D.flameTop.toFixed(1)};
const float TR=${D.tubeR.toFixed(2)};
const float ZIN=${D.box.z0.toFixed(1)};
const vec4 OPEN=vec4(${D.box.x0.toFixed(1)},${D.box.x1.toFixed(1)},${D.box.z0.toFixed(1)},${D.box.z1.toFixed(1)});
const float FRONT=${D.box.y1.toFixed(1)};
vec4 over(vec4 top,vec4 under){return top+under*(1.-top.a);}
// One flame along this pixel's ray: a vertical cone hanging from the burner throat, narrow at the tile, widest a fifth of the way down.
// u: across the screen from the axis, s: down the axis, both in world units.
float flameOf(vec2 vb,vec2 base,float px,out float core,out float near,out float ax){
  vec2 a=project(vec3(base,TOP));
  float u=(vb.x-a.x)/uK;
  float s=(vb.y-a.y)/(uK*uCam.w);
  float x=clamp(s/uLen,0.,1.);
  float dTip=max(s-uLen,0.)+max(-s,0.);
  near=exp(-(u*u)/(2.*R0*R0*9.))*exp(-dTip*dTip/(2.*R0*R0*16.))*smoothstep(-6.,2.,s);
  core=0.;
  ax=0.;
  if(s<-3.||s>uLen+10.||abs(u)>R0*3.)return 0.;
  float t=uTime;
  float wob=(noise2(vec2(s*.11-t*1.7,base.x*.13+base.y*.07))-.5)*1.6*x;
  float r=R0*(.55+.6*smoothstep(0.,.22,x))*pow(max(1.-x,0.),.6)+.2;
  float d=abs(u-wob*x*2.6);
  float edge=1.-smoothstep(r*.25,r*1.05+.7*px,d);
  float tongue=fbm2(vec2(u*.32+base.x,s*.075-t*1.9));
  float len=uLen*(.86+.24*tongue);
  float along=smoothstep(-1.,1.6,s)*(1.-smoothstep(len*.62,len,s));
  float body=edge*along;
  float axis=1.-smoothstep(0.,r*.9,d);
  ax=axis*(1.-smoothstep(.5,1.,x));
  core=axis*axis*(1.-smoothstep(.05,.55,x))*smoothstep(-.5,1.2,s);
  return body*mix(1.,1.25-.5*smoothstep(0.,r,d),uLight);
}
float tubeCover(vec2 vb){
  float c=0.;
  for(int i=0;i<${D.tubes.length};i++){
    vec2 a=project(vec3(uTubes[i],0.,TOP));
    vec2 b=project(vec3(uTubes[i],0.,ZIN));
    float w=TR*uK;
    float inX=1.-smoothstep(w-.35,w+.35,abs(vb.x-a.x));
    float inY=smoothstep(a.y-.3,a.y+.3,vb.y)*(1.-smoothstep(b.y-.3,b.y+.3,vb.y));
    c=max(c,inX*inY);
  }
  return c;
}
// Everything seen through the open side of the firebox, tested in the plane of the opening.
float cavity(vec2 vb,float px){
  vec3 p=onWallY(vb,FRONT);
  float soft=.7*px;
  return window(p.x,OPEN.x,OPEN.y,soft)*window(p.z,OPEN.z,OPEN.w,soft/uCam.w);
}
vec4 inkFor(vec3 seen,float cover){
  vec3 absorbed=1.-seen;
  float a=max(max(absorbed.r,max(absorbed.g,absorbed.b)),cover);
  return vec4(vec3(a)-absorbed,a);
}
// Paper ramp for the flame: white → orange edge → saturated yellow-orange body → a cream core at the throat.
vec4 flameInk(float e,float core,float ax){
  vec3 edge=vec3(.98,.5,.12);
  vec3 body=vec3(1.,.66,.12);
  vec3 seen=mix(vec3(1.),edge,smoothstep(.0,.35,e));
  seen=mix(seen,body,smoothstep(.3,.8,e));
  seen=mix(seen,vec3(1.,.84,.34),.75*ax*smoothstep(.45,.9,e));
  seen=mix(seen,vec3(1.,.95,.8),smoothstep(.25,.85,core));
  vec4 ink=inkFor(seen,.92*smoothstep(.4,.9,core));
  return ink*smoothstep(0.,.18,e+core);
}
vec4 tintInk(float g){
  vec3 seen=mix(vec3(1.),vec3(1.,.72,.45),1.-exp(-1.8*g));
  vec4 ink=inkFor(seen,0.);
  return ink*.42;
}
vec4 darkFlame(float e,float core){
  vec3 c=vec3(1.,.36,.06)*e*1.3+vec3(1.,.75,.3)*e*e*.9+vec3(1.,.95,.82)*core*1.2;
  c=tonemap(c,1.3);
  return vec4(c,max(c.r,max(c.g,c.b)));
}
void main(){
  vec2 vb=viewOf(gl_FragCoord.xy);
  float px=pixelOf();
  float inside=cavity(vb,px);
  if(inside<.001){gl_FragColor=vec4(0.);return;}
  float cover=tubeCover(vb);
  vec4 ink=vec4(0.);
  float glow=0.;
  for(int i=0;i<${D.flames.length};i++){
    vec2 base=uFlames[i];
    float core,near,ax;
    float e=flameOf(vb,base,px,core,near,ax)*uFire;
    core*=uFire;
    glow+=near*uFire;
    if(base.y<0.){e*=1.-cover;core*=1.-cover;}
    vec4 f=uLight>.5?flameInk(1.-exp(-2.4*e),core,ax):darkFlame(e,core);
    ink=base.y<0.?over(ink,f):over(f,ink);
  }
  glow=(glow*.32+.08*uFire)*inside;
  vec4 tint=uLight>.5?tintInk(glow):vec4(vec3(1.,.5,.18)*glow*.35,glow*.35);
  ink=over(ink*inside,tint);
  ink.rgb=min(ink.rgb,vec3(ink.a));
  float n=(hash12(gl_FragCoord.xy+fract(uTime*.61)*91.)+hash12(gl_FragCoord.yx*1.37+fract(uTime*.37)*57.)-1.)/255.;
  ink=max(ink+n*smoothstep(0.,1.5/255.,ink.a),0.);
  gl_FragColor=ink;
}`;
const layer = glLayer({
  canvas: stage.querySelector(".smr-gl"),
  fragment: FRAGMENT,
  view: [D.W, D.H],
  camera: D.camera,
  uniforms: ["uLen", "uFire"],
  fixed: { uLight: LIGHT, uTubes: new Float32Array(D.tubes), uFlames: new Float32Array(D.flames.flatMap((f) => [f.x, f.y])) },
});
if (layer) stage.setAttribute("data-gl", "");

// ---------- state ----------
const fire = { x: FIRE_OF_T(870), v: 0 };
const steam = { x: 3, v: 0 };
let target = { fire: fire.x, sc: steam.x };
let shown = "";
let frame = 0, last = 0, clock = 0, tourClock = 0, touring = !still.matches, visible = false, idle = 0;
const TOUR = [
  [FIRE_OF_T(870), 3],
  [FIRE_OF_T(760), 3],
  [FIRE_OF_T(760), 4.2],
  [FIRE_OF_T(930), 4.2],
  [FIRE_OF_T(930), 2.6],
];
const SPAN = 3.4;

function draw() {
  const t = tempOf(fire.x);
  const o = outlet(t, steam.x);
  const len = D.flame.min + (D.flame.max - D.flame.min) * fire.x;
  for (const { spokes: el, w } of wheelEls) el.setAttribute("d", spokes(w, w.drive === "fire" ? fire.x * 5 : (steam.x - SC[0]) * 2.4));
  needle.setAttribute("d", needleD(t));
  for (const gas of D.bars.gases) {
    const el = bars[gas];
    const h = (D.bars.z1 - D.bars.z0 - 2) * clamp(o.dry[gas], 0, 1);
    el.setAttribute("y", (-D.bars.z0 - 1 - h).toFixed(2));
    el.setAttribute("height", Math.max(h, 0.01).toFixed(2));
  }
  const sy = len / 60;
  for (const el of flameEls) el.style.transform = `scale(${(0.82 + 0.3 * fire.x).toFixed(3)}, ${sy.toFixed(3)})`;
  stage.style.setProperty("--smr-fire", fire.x.toFixed(3));
  const text = `${Math.round(t)} °C · S/C ${steam.x.toFixed(1)} · CH₄ slip ${(o.dry.CH4 * 100).toFixed(1)}% · H₂ ${(o.dry.H2 * 100).toFixed(0)}%`;
  if (text !== shown) {
    readout.textContent = text;
    shown = text;
    stage.setAttribute("aria-valuenow", String(Math.round(t)));
    stage.setAttribute("aria-valuetext", `outlet ${Math.round(t)} degrees, steam to carbon ${steam.x.toFixed(1)}, methane slip ${(o.dry.CH4 * 100).toFixed(1)} percent, hydrogen ${(o.dry.H2 * 100).toFixed(0)} percent dry`);
  }
  if (layer) layer.draw({ uLen: len, uFire: smooth(0, 1, fire.x * 4 + 0.6) }, still.matches ? 0.8 : clock);
}

function tick(now) {
  const dt = last ? Math.min((now - last) / 1000, 1 / 30) : 1 / 60;
  last = now;
  const calm = still.matches;
  clock += dt;
  if (touring) {
    tourClock += dt;
    const i = Math.floor(tourClock / SPAN) % TOUR.length;
    target = { fire: TOUR[i][0], sc: TOUR[i][1] };
  }
  const a = settle(fire, target.fire, dt, 0.9, calm);
  const b = settle(steam, target.sc, dt, 0.9, calm);
  draw();
  const flicker = layer && !calm;
  frame = visible && (a || b || touring || flicker) ? requestAnimationFrame(tick) : 0;
}
const run = () => {
  if (!frame && visible) {
    last = 0;
    frame = requestAnimationFrame(tick);
  }
};
const steer = (next) => {
  touring = false;
  target = { fire: clamp(next.fire, 0, 1), sc: clamp(next.sc, SC[0], SC[1]) };
  clearTimeout(idle);
  idle = setTimeout(() => {
    touring = !still.matches;
    tourClock = 0;
    run();
  }, 5000);
  run();
};
new IntersectionObserver((entries) => {
  visible = entries[entries.length - 1].isIntersecting;
  if (visible) run();
}, { rootMargin: "120px 0px" }).observe(stage);
stage.addEventListener("pointermove", (event) => {
  const box = stage.getBoundingClientRect();
  const fx = clamp(((event.clientX - box.left) / box.width - 0.12) / 0.76, 0, 1);
  const fy = clamp(((event.clientY - box.top) / box.height - 0.12) / 0.76, 0, 1);
  steer({ fire: fx, sc: SC[1] - fy * (SC[1] - SC[0]) });
});
stage.addEventListener("keydown", (event) => {
  const step = { ArrowRight: [0.05, 0], ArrowLeft: [-0.05, 0], ArrowUp: [0, 0.25], ArrowDown: [0, -0.25] }[event.key];
  if (event.key === "Home") return event.preventDefault(), steer({ fire: 0, sc: target.sc });
  if (event.key === "End") return event.preventDefault(), steer({ fire: 1, sc: target.sc });
  if (!step) return;
  event.preventDefault();
  steer({ fire: target.fire + step[0], sc: target.sc + step[1] });
});
addEventListener("resize", () => draw());
if (still.matches) touring = false;
draw();
