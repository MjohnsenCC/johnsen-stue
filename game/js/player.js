// The person in the room: walking, crouching, looking.
import { R, G } from './phys.js';
const grp = (m, f) => (m << 16 | f) >>> 0, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export class Player {
  constructor(phys, x = 0, z = 0) {
    this.ph = phys; const w = phys.w; this.body = w.createRigidBody(R.RigidBodyDesc.kinematicPositionBased().setTranslation(x, .80, z)); this.col = w.createCollider(R.ColliderDesc.capsule(.54, .20).setCollisionGroups(grp(G.PLAYER, G.STATIC | G.DYN)).setFriction(.1), this.body);
    const k = this.kcc = w.createCharacterController(.015); k.enableAutostep(.09, .06, false); k.setApplyImpulsesToDynamicBodies(true); k.setCharacterMass(26); k.setSlideEnabled(true); this.x = x; this.z = z; this.yaw = 0; this.pitch = 0; this.vy = 0; this.vp = 0; this.eye = 1.55; this.low = false; this.lowK = 0; this.vx = 0; this.vz = 0; this.speed = 0; this.dist = 0; this.bob = 0; this.goal = null; this.onStep = null; this.half = .54;
  }
  crouch(on) { this.low = on; }
  look(dx, dy) { this.yaw -= dx; this.pitch = clamp(this.pitch - dy, -1.45, 1.35); }
  walkTo(x, z) { this.goal = { x, z, t: 0, d: Math.hypot(x - this.x, z - this.z) }; }
  teleport(x, z) { this.x = x; this.z = z; this.body.setTranslation({ x, y: this.half + .215, z }, true); this.vx = this.vz = 0; this.goal = null; }
  // sx, sy: stick, right and forward
  step(dt, sx, sy) {
    const m = Math.hypot(sx, sy), g = this.goal; let tx = 0, tz = 0; const top = this.low ? .75 : 1.55, s = Math.sin(this.yaw), c = Math.cos(this.yaw);
    if (m > .05) { this.goal = null; const k = Math.min(1, m) * top; tx = (sx * c - sy * s) / m * k; tz = (-sx * s - sy * c) / m * k; } else if (g) { const dx = g.x - this.x, dz = g.z - this.z, d = Math.hypot(dx, dz); g.t += dt; if (d < .10 || g.t > 5 || (g.t > .5 && this.speed < .06)) this.goal = null; else { const k = Math.min(top * .85, d * 3.2); tx = dx / d * k; tz = dz / d * k; } }
    const a = 1 - Math.exp(-dt * 11); this.vx += (tx - this.vx) * a; this.vz += (tz - this.vz) * a; const want = this.low ? .13 : .54; if (Math.abs(this.half - want) > .001) { const n = this.half + clamp(want - this.half, -dt * 2.4, dt * 2.4); this.half = n; this.col.setHalfHeight(n); }
    const h = this.half + .215; if (Math.abs(this.vx) + Math.abs(this.vz) > .004) { this.kcc.computeColliderMovement(this.col, { x: this.vx * dt, y: -.002, z: this.vz * dt }, undefined, grp(G.PLAYER, G.STATIC | G.DYN)); const q = this.kcc.computedMovement(), ox = this.x, oz = this.z; this.x += q.x; this.z += q.z; const d = Math.hypot(this.x - ox, this.z - oz); this.speed += (d / dt - this.speed) * .3; this.dist += d; this.bob += d; } else this.speed *= .8;
    this.body.setNextKinematicTranslation({ x: this.x, y: h, z: this.z }); if (this.dist > .66) { this.dist = 0; if (this.onStep) this.onStep(clamp(this.speed / 1.55, 0, 1), this.low); }
  }
  camera(cam, dt) {
    const k = 1 - Math.exp(-dt * 9), e = this.low ? .50 : 1.55; this.eye += (e - this.eye) * k; const b = Math.min(1, this.speed / 1.2) * (this.low ? .4 : 1), ph = this.bob / .66 * Math.PI; cam.position.set(this.x + Math.cos(this.yaw) * Math.sin(ph) * .007 * b, this.eye + (Math.abs(Math.sin(ph)) - .5) * .014 * b, this.z - Math.sin(this.yaw) * Math.sin(ph) * .007 * b); cam.rotation.set(this.pitch, this.yaw, Math.sin(ph) * .0016 * b, 'YXZ');
  }
}
