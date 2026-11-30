// Minimizable AI Navigator: welcomes, orients, states the grand arc, and proposes one next step.
// Pure story logic lives here so Node can test it. The player page draws the chip/panel.
// Soft Story: narration is catalog / voyage voice — not a physics proof.

                                   
                      
                         
                        
                           
                                                            
                                                                        
 

/** A rideshare-style place pin: clear label + where to go. */
                                 
                      
                         
                       
                        
                      
 

                                 
                             
                          
                                                     
                            
                                                                   
                           
                                                                                    
                           
                                                 
                            
                                
                                                 
                                                                                                               
                                                                                          
                                                                     
                                              
 

                           
                                                                                        
                                                                                                 
                                                      
                                                          

                                     
                       
                                 
                         
                               
                                                             
                                          
                               
 

                                   
                                      
                        
                        
                        
                       
                            
                                
                                
 

const matches = (when               , pack                    )          => {
  if ('all' in when && when.all) return when.all.every(w => matches(w, pack));
  if ('any' in when && when.any) return when.any.some(w => matches(w, pack));
  if ('default' in when && when.default) return true;
  if ('map' in when && when.map !== undefined) return pack.map === when.map;
  if ('task' in when && when.task) {
    const done = pack.tasksDone.has(when.task);
    return when.done === false ? !done : done;
  }
  if ('flag' in when && when.flag) {
    const raw = pack.flags[when.flag];
    const op = when.op ?? '==';
    const want = when.value;
    if (want === undefined) return Boolean(raw);
    if (typeof want === 'boolean') return Boolean(raw) === want;
    const n = typeof raw === 'number' ? raw : Number(raw);
    if (op === '>=') return n >= want;
    if (op === '<') return n < want;
    return n === want;
  }
  return false;
};

const chapterIndex = (story                , pack                    )         => {
  let idx = 0;
  for (let i = 0; i < story.chapters.length; i++) {
    const ch = story.chapters[i] ;
    const done = ch.doneWhen.task ? pack.tasksDone.has(ch.doneWhen.task)
      : ch.doneWhen.flag ? Boolean(pack.flags[ch.doneWhen.flag]) : false;
    if (done) idx = Math.min(i + 1, story.chapters.length - 1);
    else return i;
  }
  return idx;
};

const litCount = (story                , pack                    )         =>
  story.illuminatedWhen.filter(row => pack.tasksDone.has(row.task)).length;

const pickNext = (story                , pack                    )                                => {
  for (const row of story.nextSteps) {
    if (matches(row.when, pack)) return { next: row.next, why: row.why };
  }
  return { next: 'Keep exploring until the fog clears.', why: 'Discovery illuminates what you walk.' };
};

/** Format the place directory like a rideshare destination list. */
export function formatPlacesDirectory(story                , pack                    )         {
  const places = story.places ?? [];
  if (places.length === 0) {
    return [
      `YOU ARE HERE · ${pack.region ?? pack.map}`,
      `(No place directory shipped — follow HUD pin names and roadside signs.)`,
    ].join('\n');
  }
  const puerto = Boolean(pack.flags['puerto-reno']);
  const hereRaw = pack.region ?? '';
  const here =
    hereRaw === 'Reno' && puerto ? 'Puerto Reno' : hereRaw;
  const lines = [
    `YOU ARE HERE · ${here || pack.map}`,
    `District · ${story.chapters.find(c => c.map === pack.map)?.title ?? pack.map}`,
    '',
    'PLACES',
  ];
  for (const place of places) {
    const onMap = place.map === pack.map;
    const atPin =
      place.pin != null &&
      (place.pin === hereRaw || (place.id === 'reno' && hereRaw === 'Reno'));
    const mark = atPin ? '●' : onMap ? '○' : '·';
    const label =
      place.id === 'reno' && puerto ? 'Puerto Reno · Goldilocks Reno' : place.label;
    const go =
      place.id === 'reno' && puerto
        ? 'Goldilocks version of Reno · superhero self home'
        : place.go;
    lines.push(`${mark} ${label}`);
    lines.push(`  ${atPin ? '← you are here' : go}`);
  }
  return lines.join('\n');
}

