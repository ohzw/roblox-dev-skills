---
name: roblox-ui-mastery
description: >
  Advanced Roblox UI engineering with React-Lua. Use when creating, modifying,
  or debugging any React-Lua UI component for Roblox games.

  Triggers: React-Lua, Roact, UI component, createElement, useState, useEffect,
  useSpring, Binding, animation, tween, spring, modal, panel, selector, tooltip,
  dropdown, tab, toast, notification, cooldown display, health bar, leaderboard,
  inventory UI, shop UI, HUD, overlay, popup, fade, slide, bounce, glow effect,
  shadow effect, gradient, responsive layout, mobile UI, gamepad UI,
  DesignSystem, tokens, theme, UI performance, memo, virtual scroll,
  Context API, useReducer, custom hook, BillboardGui, SurfaceGui, ViewportFrame,
  EditableImage, UIListLayout, UIGridLayout, UIFlexItem, UIDragDetector, Path2D,
  RichText, ScreenGui, CanvasGroup, UIStroke, UIGradient, UICorner.

  Tech stack: jsdotlua/react, ReactRoblox, react-spring (chriscerie/react-spring),
  Luau --!strict, Rojo, Wally.
metadata:
  internal: true
---

# Roblox UI Mastery Skill

Production-quality Roblox UI component engineering with React-Lua.

---

## Core Rules

1. **`--!strict` required** — Include at the top of every file. Annotate function parameters and return types. Define props with `export type`.
2. **Binding = animation, State = logic** — Use `Binding` for per-frame visual values (no re-renders), and `State` for values that affect structure or logic.
3. **Use DesignSystem tokens** — Never hardcode colors, spacing, font sizes, or corner radii.
4. **Size everything with ResponsiveUI** — No raw pixel values. Route dimensions through `scaleValue()` / `scaleUDim2()`.
5. **Always clean up `useEffect`** — Disconnect connections, cancel tweens, and clean up spawned tasks in the return function.
6. **Wrap list items with `React.memo`** — Always memoize components rendered inside loops.
7. **Wrap event handlers with `useCallback`** — Use `useCallback` for callbacks passed to memoized children.
8. **Check platform limits before implementing** — Read `docs/roblox-ui-limitations.md` before starting.

---

## Binding vs State Decision

```
Does the value change >= 1 time per second?
├── YES → Purely visual (position / size / transparency)?
│   ├── YES → Binding + Heartbeat/Tween
│   └── NO  → State (consider throttling)
└── NO  → State
```

---

## Reference Docs

**Read** the relevant doc before implementing. Do not guess.

| Doc | When to Read |
|-----|--------------|
| `docs/react-lua-animation.md` | Animations and transitions |
| `docs/react-lua-state-management.md` | State with > 2 fields, shared state |
| `docs/react-lua-custom-hooks.md` | Reusable logic, Roblox signal integration |
| `docs/react-lua-component-patterns.md` | Compound components, Portals, Render Props |
| `docs/react-lua-performance.md` | Lists > 20 items, frequent updates, frame jank |
| `docs/roblox-ui-limitations.md` | **Always skim before starting new UI work** |
| `docs/roblox-ui-libraries.md` | Evaluating libraries or adding dependencies |
| `docs/roblox-ui-responsive.md` | Multi-device UI, sizing, and positioning |

`docs/` is located in the same directory as this `SKILL.md`.

---

## Platform Constraints (Quick Reference)

```
NATIVE (use directly)
  UIListLayout Flex, UIDragDetector, EditableImage, Path2D,
  Custom fonts, RichText, Touch gestures, ViewportFrame

WORKAROUND (see docs)
  Drop shadow → offset dark Frame
  Glow → UIStroke + enlarged semi-transparent Frame
  Radial gradient → EditableImage
  Virtual scrolling → manual Visible toggling

IMPOSSIBLE (do not attempt)
  Per-element blur, UIGradient on ScrollingFrame/TextBox,
  Radial/conic UIGradient, React.Suspense/lazy, ClipDescendants on rotated elements
```
