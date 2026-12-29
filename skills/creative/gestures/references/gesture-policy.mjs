// Original illustrative policy for a downward, translation-only swipe.
// The UI owns pointer capture, scroll arbitration, animation and focus.
export function beginDrag(pointerY, timeMs, readRenderedY, stopAnimation) {
  const positionY = readRenderedY(); // sample BEFORE stopping an animation
  stopAnimation();
  return { originPointerY: pointerY, originY: positionY, positionY,
    lastPointerY: pointerY, lastMoveAt: timeMs, lastVelocity: 0 };
}

export function moveDrag(drag, pointerY, timeMs) {
  if (pointerY === drag.lastPointerY) return drag; // no real movement
  return {
    ...drag,
    positionY: drag.originY + pointerY - drag.originPointerY,
    lastPointerY: pointerY,
    lastVelocity: 1000 * (pointerY - drag.lastPointerY) /
      Math.max(8, timeMs - drag.lastMoveAt),
    lastMoveAt: timeMs,
  };
}

export function downwardExitY(currentY, renderedTop, viewportBottom, margin = 1) {
  // renderedTop and viewportBottom share viewport coordinates; the rest of the
  // element is below its top. Positive margin makes it entirely offscreen.
  return currentY + Math.max(0, viewportBottom - renderedTop + margin);
}

export function releaseDrag(drag, {
  eventType, timeMs, distanceThreshold, renderedTop, viewportBottom,
  reducedMotion = false, outwardSpeed = 500, reverseSpeed = 200,
}) {
  // Only an intentional pointerup can dismiss. Call once, and clear the active
  // drag before handling releasePointerCapture / normal lostpointercapture.
  const released = eventType === "pointerup";
  const velocity = released && timeMs - drag.lastMoveAt <= 50 ?
    drag.lastVelocity : 0;
  const dismiss = released && velocity >= -reverseSpeed &&
    (drag.positionY >= distanceThreshold ||
      (drag.positionY > 0 && velocity > outwardSpeed));
  return {
    dismiss,
    targetY: dismiss ? downwardExitY(drag.positionY, renderedTop, viewportBottom) : 0,
    velocity: reducedMotion || !released ? 0 : velocity,
    bounce: reducedMotion || !released ? 0 : 0.2,
    motion: reducedMotion ? "short-settle" : "spring",
  };
}

export function closeByControl(currentY, renderedTop, viewportBottom, reducedMotion = false) {
  return { dismiss: true, targetY: downwardExitY(currentY, renderedTop, viewportBottom),
    velocity: 0, bounce: 0, motion: reducedMotion ? "short-settle" : "transition" };
}