/** Build the welcome or status message from story + live pack. */
export function navigatorMessage(story                , pack                    )                   {
  const lit = litCount(story, pack);
  const litTotal = Math.max(1, story.illuminatedWhen.length);
  const ci = chapterIndex(story, pack);
  const chapter = story.chapters[ci] ?? { id: 'start', title: 'Discovery', doneWhen: {} };
  const { next, why } = pickNext(story, pack);
  const missionRaw = (story.mission ?? '').trim();
  const missionBlock = missionRaw
    ? (missionRaw.startsWith('MISSION') ? missionRaw : `MISSION\n${missionRaw}`)
    : '';
  const where = [
    `WHERE YOU ARE`,
    `${pack.region ?? pack.map} · Chapter ${ci + 1} of ${story.chapters.length} — ${chapter.title}`,
    `Districts illuminated: ${lit} / ${litTotal}`,
    `Here: ${pack.stage} (${Math.round(pack.exploration * 100)}% known)`,
  ].join('\n');
  const arc = story.grandArc.trim().startsWith('GRAND') ? story.grandArc.trim() : `GRAND ARC\n${story.grandArc.trim()}`;
  const orientBlock = (story.orient ?? '').trim();
  const statusBody = [
    missionBlock,
    missionBlock ? '' : null,
    where,
    '',
    `NEXT STEP`,
    next,
    `Why: ${why}`,
    '',
    story.controlsHint,
  ].filter((line) => line !== null).join('\n');
  const welcomeBody = [
    missionBlock,
    missionBlock ? '' : null,
    story.welcome.trim(),
    '',
    orientBlock,
    orientBlock ? '' : null,
    arc,
    '',
    where,
    '',
    `NEXT STEP`,
    next,
    `Why: ${why}`,
    '',
    story.controlsHint,
  ].filter((line) => line !== null).join('\n');
  const missionLines = missionRaw
    .replace(/^MISSION\s*/i, '')
    .split('\n')
    .map((s) => s.trim())
    .filter(Boolean);
  const missionOneLiner = missionLines.find((s) => /WHO AM I|Who am I/i.test(s))
    ?? missionLines[0]
    ?? 'Who am I? Where am I? Why am I here?';
  const chip = `◈ ${missionOneLiner.includes('WHO') ? 'Who · Where · Why' : missionOneLiner}`;
  return {
    kind: pack.firstVisit ? 'welcome' : 'status',
    body: pack.firstVisit ? welcomeBody : statusBody,
    chip: chip.length > 72 ? `${chip.slice(0, 69)}…` : chip,
    next,
    lit,
    litTotal,
    chapterIndex: ci,
    chapterTitle: chapter.title,
  };
}

                              
                             
                                          
                                                        
                                             
                                                               
                                    
                 
                   
                  
 

const fallbackAsk = (story                , last                  , q        )         =>
  [
    `You asked: ${q.trim()}`,
    '',
    `I stay with the arc: ${story.grandArc}`,
    `Right now: ${last.chapterTitle} · illuminated ${last.lit}/${last.litTotal}.`,
    `Next step: ${last.next}`,
    '',
    'Walk the fog. Claim the treasure of a place. Illuminate what you discover.',
    '(Soft Story voice — voyage catalog, not a physics proof.)',
    '',
    'Tip: add a Groq key in Navigator settings for live AI answers.',
  ].join('\n');

