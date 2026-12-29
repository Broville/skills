import assert from "node:assert/strict";
import { beginDrag, moveDrag, releaseDrag, closeByControl } from "../references/gesture-policy.mjs";

const begin = (rendered = 0) => beginDrag(100, 0, () => rendered, () => {});
const end = (drag, eventType, timeMs, extras = {}) => releaseDrag(drag, {
  eventType, timeMs, distanceThreshold: 150,
  renderedTop: 80 + drag.positionY, viewportBottom: 900, ...extras,
});

const far = moveDrag(begin(), 280, 20);
for (const type of ["pointercancel", "lostpointercapture"]) {
  assert.deepEqual(end(far, type, 21), {
    dismiss: false, targetY: 0, velocity: 0, bounce: 0, motion: "spring",
  }, type + " cannot dismiss even past distance and fast velocity");
}
console.log("PASS cancellation never dismisses (distance + velocity)");

let rendered = 73;
const caught = beginDrag(100, 5, () => rendered, () => { rendered = 300; });
assert.equal(caught.positionY, 73, "snapshot is before stopping old animation");
assert.equal(moveDrag(caught, 100, 6).positionY, 73, "zero movement cannot jump");
const moved = moveDrag(caught, 112, 15);
assert.equal(moved.positionY, 85, "pointer delta is relative to rendered snapshot");
const caughtAgain = beginDrag(200, 20, () => 84, () => {});
assert.equal(moveDrag(caughtAgain, 201, 21).positionY, 85, "rapid re-catch anchors actual rendered position");
console.log("PASS rapid interruption starts at actual rendered position");

const intentional = end(far, "pointerup", 21);
assert.equal(intentional.dismiss, true);
assert.ok(80 + intentional.targetY > 900, "translated top clears viewport");
const control = closeByControl(0, 500, 1400);
assert.ok(500 + control.targetY > 1400, "wide viewport clearance exceeds one card height");
assert.deepEqual({ velocity: control.velocity, bounce: control.bounce }, { velocity: 0, bounce: 0 });
console.log("PASS intentional gesture and control dismissal clear viewport; control has no bounce");

const reversed = moveDrag(far, 260, 30);
assert.ok(reversed.positionY >= 150);
assert.equal(end(reversed, "pointerup", 31).dismiss, false);
console.log("PASS fast reversal overrides distance");

const flick = moveDrag(begin(), 120, 20);
assert.equal(end(flick, "pointerup", 21).dismiss, true);
assert.equal(end(flick, "pointerup", 80).dismiss, false, "stale speed is zero after rest");
assert.equal(moveDrag(flick, 120, 75), flick, "repeated position must not refresh stale speed");
console.log("PASS outward flick dismisses, resting release cannot reuse stale velocity");

const reduced = end(far, "pointerup", 21, { reducedMotion: true });
assert.equal(reduced.dismiss, true);
assert.equal(reduced.targetY, intentional.targetY);
assert.equal(reduced.motion, "short-settle");
assert.equal(reduced.velocity, 0);
assert.equal(reduced.bounce, 0);
assert.equal(closeByControl(0, 80, 900, true).motion, "short-settle");
console.log("PASS reduced motion suppresses fling/bounce without changing intent");

console.log("Gesture policy: 6 deterministic scenarios passed (no browser or app claims).");
