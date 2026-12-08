/** EdgeZ SDK ABI v1. The source is re-evaluated in a fresh JS context for
 * every callback. Synchronous handlers only; use volatile state for session data.
 * API calls queue operations; host rechecks grants and reports dispatch status.
 * There is no filesystem, network, Android reflection, module loader or eval
 * outside the isolated QuickJS interpreter. */
type Scalar = string | boolean | number;
type OverlayIcon = "wifi" | "cellular" | "vpn" | "battery" | "charging" | "silent" | "vibrate" | "ethernet" | "bluetooth";
type CanvasMark =
  | { kind: "rect"; x: number; y: number; right: number; bottom: number; color: string }
  | { kind: "circle"; x: number; y: number; radius: number; stroke: number; color: string }
  | { kind: "line"; x: number; y: number; right: number; bottom: number; stroke: number; color: string };
type SearchEntry = {key:string;label:string;detail:string;aliases:readonly string[];args:Record<string,Scalar>};
type Fields = Record<string, { type: "text" | "boolean" | "integer" | "number"; required: boolean }>;
type SystemTopic = "device" | "time" | "display" | "power" | "audio" | "resources" | "network" |
  "input" | "foreground" | "apps" | "sensors" | "sensor-readings" | "health";
interface SystemReading {
  readonly status: "available" | "partial" | "unavailable" | "permission_required";
  readonly timestampMs: number;
  readonly values: Readonly<Partial<Record<string, Scalar>>>;
  readonly records: ReadonlyArray<Readonly<Partial<Record<string, Scalar>>>>;
  readonly count: number;
  readonly offset: number;
  readonly truncated: boolean;
}
interface KdlConfigNode {
  readonly name: string;
  readonly args: readonly (Scalar | null)[];
  readonly props: Readonly<Record<string, Scalar | null>>;
  readonly children: readonly KdlConfigNode[];
}
interface EdgezRequest {
  readonly approvedOptionalCommands?: readonly string[];
  readonly config: readonly KdlConfigNode[];
  readonly version: 1;
  readonly phase: "activate" | "command" | "event" | "deactivate" | "validate" | "search";
  readonly name: string;
  readonly args: Readonly<Partial<Record<string, Scalar>>>;
  readonly storage: Readonly<Partial<Record<string, string>>>;
  /** Advisory snapshot only. Host rechecks owner/caller grants at commit. */
  readonly storageWritable?: boolean;
  /** Owner-only snapshot of a live host session. Absent on older hosts; not authority to start. */
  readonly sessionActive?: boolean;
  /** Monotonic time since this worker's host instance was created; not wall time. */
  readonly elapsedMs?: number;
  readonly state: Readonly<Partial<Record<string, string>>>;
  readonly system: Readonly<Partial<Record<SystemTopic | "home-recents", SystemReading>>>;
}
interface EdgezHandlers {
  /** Optional pure validation. Return true to accept; false/throw rejects. No operations or live data. */
  validate?(request: EdgezRequest): boolean;
  activate?(request: EdgezRequest): undefined;
  command?(request: EdgezRequest): undefined;
  event?(request: EdgezRequest): undefined;
  /** Query-time, read-only callback with own config and args.query only. */
  search?(request: EdgezRequest): undefined;
  /** Reserved: privileged resources always cleaned by host; no guaranteed callback on kill. */
  deactivate?(request: EdgezRequest): undefined;
}
declare const edgez: {
  readonly version: 1;
  /** Absent on older hosts; feature flags never imply permission. */
  readonly features?: Readonly<{mergedSpotlight?:boolean;privateCatalog?:boolean;compactHudStyle?:boolean;inlineOverlayIcons?:boolean;catalogChain?:boolean;presentationBefore?:boolean;presentationGroups?:boolean;homeAppAppearance?:boolean;alphabetGroups?:boolean;alphabetVisual?:boolean;liveNotificationCatalog?:boolean;inlineSliders?:boolean;fullscreenCards?:boolean;recentAppAlphabet?:boolean;compactListActions?:boolean;alphabetWindow?:boolean;documentCatalog?:boolean;providerSearchEntries?:boolean;cardTripleDismiss?:boolean;queryProviders?:boolean;documentPages?:boolean;providerDirectory?:boolean;panelSeed?:boolean;homeRecents?:boolean;mergedDocuments?:boolean;recentInstallCatalog?:boolean;screenConsent?:boolean;filteredNotifications?:boolean;presentationWheel?:boolean;documentRoots?:boolean}>;
  define(handlers: EdgezHandlers): void;
  commands: {
    register(name: string, label: string, fields?: Fields, searchEntries?: ReadonlyArray<SearchEntry>, dynamicSearch?:boolean): void;
    invoke(id: string, args?: Record<string, Scalar>): void;
    invokePublished(id:string,args:Record<string,Scalar>,key:string,revision:string):void;
    /** Experimental: only while handling an owned input gesture; broker rechecks target grant. */
    begin(handle:string,id:string,args?:Record<string,Scalar>):void;
    update(handle:string,kind:"delta"|"fraction",value:number):void;
    finish(handle:string):void;
    cancel(handle:string):void;
  };
  search: { results(entries:ReadonlyArray<SearchEntry>):void };
  events: { subscribe(topic: "kernel.viewport" | `kernel.system.${SystemTopic}`): void };
  system: { page(topic: "apps" | "input" | "sensors" | "sensor-readings", offset?: number, limit?: number): void };
  storage: { put(key: string, value: string): void; remove(key: string): void };
  /** Activation-local RAM only; 64 keys, 2,048 characters/value, 8 KiB encoded. */
  state: { put(key: string, value: string): void; remove(key: string): void };
  /** Explicit sdk.timers grant; one-shot 16..60000 ms, 16 handles, kernel.timer event. */
  timers: { set(id:string,delayMs:number):void; cancel(id:string):void };
  /** Requires sdk.input.keys. Activation-only, exclusive selected physical volume keys.
   * Host-only kernel.input.key carries key, phase (down/up), uptimeMs.
   * No keyboard observation, repeat delivery or lock-screen interception. */
  keys: {capture(keys:ReadonlyArray<"VOLUME_UP"|"VOLUME_DOWN">):void};
  /** Requires sdk.input.capture and sdk.overlay. Edge-only, basis points 0..10000;
   * event kernel.input.touch carries region, phase, gesture, x/y/rawX/rawY and uptimeMs.
   * Separate sdk.input.multitouch grant for 2–5 owned pointers, centroid, fingers and pointers phase.
   * modifiers: touch-sampled Shift=1, Ctrl=2, Alt=4, Super=8. buttons: owner-held sdk.input.keys mask, volume up=1/down=2.
   * END follows complete release. Unlocked only. CANCEL may only update volatile state. */
  input: { create(id:string,x:number,y:number,width:number,height:number,maxPointers?:number):void;
    replace(regions:ReadonlyArray<{id:string;x:number;y:number;width:number;height:number;maxPointers?:number}>):void;
    dispose(id:string):void };
  /** Requires sdk.display.magnification. Explicit command or host presentation
   * action only. Exclusive, 1.1..4x, 30s; no-op if the resource is unavailable.
   * Android user-controlled magnification is never deliberately taken over. */
  display: {magnify(scale:number):void;magnifyOff():void;
    /** sdk.display.output: command or presentation action only; normalized
     * hardware 1/255..1, opacity 0..0.75, integer RGB 0..0xffffff.
     * Exclusive, Android permission required, restored only if still owned. */
    output(hardware:number,opacity:number,rgb:number):void;outputOff():void;};
  /** Requires sdk.screen.effects. Offer a validated built-in effect stack
   * for an explicitly user-opened MediaProjection session. Empty stops the
   * owner session. No screen pixels, consent token, or direct capture start. */
  screen: {
    effects(stages:ReadonlyArray<{id:string;uniforms:Record<string,number[]>}>):void;
    /** Only an explicit presentation action with close may request Android
     * consent. No background requests or direct capture. */
    requestConsent(mode:"window"|"display"):void;
    /** Command-only, existing consented live session only. Animate one scalar
     * from a temporary value to its configured value, restore all fixed
     * uniforms at completion; duration 16..5000ms. No-op without live session. */
    pulse(effect:string,uniform:string,from:number,fixed:Record<string,number[]>,duration:number):void;
  };
  /** Requires sdk.feedback.haptic and recent host input. One bounded pulse,
   * optional no-op without the grant or if rate limited. */
  feedback: {pulse():void};
  /** Activation-only claims. Modified physical chords (Ctrl/Alt/Super)
   * or non-text function/media keys, 1–4 steps, max 64 rules.
   * Events carry only stream, step, phase, matches JSON and uptimeMs. */
  shortcuts: {capture(claims:ReadonlyArray<{id:string;path:ReadonlyArray<{key:string;mods:number}>;context:string;command:string;args:Record<string,string|number|boolean>}>):void};
  /** Activation-only opt-in for the host-owned arm-path command; maximum 1–4 strokes, default 1. */
  path: {enable(maximum?:number):void};
  /** Requires sdk.ui.presentation. Only in host-origin kernel.presentation.open/action
   * events, one render or close per callback; action ID in request.args.action.
   * Optional sdk.ui.panel supports an explicit compact cross-app panel; no screen capture. */
  presentation: {
    /** Activation-only empty live editor; visible while the first callback loads. */
    seed(title:string,id:string,label:string,maxLength:number):void;
    render(title:string,body:string,marks?:CanvasMark[],actions?:ReadonlyArray<{id:string;label:string;detail?:string;group?:string;card?:boolean;hold?:string;state?:"on"|"off"|"unknown"|"action"|"unavailable";icon?:string;appPackage?:string;slider?:number;dismiss?:string;compact?:boolean;tripleDismiss?:boolean;preview?:ReadonlyArray<{id:string;uniforms:Record<string,number[]>}>}>,input?:{id:string;label:string;value:string;maxLength:number;live?:boolean;alphabet?:"left"|"right"|"both";alphabetGroups?:number[];alphabetVisual?:"left"|"right"|"both"|"none";alphabetWindow?:boolean;slider?:boolean},layout?:"standard"|"list"|"cards"|"tiles"|"wheel",placement?:"center"|"top"|"bottom"|"left"|"right"|"fullscreen",more?:boolean,before?:boolean,background?:"black"|"dim"|"charcoal"):void;
    refresh():void;
    /** App search supports offset 0..2048. Advance by returned records.length.
     * commandOffset 0..256 pages separately approved commands; use the
     * commandsNext and commandsTotal values in the catalog callback. Checked
     * targets also report commandsAvailable, commandsGroups and
     * commandsGroupsOmitted in that callback. */
    catalog(query:string,apps?:boolean,commands?:boolean,options?:{prefix?:boolean;offset?:number;commandOffset?:number;notifications?:boolean;notificationFilter?:{mode:"include"|"exclude";rules:ReadonlyArray<{include:boolean;text:string;package?:string}>};contacts?:boolean;shortcuts?:boolean;lean?:boolean;live?:boolean;recentDays?:number;recentOnly?:boolean;alphabetWindow?:boolean;excludePackages?:string[];documents?:boolean;documentText?:boolean;documentRoots?:boolean;providerResults?:boolean;dynamicProvider?:string;documentPage?:"next"|"previous";providerDirectory?:boolean;limit?:number;checks?:string[]}):void;
    close():void;
  };
  /** Explicit user-started, owner-scoped session; max four hours. Separate
   * sdk.ui.session, sdk.audio.visualization or sdk.audio.microphone grant; audio requires Android consent. Audio durationSec 0 means no deadline.
   * Modal events kernel.session.action (action) and kernel.session.swipe
   * (zone,direction,uptimeMs). Back, host emergency exit, timeout and lock
   * cannot be intercepted. No microphone or PCM access. */
  session: {open(spec:
    | {kind:"modal";title:string;durationSec:number;actions:ReadonlyArray<{id:string;label:string;appPackage?:string}>;background:"black"|"waves";layout?:"grid"|"dial";accessSec?:number}
    | AudioSessionSpec | CameraSessionSpec | FrozenScreenSpec):void;close():void;configureAudio(spec:AudioSessionSpec,autoStart:boolean):void;toggleAudio():void};
  /** Requires sdk.graphics and sdk.overlay. 0..1 coordinates, #AARRGGBB colors, max 64 marks. */
  canvas: {
    create(id: string, x: number, y: number, width: number, height: number, marks: CanvasMark[]): void;
    update(id: string, marks: CanvasMark[]): void;
    /** API33+: apply original built-in recipes to opaque own Canvas content. */
    effects(id: string, stages: { id: string; uniforms: Record<string, number[]> }[]): void;
    /** Animate one scalar uniform natively, duration 1..60000 ms. */
    animate(id: string, effect: string, uniform: string, to: number, duration: number): void;
    dispose(id: string): void;
  };
  overlays: {
    /** Labelled touch-through HUD; percentage geometry, max 25% area, 4 per owner. */
    /** icons correspond in order to U+FFFC placeholders in text, at most 16. */
    create(id: string, text: string, x: number, y: number, width: number, height: number, compact?:boolean, icons?:readonly OverlayIcon[], hudStyle?:Readonly<{textSp:number;rows:number;align:"left"|"right";gradient:number}>): void;
    update(id: string, text: string, icons?:readonly OverlayIcon[]): void;
    dispose(id: string): void;
  };
};