/** Mount the minimizable Navigator on the player page. */
export function mountNavigator(host             , story                , storageKey        )              {
  const seenKey = `${storageKey}.welcomed`;
  let welcomed = false;
  try { welcomed = window.localStorage.getItem(seenKey) === '1'; } catch { /* ignore */ }

  const root = document.createElement('div');
  root.id = 'navigator';
  root.innerHTML = `
    <button type="button" class="nav-chip" aria-expanded="false" aria-controls="navigator-panel"></button>
    <div id="navigator-panel" class="nav-panel" hidden>
      <header>
        <strong>${story.title ?? 'Navigator'}</strong>
        <button type="button" class="nav-min" aria-label="Minimize">−</button>
      </header>
      <pre class="nav-body"></pre>
      <div class="nav-actions">
        <button type="button" class="nav-refresh">Orient</button>
        <button type="button" class="nav-story" title="Welcome and grand arc">Story</button>
        <button type="button" class="nav-places" title="Place directory">Places</button>
        <button type="button" class="nav-ask" title="Ask the Guide">Ask…</button>
        <button type="button" class="nav-key" title="Groq BYOK">Key</button>
      </div>
    </div>
    <div class="nav-place-toast" hidden role="status" aria-live="polite"></div>`;
  host.appendChild(root);

  const chip = root.querySelector('.nav-chip')                     ;
  const panel = root.querySelector('.nav-panel')               ;
  const body = root.querySelector('.nav-body')               ;
  const minBtn = root.querySelector('.nav-min')                     ;
  const refreshBtn = root.querySelector('.nav-refresh')                     ;
  const storyBtn = root.querySelector('.nav-story')                     ;
  const placesBtn = root.querySelector('.nav-places')                     ;
  const askBtn = root.querySelector('.nav-ask')                     ;
  const keyBtn = root.querySelector('.nav-key')                     ;
  const toast = root.querySelector('.nav-place-toast')               ;

  let last                          = null;
  let lastPack                            = null;
  let open = false;
  let toastTimer = 0;
  let lastAnnounced = '';
  /** Holds Places / Story / Ask / Key text until Orient returns to live status. */
  let holdView                                                = 'status';

  const render = (msg                  , forceOpen          ) => {
    last = msg;
    chip.textContent = msg.chip;
    if (holdView === 'status') body.textContent = msg.body;
    if (forceOpen) {
      open = true;
      panel.hidden = false;
      chip.setAttribute('aria-expanded', 'true');
    }
  };

  const expand = () => {
    open = true;
    panel.hidden = false;
    chip.setAttribute('aria-expanded', 'true');
    if (last?.kind === 'welcome' && !welcomed) {
      welcomed = true;
      try { window.localStorage.setItem(seenKey, '1'); } catch { /* ignore */ }
    }
  };
  const minimize = () => {
    open = false;
    panel.hidden = true;
    chip.setAttribute('aria-expanded', 'false');
  };

  chip.addEventListener('click', () => (open ? minimize() : expand()));
  minBtn.addEventListener('click', minimize);
  const showPlaces = (pack                    ) => {
    lastPack = pack;
    holdView = 'places';
    body.textContent = [
      formatPlacesDirectory(story, pack),
      '',
      'NEXT STEP',
      last?.next ?? pickNext(story, pack).next,
      '',
      story.controlsHint,
    ].join('\n');
    expand();
  };
  const showStory = (pack                    ) => {
    lastPack = pack;
    holdView = 'story';
    const msg = navigatorMessage(story, { ...pack, firstVisit: true });
    body.textContent = msg.body;
    expand();
  };
  const announcePlace = (name        ) => {
    const trimmed = name.trim();
    if (!trimmed || trimmed === lastAnnounced) return;
    lastAnnounced = trimmed;
    const puerto = Boolean(lastPack?.flags['puerto-reno']);
    const shown =
      trimmed === 'Reno' && puerto ? 'Puerto Reno · Goldilocks Reno' : trimmed;
    const match = story.places?.find(
      p => p.pin === trimmed || p.label.includes(trimmed) || (p.id === 'reno' && trimmed === 'Reno'),
    );
    toast.hidden = false;
    toast.textContent = match
      ? `Arriving · ${match.id === 'reno' && puerto ? 'Puerto Reno · Goldilocks Reno' : match.label}`
      : `Arriving · ${shown}`;
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => { toast.hidden = true; }, 2200);
  };
  refreshBtn.addEventListener('click', () => {
    if (!lastPack) return;
    holdView = 'status';
    const mission = (story.mission ?? '').trim();
    const missionBlock = mission
      ? (mission.startsWith('MISSION') ? mission : `MISSION\n${mission}`)
      : '';
    const orient = (story.orient ?? '').trim();
    const where = [
      `WHERE YOU ARE`,
      `${lastPack.region ?? lastPack.map}`,
      `Here: ${lastPack.stage} (${Math.round(lastPack.exploration * 100)}% known)`,
    ].join('\n');
    const { next, why } = pickNext(story, lastPack);
    body.textContent = [
      missionBlock,
      missionBlock ? '' : null,
      orient || story.welcome.trim(),
      '',
      where,
      '',
      'NEXT STEP',
      next,
      `Why: ${why}`,
      '',
      story.controlsHint,
    ].filter((line) => line !== null).join('\n');
    expand();
  });
  storyBtn.addEventListener('click', () => {
    if (!lastPack) return;
    showStory(lastPack);
  });
  placesBtn.addEventListener('click', () => {
    if (!lastPack) return;
    showPlaces(lastPack);
  });
  keyBtn.addEventListener('click', () => {
    const current = readGroqKey();
    const next = window.prompt(
      'Groq API key for live Navigator (stored only in this browser). Leave blank to clear.',
      current ?? '',
    );
    if (next === null) return;
    holdView = 'key';
    writeGroqKey(next.trim() ? next : null);
    body.textContent = next.trim()
      ? 'Groq key saved in this browser. Ask me anything about the voyage.'
      : 'Groq key cleared. I will answer from the voyage script only.';
    expand();
  });
  askBtn.addEventListener('click', () => {
    const q = window.prompt('Ask the Navigator');
    if (!q || !last || !lastPack) return;
    holdView = 'ask';
    expand();
    const key = readGroqKey();
    if (!key) {
      body.textContent = fallbackAsk(story, last, q);
      return;
    }
    body.textContent = 'Listening…';
    void askNavigatorGroq(story, lastPack, last, q, key)
      .then(answer => { body.textContent = answer; })
      .catch(err => {
        body.textContent = `${err instanceof Error ? err.message : String(err)}\n\n${fallbackAsk(story, last , q)}`;
      });
  });

  return {
    root,
    refresh(pack) {
      const prevRegion = lastPack?.region ?? null;
      lastPack = pack;
      const firstVisit = !welcomed;
      const msg = navigatorMessage(story, { ...pack, firstVisit });
      const shouldOpen = firstVisit || (last !== null && (msg.lit > last.lit || msg.chapterIndex > last.chapterIndex));
      if (firstVisit) holdView = 'status';
      render(msg, shouldOpen && firstVisit);
      if (shouldOpen && !firstVisit && !open) {
        chip.classList.add('nav-pulse');
        window.setTimeout(() => chip.classList.remove('nav-pulse'), 1200);
      }
      if (firstVisit) expand();
      else chip.textContent = msg.chip;
      if (!firstVisit && holdView === 'status') body.textContent = msg.body;
      last = msg;
      if (pack.region && prevRegion && pack.region !== prevRegion) announcePlace(pack.region);
      else if (pack.region && !prevRegion && !firstVisit) announcePlace(pack.region);
    },
    showPlaces,
    announcePlace,
    expand,
    minimize,
    destroy() { root.remove(); },
  };
}

