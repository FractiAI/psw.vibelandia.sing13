// Touch controls. The pure core (touchIntent, createTouchState) takes plain numbers and
// runs in Node; createTouchControls is the thin wrapper that listens to pointer events of
// type 'touch' and draws plain DOM elements over the canvas, never into the game frame.
//
// Handheld gestures (whole surface):
//  - Swipe / drag: turns the view (look) on the ground; a short flick on top-down faces that way.
//  - Press and long-hold: walks in the direction of the finger from where it landed.
//  - Double-tap: selects / interacts (accept).
// A button steps through the views. Back and Menu still make interface actions
// (src/input/interface.ts); double-tap also pulses accept for battles and dialogue.

import { IDLE, walksOnGround,                            } from '../sim/state.js';
import { MAX_LOOK, applyStickDeadZone } from './merge.js';
import { NO_DIRECTIONS, NO_UI, UI_ACTIONS, createUiPulses, stickDirections,                            } from './interface.js';

/** The on-screen buttons that make interface actions, with their labels. Double-tap also pulses accept. */
export const TOUCH_UI_BUTTONS                                                                   = [
  { action: 'accept', label: 'OK' },
  { action: 'back', label: 'Back' },
  { action: 'menu', label: 'Menu' },
];

/** @deprecated Zones are no longer split; kept so older tests can still name the surface. */
                                        

/** One finger on the screen. Positions are in pixels of the touch surface. */
                             
                      
                           
                          
                          
                      
            
            
                                                               
                
                
                                                          
                   
                                                   
                   
 

                               
                                                                    
                          
                                                                       
                            
                                                
                                   
                                                                                                      
                            
                                                               
                          
                                                              
                           
                                                                  
                               
 

export const TOUCH_DEFAULTS               = {
  radius: 56,
  deadZone: 0.2,
  lookSensitivity: 0.006,
  sprintAt: 0.95,
  holdMs: 200,
  tapSlop: 18,
  doubleTapMs: 340,
};

/** @deprecated The whole surface is one gesture pad; always reports `look`. */
export function zoneAt(_x        , _width        )            {
  return 'look';
}

const clampLook = (look        )         => Math.max(-MAX_LOOK, Math.min(MAX_LOOK, look));

/** Axis from a finger's offset from its landing point. */
function stickAxes(t            , options              )                                                                 {
  const rawX = (t.x - t.startX) / options.radius;
  const rawY = (t.y - t.startY) / options.radius;
  const m = Math.hypot(rawX, rawY);
  const k = m > 1 ? 1 / m : 1;
  const [axisX, axisY] = applyStickDeadZone(rawX * k, rawY * k, options.deadZone);
  return { axisX: axisX + 0, axisY: axisY + 0, sprint: Math.min(m, 1) >= options.sprintAt, raw: Math.min(m, 1) };
}

/** The intent for the fingers now down. The one-shot view switch and interact are added by the caller. */
export function touchIntent(touches                       , view          , options               = TOUCH_DEFAULTS)         {
  let axisX = 0;
  let axisY = 0;
  let sprint = false;
  let look = 0;
  const ground = walksOnGround(view);
  for (const t of touches) {
    if (t.walking) {
      const stick = stickAxes(t, options);
      axisX += stick.axisX;
      axisY += stick.axisY;
      if (ground && stick.sprint) sprint = true;
    } else if (ground) {
      look += (t.x - t.prevX) * options.lookSensitivity;
    }
  }
  const len = Math.hypot(axisX, axisY);
  if (len > 1) {
    axisX /= len;
    axisY /= len;
  }
  return { ...IDLE, axisX, axisY, look: clampLook(look), sprint };
}

                             
                                                                    
                                                              
                                               
                       
                                                                                   
                            
                                                                          
                    
                                                                                             
                                  
                                    
                                                                                                                               
                             
                                                                                                    
                               
                                             
                                          
                                                                                                     
                         
 