// sdk.input.path: explicit host command <owner>.arm-path. On kernel.input.path,
// args contain width, height, density, rotation, fingers, points (JSON tuple
// array [xBasisPoints, yBasisPoints, elapsedMs]) and strokes (JSON array of
// {fingers, modifiers, points}; 128 points total). Legacy fields describe
// the first stroke. The window is already closed.
// No direct ambient capture API; only approved commands and volatile state.

type AudioSessionSpec = {kind:"audio";title:string;durationSec:number;position:"short-edges"|"top-left"|"top-right"|"bottom-left"|"bottom-right";color:"orange"|"white"|"violet"|"cyan";bands:number;style:"bars"|"mirror"|"line";source?:"playback"|"microphone"|"both";intensity?:number;adaptive?:boolean;minHz?:number;maxHz?:number;frequencyOrder?:"normal"|"reversed"|"center-bass"|"center-treble";gapDp?:number;roundedCorners?:boolean;depthPercent?:number;twoColors?:boolean;micColor?:"orange"|"white"|"violet"|"cyan";barHeight?:number;portraitEdges?:"both"|"top"|"bottom";landscapeEdges?:"both"|"left"|"right"};

 type CameraSessionSpec={kind:"camera";title:string;durationSec:number;sizeDp:number;position:"top-left"|"top-right"|"bottom-left"|"bottom-right";facing:"front"|"back";save?:boolean;plans:ReadonlyArray<ReadonlyArray<{id:string;uniforms:Record<string,number[]>}>>};

type FrozenScreenSpec={kind:"frozen-screen";title:string;durationSec:number;scale:number;plans:ReadonlyArray<ReadonlyArray<{id:string;uniforms:Record<string,number[]>}>>};