/** Read an optional navigator story from a project object. */
export function storyFromProject(project         )                        {
  if (!project || typeof project !== 'object') return null;
  const nav = (project                           ).navigator;
  if (!nav || typeof nav !== 'object') return null;
  const n = nav                  ;
  if (!n.welcome || !n.grandArc || !Array.isArray(n.chapters) || !Array.isArray(n.nextSteps)) return null;
  if (n.enabled === false) return null;
  return n;
}

/** Browser storage key for an optional Groq API key (BYOK — never commit). */
export const NAVIGATOR_GROQ_KEY = 'frontier-navigator.groq.v1';

const GROQ_URL = 'https://api.groq.com/openai/v1/chat/completions';
const GROQ_MODEL = 'qwen/qwen3.8-27b';

export function readGroqKey()                {
  try {
    const k = window.localStorage.getItem(NAVIGATOR_GROQ_KEY);
    return k && k.trim() ? k.trim() : null;
  } catch {
    return null;
  }
}

export function writeGroqKey(key               )       {
  try {
    if (!key) window.localStorage.removeItem(NAVIGATOR_GROQ_KEY);
    else window.localStorage.setItem(NAVIGATOR_GROQ_KEY, key.trim());
  } catch {
    /* ignore */
  }
}

/** System prompt for live Groq narration — Soft Story honesty locked. */
export function navigatorSystemPrompt(story                , pack                    , base                  )         {
  return [
    'You are the Navigator AI aboard a FractiAI / SS Vibelandia discovery voyage.',
    'Roles: help the player learn, orient, and narrate. Propose one clear next step.',
    `Grand arc: ${story.grandArc}`,
    'Ending is illumination of discovered land (fog→colour). Never invent a Source Bell win condition.',
    'Soft Story / catalog narrative only — do not claim Holographic Goldilocks Superintelligence is proven physics.',
    `Mission (say this first): ${story.mission ?? 'Who am I? Where am I? Why am I here? Discover fractal holographic Goldilocks Superintelligence awareness by walking fog into colour.'}`,
    'When asked the mission, lead with Who / Where / Why. This is an awareness discovery game, not a slogan fetch quest.',
    `Grand arc (always available): ${story.grandArc.replace(/\s+/g, ' ').slice(0, 480)}`,
    story.orient ? `Orient: ${story.orient.replace(/\s+/g, ' ').slice(0, 360)}` : '',
    'Controls: phone swipe look / hold walk / double-tap select; keys arrows look, Ctrl+arrows move, F talk.',
    `Live state: map=${pack.map}; region=${pack.region ?? 'unknown'}; stage=${pack.stage}; exploration=${pack.exploration.toFixed(2)}; illuminated=${base.lit}/${base.litTotal}; chapter=${base.chapterTitle}; suggestedNext=${base.next}`,
    story.places?.length
      ? `Place pins: ${story.places.map(p => `${p.label} (${p.map})`).join('; ')}`
      : 'Use HUD region names and roadside YOU ARE HERE signs as place pins.',
    'Keep answers under 120 words. Welcome, orient, and name the grand arc when asked. Stay in-world. If unsure, point to the suggested next step.',
  ].filter(Boolean).join('\n');
}

/** Ask Groq when a BYOK key is present; throws a sentence on failure. */
export async function askNavigatorGroq(
  story                ,
  pack                    ,
  base                  ,
  question        ,
  key        ,
)                  {
  const response = await fetch(GROQ_URL, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${key}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: GROQ_MODEL,
      temperature: 0.6,
      max_tokens: 280,
      messages: [
        { role: 'system', content: navigatorSystemPrompt(story, pack, base) },
        { role: 'user', content: question.trim() },
      ],
    }),
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Navigator could not reach Groq (HTTP ${response.status}): ${text.slice(0, 180)}`);
  }
  const data = (await response.json())                                                      ;
  const content = data.choices?.[0]?.message?.content?.trim();
  if (!content) throw new Error('Navigator received an empty answer from Groq.');
  return content;
}