export function createTouchState(options               = TOUCH_DEFAULTS)             {
  const touches = new Map                    ();
  let toggle = false;
  let interact = false;
  let flick                                          = null;
  let clock = 0;
  let lastTap                                             = null;
  const down = new Set          ();
  const tapped = new Set          ();
  const pulses = createUiPulses();
  let leaning = NO_DIRECTIONS;

  const armWalkers = () => {
    for (const t of touches.values()) {
      if (!t.walking && clock - t.t0 >= options.holdMs) t.walking = true;
    }
  };

  return {
    get touches() { return [...touches.values()]; },
    get clock() { return clock; },
    advance(dt) {
      if (!(dt > 0)) return;
      clock += dt * 1000;
      armWalkers();
    },
    down(id, x, y, _width) {
      // One primary gesture finger; a second finger is ignored so look and walk stay unambiguous.
      if (touches.size > 0) return;
      touches.set(id, {
        id,
        zone: 'look',
        startX: x,
        startY: y,
        t0: clock,
        x,
        y,
        prevX: x,
        prevY: y,
        drifted: false,
        walking: false,
      });
    },
    move(id, x, y) {
      const t = touches.get(id);
      if (!t) return;
      t.x = x;
      t.y = y;
      if (Math.hypot(x - t.startX, y - t.startY) >= options.tapSlop) t.drifted = true;
      if (!t.walking && clock - t.t0 >= options.holdMs) t.walking = true;
    },
    up(id) {
      const t = touches.get(id);
      if (!t) return;
      const held = clock - t.t0;
      if (!t.drifted && !t.walking && held < options.holdMs) {
        // A clean tap: second nearby tap selects.
        if (
          lastTap
          && clock - lastTap.t <= options.doubleTapMs
          && Math.hypot(t.x - lastTap.x, t.y - lastTap.y) <= options.tapSlop * 2
        ) {
          interact = true;
          tapped.add('accept');
          lastTap = null;
        } else {
          lastTap = { t: clock, x: t.x, y: t.y };
        }
      } else if (t.drifted && !t.walking && held < options.holdMs) {
        // A short swipe on top-down faces that way once (chase / first person already looked while dragging).
        const dx = t.x - t.startX;
        const dy = t.y - t.startY;
        const m = Math.hypot(dx, dy);
        if (m >= options.tapSlop) {
          flick = { axisX: dx / m, axisY: dy / m };
        }
      }
      touches.delete(id);
    },
    tapToggle() { toggle = true; },
    pressUi(action) { down.add(action); tapped.add(action); },
    releaseUi(action) { down.delete(action); },
    readUi(dt) {
      this.advance(dt);
      const stick = touchIntent([...touches.values()], 'topdown', options);
      leaning = stickDirections(stick.axisX, stick.axisY, leaning);
      const level                            = { ...NO_UI, ...leaning };
      for (const a of UI_ACTIONS) if (down.has(a) || tapped.has(a)) level[a] = true;
      tapped.clear();
      return pulses.step(level, dt);
    },
    read(view) {
      armWalkers();
      let intent = touchIntent([...touches.values()], view, options);
      if (!walksOnGround(view) && flick && !intent.axisX && !intent.axisY) {
        intent = { ...intent, axisX: flick.axisX, axisY: flick.axisY };
      }
      flick = null;
      for (const t of touches.values()) {
        t.prevX = t.x;
        t.prevY = t.y;
      }
      const out         = {
        ...intent,
        toggleView: toggle,
        interact: interact || intent.interact,
      };
      toggle = false;
      interact = false;
      return out;
    },
  };
}

                                
                               
                                                                     
                             
                                                                                                                            
               
                  
 

function node                                       (tag   , className        )                           {
  const e = document.createElement(tag);
  e.className = className;
  return e;
}

/**
 * Listen for touch pointers on `surface` and draw the controls inside `mount` (which should
 * be positioned). The controls stay hidden until a touch has been seen, so desktop users
 * never meet them.
 */
