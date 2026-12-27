# Interactive components

[Specification](../SPECIFICATION.md) · [Interactive example](../examples/interactive.htmlppt) · [Hybrid action vector](../validation/valid/hybrid.json)

## Stored fields

A component is an element with `type` set to `component` and a self-contained `html` string of up to 16,000,000 characters. Its markup may include SVG, Canvas, WebGL or inline scripts. Preserve the common element geometry, even if only a poster can be shown.

| Optional member | Meaning |
|---|---|
| `parameters` | Up to 128 keys of at most 80 characters. Values are booleans, numbers within ±10¹² or strings up to 8192 characters. |
| `actions` | Up to 128 distinct, nonempty strings of at most 80 characters |
| `entryAction` | A declared action sent once after an automatic instance loads |
| `playbackMode` | Routing of timeline actions and direct input, defined below |
| `localPlayback` | Controls for automatic and step-driven scenes |
| `rememberState` | Boolean, default false, allowing explicit temporary state during a presentation |
| `poster` | Digest of a preview image |
| `dependencies` | Nonempty [ordered library locks](offline-libraries.md) in generation 2 |

## Routing input and actions

| Mode | Interaction and timeline |
|---|---|
| absent | Preserve legacy handling of both direct input and timeline actions. |
| `auto` | Run on load. Permit the entry action and skip timeline control actions for this component. Normal slide clicks pass through. |
| `step` | Use the slide timeline to advance the scene. Rebuild the instance when going back across a stage and replay the necessary actions. |
| `interactive` | Direct manipulation owns the instance. Ignore preset control actions and retain the instance on backward steps within the slide. |
| `hybrid` | Follow the timeline until deliberate input or an explicit takeover. Ignore subsequent preset actions for this instance. Hover and navigation keys do not take control. |

Skip only `effect: "component"` actions for the affected target. A sibling animation in the same click group still runs. Retain all stored steps when changing modes. See [timing](motion.md).

## Reference browser interface

Keye uses a sandboxed frame with `allow-scripts` and an opaque origin. A restrictive content policy blocks network connections. A host should isolate untrusted content and validate the current frame and slide before accepting events. Keep a passive preview when code execution is unavailable.

Initial values are available as `window.studioParams` and `window.studioPlaybackMode`. The host sends an action to the component window with `postMessage` and a payload such as `{"type":"studio-action","action":"start"}`. A message handler must verify `event.source === parent` and the declared action. The Keye bridge also dispatches a local `studio-action` custom event whose `detail` is the action name. Use one handler to avoid double execution.

```js
const price = window.studioParams.unitPrice
window.addEventListener("studio-action", event => {
  if (event.detail === "reset") resetView(price)
})
```

- `studioTakeControl()` lets a hybrid scene signal intentional input. For an introduction, `studioIntro(t => draw(t))` receives elapsed seconds. Returning `false` ends it. Check `studioIntroSignal.aborted` in custom scheduling code. Input, restoration or a first hybrid preset can stop the introduction. A control marked `data-studio-transport` can change timing without taking control.
- In `auto` and `step`, `localPlayback` offers `pause`, `replay`, `basic` for both or `full` with 0.5×, 1×, 1.5× and 2×. Drive rendering with `studioClock.now()` in seconds or mark CSS animations with `data-studio-motion`. Listen for `studio-playback` and `event.detail.reset` to clear accumulated paths. Ordinary timers run independently. Replaying the current stage does not resend a timeline step.
- On leaving a slide, release its instances. With `rememberState` enabled, interactive or hybrid components can call `studioSaveState(value)` and read `studioInitialState` when re-entering. The reference budget is 16384 UTF-16 code units of serialized JSON per component. Passing `null` clears the value. This state lasts for the current show only. It is never an extra field to write back to the document.