export function createTouchControls(surface             , mount             , options               = TOUCH_DEFAULTS)                {
  const state = createTouchState(options);
  const overlay = node('div', 'touch-controls');
  overlay.hidden = true;
  const ring = node('div', 'touch-ring');
  const knob = node('div', 'touch-knob');
  ring.hidden = true;
  knob.hidden = true;
  const button = node('button', 'touch-switch');
  button.type = 'button';
  button.textContent = 'Switch view';
  overlay.append(ring, knob, button);
  // The interface buttons are styled here, so the page's stylesheet needs no change.
  const uiButtons = TOUCH_UI_BUTTONS.map(({ action, label }, i) => {
    const b = node('button', `touch-ui touch-${action}`);
    b.type = 'button';
    b.textContent = label;
    b.style.cssText = `position:absolute;right:24px;bottom:${96 + i * 72}px;min-width:56px;min-height:56px;padding:8px 14px;border-radius:28px;pointer-events:auto;touch-action:none;`;
    overlay.append(b);
    return { action, b };
  });
  mount.append(overlay);

  const local = (e              ) => {
    const r = surface.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top, width: r.width };
  };
  const place = (e             , x        , y        , size        ) => {
    const o = overlay.getBoundingClientRect();
    const s = surface.getBoundingClientRect();
    e.style.left = `${s.left - o.left + x - size / 2}px`;
    e.style.top = `${s.top - o.top + y - size / 2}px`;
    e.style.width = e.style.height = `${size}px`;
  };
  const redraw = () => {
    const walker = state.touches.find(t => t.walking);
    ring.hidden = knob.hidden = !walker;
    if (!walker) return;
    const dx = walker.x - walker.startX;
    const dy = walker.y - walker.startY;
    const m = Math.hypot(dx, dy);
    const k = m > options.radius ? options.radius / m : 1;
    place(ring, walker.startX, walker.startY, options.radius * 2);
    place(knob, walker.startX + dx * k, walker.startY + dy * k, options.radius * 0.8);
  };
  const onDown = (e              ) => {
    if (e.pointerType !== 'touch') return;
    overlay.hidden = false;
    const p = local(e);
    state.down(e.pointerId, p.x, p.y, p.width);
    redraw();
  };
  const onMove = (e              ) => {
    if (e.pointerType !== 'touch') return;
    const p = local(e);
    state.move(e.pointerId, p.x, p.y);
    redraw();
  };
  const onEnd = (e              ) => {
    if (e.pointerType !== 'touch') return;
    state.up(e.pointerId);
    redraw();
  };
  // A button that can be seen answers whatever presses it: a finger, a pen, or a mouse on a touch-screen laptop.
  const onButton = (e              ) => {
    e.preventDefault();
    state.tapToggle();
  };
  const uiDown = (action          ) => (e              ) => {
    e.preventDefault();
    state.pressUi(action);
  };
  const uiUp = (action          ) => (_e              ) => {
    state.releaseUi(action);
  };
  const uiHandlers = uiButtons.map(({ action, b }) => ({ b, down: uiDown(action), up: uiUp(action) }));
  for (const h of uiHandlers) {
    h.b.addEventListener('pointerdown', h.down);
    h.b.addEventListener('pointerup', h.up);
    h.b.addEventListener('pointercancel', h.up);
  }
  surface.addEventListener('pointerdown', onDown);
  surface.addEventListener('pointermove', onMove);
  surface.addEventListener('pointerup', onEnd);
  surface.addEventListener('pointercancel', onEnd);
  button.addEventListener('pointerdown', onButton);
  return {
    read: view => state.read(view),
    readUi: dt => {
      const held = state.readUi(dt);
      redraw();
      return held;
    },
    show() { overlay.hidden = false; },
    dispose() {
      surface.removeEventListener('pointerdown', onDown);
      surface.removeEventListener('pointermove', onMove);
      surface.removeEventListener('pointerup', onEnd);
      surface.removeEventListener('pointercancel', onEnd);
      button.removeEventListener('pointerdown', onButton);
      for (const h of uiHandlers) {
        h.b.removeEventListener('pointerdown', h.down);
        h.b.removeEventListener('pointerup', h.up);
        h.b.removeEventListener('pointercancel', h.up);
      }
      overlay.remove();
    },
  };
}
