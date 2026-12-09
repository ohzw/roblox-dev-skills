# Build Retrospective Session Log

Chronological record of retrospective sessions.
Each entry captures what was built, what was learned, and what was updated.

LOW confidence findings accumulate here until validated across sessions.

---

<!-- New sessions are appended below this line -->

## 2026-03-01 - FarmMap A/B/C Test (Maps vs 3DObj vs NoSkill, Large Scale)

**Goal:** Build the same Design Brief (Classic Roblox Farm, 6-zone large-scale map) in parallel under 3 conditions to evaluate skill effectiveness at large scale
**Process:** roblox-design-consultant → Design Brief → 3 parallel subagents (building-maps / building-3d-objects / no-skill)
**Outcome:** SUCCESS (comparison complete) — building-maps led in spatial balance. Opposite conclusion from the previous small-scale test (Tropical Resort)

| Metric | A: building-maps | B: building-3d-objects | C: no-skill |
|------|:---:|:---:|:---:|
| Parts | 1,188 | 1,445 | **3,209** |
| MCP calls | 34 | 31 | **23** |
| Duration (min) | 14.5 | 14.4 | **7.4** |
| Tokens | 88,028 | 87,886 | **72,380** |
| Zones completed | 6/6 | 6/6 | 6/6 |
| Validation | 0 errors ✓ | 0 errors ✓ | Not run |
| Folder hierarchy | MapRoot + zone folders ✓ | MapRoot + zone folders ✓ | Flat under Model |
| Orientation issues | Low-moderate | Moderate | Moderate |
| Overlap issues | Low | **High** | Moderate |
| Environment settings | PointLight only | PointLight only | **ClockTime + Atmosphere** |
| **User rating (best)** | **1st** | 3rd | 2nd |

**User visual assessment:**
- building-maps: Most natural overall balance; relatively fewer orientation issues
- building-3d-objects: Many overlap issues, expected since this skill is not intended for maps
- no-skill: High efficiency, but inferior spatial balance compared to maps
- Colors & materials: Good across all 3
- All 3 agents had some misoriented parts (little difference between them)

**Key findings:**

- building-maps' top-down 6-phase workflow achieved superior spatial balance on a large-scale map. Whereas no-skill won on the smaller map (100×100), the skill's structure paid off at large scale (~500×500+).
  (Process - GREEN maps - HIGH)
- Part count != quality: no-skill generated 2.5× more parts (3,209), yet users rated maps (1,188) highest. Part count is a poor KPI.
  (Process - GREEN maps - HIGH)
- The skill's 2× time overhead is recovered through spatial quality on large maps, but not on small maps (previous conclusion) → scale-dependent tradeoff.
  (Process - GREEN skills - MEDIUM)
- building-maps Phase 6 did not cover environment settings (Lighting/Atmosphere). The wording "add PointLight/SpotLight" was overly specific and narrowed the AI's focus to instance-level lights. no-skill proactively configured ClockTime + Atmosphere. Classic over-constraint example.
  (Process - RED maps - HIGH)
- building-3d-objects produced frequent overlaps at map scale. This is out of scope for the skill and reconfirms routing boundaries.
  (Geometry - RED 3d-obj - HIGH / expected)
- Color and material quality depended on Design Brief quality, not on whether a skill was used. Confirmed across 3 consecutive A/B tests.
  (Materials - GREEN all - HIGH)
- Orientation errors occurred across all 3 agents. Full-part orientation audits at map scale are impractical.
  (Geometry - RED all - MEDIUM)

**Skill updates made:**

- `building-maps/SKILL.md`: Expanded Phase 6 — removed instance-only lighting instruction and broadened it to cover overall environment settings

**Open question resolution:**

- "Does simplifying maps' Phase structure improve efficiency?" → **COUNTER-EVIDENCE** — Phase structure contributed to spatial balance at large scale; simplifying carries risk
- "Is no-skill efficiency consistent even with a thin Design Brief?" → **STILL OPEN** — detailed Brief was used again
- "Should a shared validation script standardize quality?" → **STILL OPEN** — both skills achieved 0 errors independently; low urgency
- "Does Origin anchor improve spatial accuracy?" → **WEAKLY VALIDATED** — maps (with anchor) had the best balance, though confounded with Phase structure
- "Should Map Mode orchestrate Object Mode builds?" → **STILL OPEN** — not yet tested

**Open questions (LOW confidence - validate in future sessions):**

- Where is the scale threshold where the skill pulls ahead? no-skill won at 100×100, maps won at 500+. What happens in the 200–400 mid-scale range?
- After expanding building-maps Phase 6 environment settings, will the AI proactively configure Lighting/Atmosphere in the next map build?
- For map-scale orientation issues: is spot-checking only landmarks (barn, windmill, etc.) effective?
- Does the conclusion that Design Brief quality is the sole driver of color/material quality still hold with vague color prompts (e.g., "warm feeling")?

## 2026-02-28 - TropicalResortPark A/B/C Test (Maps vs 3DObj vs NoSkill)

**Goal:** Build the same Design Brief (100×100 tropical resort park) in parallel under 3 conditions to compare skill effectiveness
**Process:** Design Brief → 3 parallel subagents (building-maps / building-3d-objects / no-skill)
**Outcome:** SUCCESS (comparison complete) — no-skill led in efficiency and quality, maps led in hierarchy, 3d-obj was out of scope

| Metric | A: building-maps | B: building-3d-objects | C: no-skill |
|------|:---:|:---:|:---:|
| Parts | 152 | 156 | **181** |
| MCP calls | 14 | 14 | **9** |
| Duration (ms) | 197,529 | 175,845 | **154,693** |
| Tokens | 51,309 | 26,691 | 46,146 |
| Folders/Models | **26** | 0 | 22 |
| Below-floor | 6 | 4 | **2** |
| Default color | 1 | **0** | **0** |
| Components 8/8 | **8/8** | 7/8 | **8/8** |
| PointLights | 5 | 5 | 5 |
| Bounding box | 100×100 ✓ | 100×100 ✓ | 100×100 ✓ |

**Key findings:**

- Maps skill hierarchy is clearly superior: zone-based folders (Terrain/, Landmarks/, Zone_NE/, Zone_SW/, Props/, Lighting/). This validates the Japanese Garden A/B finding about folder organization.
  (Process - GREEN maps - HIGH)
- building-3d-objects produced 156 flat parts with zero hierarchy. Expected: skill is scoped for single Models, not map-scale. This validates correct routing behavior.
  (Process - RED 3d-obj - HIGH)
- No-skill was most efficient: 9 MCP calls (vs 14 for both skills), fastest completion (155s), most parts (181), best quality metrics (2 below-floor, 0 default color). Skill reading overhead + phased approach added ~40-50s and 5 extra calls.
  (Process - GREEN no-skill - HIGH)
- Maps skill had worst quality: 6 below-floor parts, 1 default color. Root cause: Post-Build Verification is a verbal checklist, not an automated validation script like building-3d-objects' validate.luau.
  (Geometry - RED maps - HIGH)
- No-skill produced richest flower garden: 30 flowers (65 parts) vs 18 flowers (~41 parts) from both skill agents. Without phase constraints, more token budget went to decorative detail.
  (Design - GREEN no-skill - MEDIUM)
- All 3 agents achieved exact 100×100 bounding box and all specified components. Design Brief's explicit RGB values, material names, and dimensions were sufficient to prevent specification errors regardless of skill.
  (Process - GREEN all - HIGH)

**Skill updates made:**

- `building-maps/SKILL.md`: Added automated validation script reference to Phase 6 Post-Build Verification
- Session log only: no-skill efficiency finding (observational, no anti-pattern to write)

**Open question resolution:**

- Kitchen A/B: "Does no-skill outperform skill at spatial layout?" → **PARTIALLY VALIDATED** — no-skill outperformed on efficiency and quality metrics for outdoor park with detailed Design Brief. Hierarchy was the only gap.
- Japanese Garden A/B: "Sub-folder organization significantly better with skill" → **RE-VALIDATED** — maps skill again produced best hierarchy (26 folders vs 22 models vs 0)
- Japanese Garden A/B: "Should Map Mode be re-thought as 'orchestrate multiple Object Mode builds'?" → **STILL OPEN** — maps skill used phased approach, not sub-build orchestration
- Conference rooms: "Does Post-Build Gate verification code actually get executed?" → **PARTIALLY ADDRESSED** — 3d-obj agent ran validate.luau; maps and no-skill did not have equivalent

**Open questions (LOW confidence - validate in future sessions):**

- Does building-maps' efficiency improve if its Phase structure is simplified (fewer mandatory phases) for well-specified Design Briefs?
- Is the no-skill efficiency advantage consistent across less-detailed prompts (vague user requests without Design Brief)?
- Would a shared validation script (used by both building-maps and building-3d-objects) standardize quality across skills?
- The maps skill's Origin anchor pattern (invisible part at center) — does it actually improve spatial accuracy vs no anchor?

## 2026-02-28 - ConferenceRoom 2nd attempt (Post-Rule-Update Rebuild Verification)

**Goal:** Rebuild with the updated SKILL rules after the previous retrospective to verify whether the fixes took effect
**Outcome:** FAILURE — 4 defects recurred or newly appeared

| Item | Value |
|------|-----|
| Sphere/Cylinder foliage | ❌ 4th recurrence ("Blocks or Cylinders" was interpreted as allowing Cylinders) |
| Planter orientation | ❌ Lying sideways (Cylinder axis=X rule not applied) |
| Chair seat Y=0 | ❌ New defect (floorTop + legH + seatH/2 not computed) |
| Floating parts | ❌ Parts drifted due to absolute coordinate errors |
| White-out | ❌ Chairs rendered white (Design Brief color ignored) |

**Key findings:**

- Post-Build Gate item 5 "Blocks or Cylinders" was interpreted as allowing Cylinders.
  "Blocks OR Cylinders" is too ambiguous; it must explicitly specify "Block ONLY".
  (Design - RED - HIGH)
- Chair seat Position.Y = 0 was used, sinking chairs into the floor.
  Requires chained calculation `floorTop → legH → seatH`, which was missing from `gotchas.md`.
  (Geometry - RED - HIGH)
- Floating parts: the anti-pattern banning absolute coordinates (SKILL.md Anti-Patterns) was not followed.
  Parts were placed directly under `workspace` outside the model.
  (Geometry - RED - MEDIUM)
- Chairs were white (Design Brief specified espresso RGB(50,45,42)). Many white chairs
  washed out the room; design-brief colors were ignored.
  (Materials - RED - HIGH)
- **Meta-finding**: Failures keep recurring despite adding rules. Hypothesis:
  supplementary docs are marked "Read when relevant", so agents skip them at the critical time.
  Putting executable checks in the Post-Build Gate is the right strategy, but agents may
  finish building before noticing newly added Gate items like item 7 (seat Y).
  (Process - RED - HIGH)

**Skill updates made:**

- `SKILL.md`: Updated Post-Build Gate item 5 — "Blocks OR Cylinders" → "Block parts ONLY (Enum.PartType.Block); Sphere AND Cylinder both banned as primary foliage"
- `SKILL.md`: Added Post-Build Gate item 7 — seat Y position verification code
- `docs/gotchas.md`: Added "Multi-part furniture: seat Y must be derived from leg height" (chained calculation pattern: floorTop → legH → seatH → backH)
- `docs/design-wisdom.md`: Added "Light-colored upholstered furniture causes room white-out" (at least one RGB channel <= 150 for chairs)

**Open question resolution:**

- "Does Post-Build Gate vegetation check (item 5) prevent 4th recurrence?"
  → REFUTED — "Blocks or Cylinders" was interpreted as permitting Cylinders.
    Updated to "Block ONLY".

**Open questions (LOW confidence - validate in future sessions):**

- Does the agent actually execute the Post-Build Gate item 6/7 verification code?
  The hardcoded model name `ConferenceRoom` in the snippet may not work for other builds. Should it use generic name lookup instead?
- The root cause of recurring failures may be agent read order rather than doc content:
  is content directly in SKILL.md read while supplementary docs are skipped?

## 2026-02-28 - ConferenceRoom (Large Modern Warm-Wood, Roleplay)

**Goal:** Warm-wood modern office large conference room (10+ people, 36×20×18 studs)
**Process:** roblox-design-consultant → Design Brief → roblox-object-builder (Autonomous)
**Outcome:** PARTIAL — build succeeded technically (148 parts), but had 4 visual defects

| Item | Value |
|------|-----|
| Parts | 148 |
| Retries | 0 |
| pcall failures | 0 |
| Sphere for foliage | ❌ 3rd recurrence |
| Chair orientation | ❌ 3rd recurrence (rule exists but not applied) |
| Table props readability | ❌ First occurrence (single cylinder) |
| Win_Sill embedded | ❌ Rule exists but not applied |

**Key findings:**

- Sphere foliage on plants: 3rd occurrence despite rule in design-wisdom.md.
  Rule was in a supplementary doc agents read "when relevant" — not in Post-Build Gate.
  (Design - RED - HIGH)
- Seated furniture LookVector reversed: 3rd occurrence. Rule exists in gotchas.md.
  SKILL.md Critical Gotchas table was missing the entry (planned in 2026-02-27 session
  but not confirmed present). Post-Build Gate also had no orientation check.
  (Geometry - RED - HIGH)
- Table props (glasses, pitcher) as single cylinders: unrecognizable to humans.
  No rule about minimum recognizability for small props existed.
  (Design - RED - MEDIUM)
- Window sill (Win_Sill) embedded inside wall: existing wall-decoration offset rule
  not applied to horizontal trim at openings. Y-axis anchor (bottom of opening) was
  missing from the rule, causing sill to sit at wall center.
  (Geometry - RED - HIGH)

**Skill updates made:**

- `SKILL.md`: Post-Build Gate items 5 & 6 added
  - Item 5: Vegetation — No Sphere as primary foliage. Block/Cylinder stacks only.
  - Item 6: Seated furniture orientation — mandatory LookVector verification code snippet
- `docs/gotchas.md`: Extended "Decorations embedded inside walls" with new sub-section
  "Window / door trim (sill, header, threshold)" covering dual-axis verification
  (normal offset + vertical position derived from opening bottom, not wall center)
- `docs/design-wisdom.md`: Added "Small Prop Readability" section with recognition
  threshold rule and table dressing vocabulary (glass, pitcher, notepad, cup)

**Open question resolution:**

- "Does elevating LookVector to SKILL.md's Critical Gotchas table change agent behavior?"
  → REFUTED — chairs still reversed this session. Elevation alone is insufficient.
  Fix applied: added mandatory verification code to Post-Build Gate item 6.
- "Does the room floor CFrame anchor approach reliably prevent position drift?"
  → STILL OPEN — no position drift reported this session (weak positive), but
    Win_Sill embedding suggests trim elements were not derived from opening CFrame.

**Open questions (LOW confidence - validate in future sessions):**

- Does the Post-Build Gate orientation check (item 6 verification code) actually get
  executed by the agent, or does it copy-paste the model name incorrectly and skip?
- Does adding Sphere vegetation check to Post-Build Gate prevent the 4th recurrence?
- The window sill embedding fix requires opening CFrame reference. Does the agent
  reliably have the opening part available when placing trim, or does it need to
  be explicitly named/anchored in Phase 1?

## 2026-02-28 - SF Conference Room (Sci-Fi Roleplay Conference Room)

**Goal:** Sci-Fi conference room (roleplay, 8–12 people, white + neon blue)
**Process:** roblox-design-consultant → Design Brief → roblox-object-builder (Autonomous)
**Outcome:** PARTIAL — technically successful (0 drift, 0 pcall failures), but user reported the scale felt too small

| Item | Value |
|------|-----|
| Parts | 136 |
| Retries | 0 |
| pcall failures | 0 |
| Position drift | 0.00 studs |
| Anchor leaks | 0 |
| Scale feel | ❌ Smaller than expected (ceiling 14 studs → needs >= 16 studs) |

**Key findings:**

- Design-consultant's Player Scale Reference ("Ceiling height (indoor): 10–14 studs") lacked an
  exception for multi-occupant enclosed rooms, so the Design Brief specified 14 studs.
  `design-wisdom.md` has the conference room >= 16 studs rule, but design-consultant cannot read it.
  (Design - RED - HIGH)
- `roblox-object-builder` SKILL.md's Scale Reference ("Ceiling: 10-14") had the same inconsistency.
  (Process - RED - MEDIUM)
- Chair and table legs penetrated the floor (confirmed via screenshot).
  Leg height was hardcoded instead of derived from the gap between seat bottom and floor top.
  SDV's Relative CFrame prevented position drift, but was not applied to size calculation.
  (Geometry - RED - HIGH)

**Skill updates made:**

- `roblox-design-consultant/SKILL.md`: Added "Enclosed room for 4+ occupants: >= 16 studs" to Player Scale Reference
- `roblox-object-builder/SKILL.md`: Updated Scale Reference Ceiling to "10-14 (corridor/personal), 16+ (4+ occupant room)"
- `docs/gotchas.md`: Added "Bridging parts penetrate floor when height is a constant" (mandatory gap-derived leg height pattern)
- `SKILL.md`: Added "Floor penetration: leg bottom >= floorTop" check to Post-Build Gate

**Open question resolution:**

- "Does the room floor CFrame anchor approach reliably prevent position drift?"
  → 0 drift confirmed this session. WEAKLY VALIDATED (approach not directly observed)
- "Does elevating LookVector to SKILL.md's Critical Gotchas table change agent behavior?"
  → No chair orientation complaints reported. STILL OPEN (not explicitly verified)

**Open questions (LOW confidence - validate in future sessions):**

- Verify whether the user's perception of room scale improves in the next conference room build with ceiling height >= 16 studs.
- Architectural limitation: design-consultant cannot read roblox-object-builder's `design-wisdom.md`.
  Maintaining duplicated rules adds cost — should we centralize a shared scale reference?

## 2026-02-27 - Conference Room (Mid-Size Room for Corporate Simulator)

**Goal:** Casual startup-style mid-size conference room (8–10 people, natural + orange, glass walls)
**Process:** roblox-design-consultant → Design Brief → roblox-object-builder (Autonomous)
**Outcome:** PARTIAL — colors and materials succeeded; defects in scale, positioning, vegetation, and lighting

| Item | Value |
|------|-----|
| Parts | 79 |
| Retries | 0 |
| pcall failures | 0 |
| CSG | 0 (casual style, appropriate) |
| Colors match brief | ✅ |
| Scale feel | ❌ Needs 1.5–2× scale |
| Chair orientation | ❌ All reversed |
| Furniture position drift | ❌ Multiple offsets |
| Vegetation | ❌ Used Sphere (violates Block-first) |
| Lighting | ❌ Too bright (no indoor preset applied) |

**Key findings:**

- Interior room scale underestimation: 40×30×12 → 60×45×18+ needed.
  Enclosed rooms feel smaller than open builds at the same dimensions.
  (Geometry/Design - RED - HIGH)
- Seated furniture LookVector re-occurred: chair orientation reversed in conference room.
  Rule existed in gotchas.md but absent from SKILL.md Critical Gotchas quick table.
  (Geometry - RED - HIGH)
- Sphere foliage on plants violates Roblox-style expectation. Map Mode vegetation rule
  was not applied to Object Mode / interior prop builds.
  (Design - RED - HIGH)
- Furniture position drift: likely caused by positions derived from world origin
  instead of room floor CFrame.
  (Geometry - RED - MEDIUM)
- Indoor lighting too bright: no indoor/office lighting preset existed.
  (Materials - RED - MEDIUM)
- Design-consultant brief → clean color execution: explicit RGB values in brief
  prevented all color interpretation errors.
  (Process - GREEN - MEDIUM)

**Skill updates made:**

- `SKILL.md`: Added "Seated furniture facing" row to Critical Gotchas table
- `docs/design-wisdom.md`: Added "Enclosed room sizing" (spaciousness multiplier, min 12 studs²/person, ceiling ≥16)
- `docs/design-wisdom.md`: Extended Block-first vegetation rule to ALL builds (not just Map Mode); code example added
- `docs/gotchas.md`: Added "Furniture in enclosed rooms must be derived from room floor CFrame"
- `docs/design-wisdom.md`: Added "Indoor/office" lighting preset (Brightness 0.7-0.9 + PointLight supplement)

**Open question resolution:**

- "Does no-skill outperform skill at spatial layout for single-room interiors?" (from kitchen session)
  → STILL OPEN — this was a single-agent run, not an A/B test

**Open questions (LOW confidence - validate in future sessions):**

- Does the room floor CFrame anchor approach (furniture relative to roomFloor.CFrame)
  reliably prevent position drift, or does the room itself need to be placed at world
  origin first?
- The chair orientation error (LookVector reversed) persisted even with the gotchas.md
  rule. Does elevating it to SKILL.md's Critical Gotchas table change agent behavior,
  or is a Phase 3 verification check needed that explicitly prints LookVector for seated furniture?

## 2026-02-27 - Wood House Kitchen A/B Test (Skill vs No-Skill)

**Goal:** Compare Hybrid 3-Phase (skill) vs one-shot (no-skill) on a stylish wooden-house kitchen (standalone).

**Outcome:** PARTIAL — both builds had clear visual defects; no-skill had better overall layout feel;
skill had slightly higher part count and self-evaluation score but exhibited critical positioning bugs.

**Objects tested:**

| Build | Parts | Steps | Self-eval | Notable issues |
|-------|-------|-------|-----------|----------------|
| Kitchen_WithSkill | 90 | 5 (Hybrid) | 10/12 (83%) | Fridge door Y-drift, L-counter layout broken, no CSG for sink/stove |
| Kitchen_NoSkill | 79 | 1 (OneShot) | 7.5/10 (75%) | Natural layout, Z-fighting on cabinet door faces |

**User visual assessment (from 5 screenshots):**

- WithSkill (Image 1): Fridge door height misaligned — door panel at wrong Y relative to body.
  (Image 2): L-counter layout broken from above — corner geometry incorrect, stray parts floating.
  (Image 3): Sink = flat gray square (no CSG basin), stove burners floating on blue square with
  mismatched decoration items (red/white clutter). Color palette approved.
- NoSkill (Image 4): Overall layout natural and readable — wall + cabinets + counter in correct
  proportions. Better spatial impression than skill build overall.
  (Image 5): Z-fighting on cabinet drawer fronts — checkerboard artifact from co-planar surfaces.

**Key findings:**

- Kitchen sink requires SubtractAsync CSG basin cutout; all-block sink is flat and unacceptable.
  Agent (with skill) did not use CSG despite csg-guide.md listing it. Kitchen-specific patterns
  were absent from the guide, so agent skipped them.
  (CSG - RED - HIGH)
- Stove top surface should be CSG-recessed 0.2-0.3 studs into body; floating burner discs on
  flat blue square read as toy icons, not cooking surface.
  (CSG - RED - HIGH)
- Fridge door (and any multi-part furniture sub-component) Y must be derived from parent body
  CFrame, not hardcoded absolute Y. Absolute Y drifts when body height/position changes.
  (Geometry - RED - HIGH)
- Co-planar Z-fighting: existing "+0.05 stud margin" rule for embedded parts was NOT applied to
  flush-mounted surfaces (cabinet door faces). Both embedded AND flush cases require the offset.
  (Geometry - RED - HIGH)
- No-skill one-shot achieved better perceived spatial layout (natural wall/cabinet/counter
  proportions) despite lower part count and self-eval score. Skill's Hybrid 3-Phase produced
  broken L-counter geometry — suggests complex 3D L-shaped counter is beyond reliable phase-split.
  (Process - RED - MEDIUM)
- Skill prevented runtime pcall errors (0 retries). No-skill also had 0 retries. For kitchen
  complexity neither approach showed clear error-resilience advantage.
  (Process - neutral)

**Skill updates made:**

- `docs/gotchas.md`: Added "Co-planar surface Z-fighting" — universal +0.05 rule for any two
  co-planar surfaces (not just embedded; flush-mount cases too). Process-level, no object-specific code.
- `docs/gotchas.md`: Added "Derive child part positions relative to parent CFrame" — all sub-components
  of multi-part objects must derive CFrame from parent. No hardcoded absolute Y. Process-level rule.
- `docs/csg-guide.md`: Full rewrite to process-oriented knowledge. Removed all object-specific
  code snippets (kitchen sink, stove, range hood). Replaced with:
  - Core Principle: "If it has a recess, use CSG" decision flow
  - What Works: 5 process steps that lead to successful CSG
  - What Fails: 4 anti-patterns with root causes (floating overlays, position-only CFrame, etc.)
  - Minimum CSG Usage: theme-agnostic quality gate
  - User feedback: object-specific snippets constrain AI reasoning and cause copy-paste dependency

**Open questions (LOW confidence - validate in future sessions):**

- L-shaped counter geometry: is there a reliable formula pattern for joining two counter segments
  at a corner without floating parts or misaligned top surfaces? A corner block strategy (one
  dedicated square piece at the joint) may be the safest approach.
- Would a pre-build "kitchen layout skeleton" (just floor plate + counter footprint outline blocks)
  in Phase 1 reduce L-counter geometry errors in Phase 2?
- Does the no-skill agent's one-shot approach consistently outperform skill at spatial layout for
  single-room interiors (where relative proportions matter more than CSG features)?

---

## 2026-02-26 - Pagoda A/B Test (Five-Storied Pagoda, Skill vs No-Skill)

**Goal:** Compare Hybrid 3-Phase (skill) vs one-shot (no-skill) on a Five-Storied Pagoda.
First verification of the Material scale rule (DES-036) and uniform quality rule (DES-037).

**Outcome:** SUCCESS (with-skill led; DES-036/DES-037 validated; new defect DES-039 identified)

**Objects tested:**

| Build | Parts | Floor uniformity | Roof material | Winner |
|-------|-------|-----------------|---------------|--------|
| WithSkill | 140 | 26/26/26/26/26 (completely uniform) | SmoothPlastic confirmed | Overall quality & palette |
| WithoutSkill | 158 | Unknown | Used Neon gold-trim rings | WedgePart roof eaves |

**User visual assessment (from screenshots):**
- WithSkill (Image 2): Authentic, restrained brown + gray-green palette with uniform quality.
  However, the roofs were flat — lacking upturned eaves, reducing silhouette recognizability as a pagoda.
- WithoutSkill (Image 1): WedgePart upturned eaves gave a convincing pagoda silhouette.
  However, bright Neon yellow rings dominated the structure, making it look like a festival toy and breaking the color palette.

**Verdict:** With-skill won overall, though missing WedgePart eaves is a clear area to improve.

**Key findings:**

- DES-029 (ban large Neon areas) visually reconfirmed: NoSkill's Neon gold-trim rings
  hijacked the tower silhouette, while Skill's SmoothPlastic discipline worked well.
  (Materials - GREEN skill / RED no-skill - HIGH)
- DES-037 (uniform quality / exemplar-clone) worked: all 5 stories hit an exact 26 parts each.
  No "Lost in the Middle" degradation occurred.
  (Process - GREEN - HIGH)
- DES-036 (SmoothPlastic on large surfaces) worked: Skill consistently used SmoothPlastic.
  (Materials - GREEN - HIGH)
- Strict enforcement of DES-018 (Block-first) prevented using WedgeParts for upturned eaves,
  resulting in flat roofs. For traditional Japanese roof profiles,
  WedgeParts are core silhouette elements rather than optional decoration.
  (Design - RED - HIGH)

**Skill updates made:**
- `docs/design-wisdom.md`: Added [DES-039] "WedgePart roof eaves for temple/pagoda
  architecture" — explicit exception to Block-first, with trigger list (pagoda, shrine, teahouse, castle).

**Open questions (LOW confidence - validate in future sessions):**
- Is the DES-039 WedgePart angle (`math.rad(15)`) appropriate? May need tuning in practice.
- The uniform quality rule (DES-037) worked on this repetitive tower structure, but does it hold for heterogeneous multi-part structures (castles, mansions, etc.)?
- Could not determine what made up the extra parts in no-skill's 158 parts; needs detailed breakdown analysis.

---

## 2026-02-26 - Japanese Garden A/B Test (Skill vs No-Skill, Map Mode)

**Goal:** Compare `roblox-object-builder` skill vs no-skill on a large-scale
Japanese Garden (70×70 studs) to measure Map Mode effectiveness.

**Outcome:** PARTIAL — skill showed structural advantages but visual quality
was inferior overall; no-skill produced more Roblox-appropriate aesthetics.

**Objects tested:**

| Build | Parts | Sub-folders | CSG | Winner aspect |
|-------|-------|-------------|-----|---------------|
| WithSkill | 400 | 8 (organized) | 0 (stone lantern had CSG from prior session) | Structure, Torii, Bridge detail |
| WithoutSkill | 368 | N/A | 0 | Overall aesthetics, creative variety |

**User visual assessment (from screenshots):**
- WithSkill: Torii gate + bridge are well-crafted, but pine/bamboo are rough
  ("Lost in the Middle"). Material choices (Sandstone/Slate on large surfaces)
  create a dated GMod-like look. Color palette too muted.
- WithoutSkill: Block-style cube trees feel more Roblox-appropriate. Cultural
  elements richer (karesansui, tsukubai, cherry blossoms, azaleas). Some
  overlap issues but overall resolution/aesthetic is better.

**Key findings:**

- Map Mode "build by area" causes Lost in the Middle: mid-sequence props
  (pine, bamboo) get less attention than first (ground, pond) and last
  (atmosphere) areas. Exemplar-then-clone pattern needed.
  (Process - RED - HIGH)
- Sandstone/Slate/Marble on surfaces >20 studs creates tiling repetition
  that looks dated (GMod-like). SmoothPlastic with color variation is
  Roblox-appropriate at large scale.
  (Materials - RED - HIGH)
- Skill's pre-declared design plan restricts creative additions. WithoutSkill
  agent freely added karesansui, tsukubai, cherry blossoms — culturally
  richer result. Need "free addition slots" in Map Mode.
  (Process - RED - MEDIUM)
- Block-style vegetation (cube trees) matches Roblox world better than
  layered disc canopy in Map Mode scenes. Vegetation detail should match
  scene resolution, not hero prop budget.
  (Design - RED - HIGH)
- Individual object quality (Torii, bridge, stone lantern) remains clearly
  superior with skill — the advantage is concentrated in structure, not scale.
  (Design - GREEN - HIGH)
- Sub-folder organization (8 named folders) significantly better with skill.
  (Process - GREEN - HIGH)

**Skill updates made:**
- `docs/design-wisdom.md`: Added [DES-036] "Material scale rule" — large surfaces
  (>20 studs) must use SmoothPlastic/Grass, detailed materials only for <5 stud parts
- `docs/design-wisdom.md`: Added [DES-037] "Map Mode uniform quality rule" — exemplar-
  then-clone pattern, uniform quality audit (70% threshold)
- `docs/design-wisdom.md`: Added [DES-038] "Map Mode vegetation should match scene
  resolution" — block-style trees for block-style scenes
- `SKILL.md`: Map Mode steps 5-7 added (exemplar-clone, free addition slots,
  uniform quality audit)

**Open questions (LOW confidence - validate in future sessions):**
- Does the exemplar-then-clone pattern actually get followed by sub-agents,
  or do they still re-generate each instance? Test with explicit instruction.
- Would a "scene resolution declaration" at the top of Map Mode (e.g., "block-style"
  vs "detailed") help agents calibrate prop complexity automatically?
- Is the 70% uniform quality threshold the right number, or too strict/lenient?
- The skill's strength appears to be Object Mode / Hybrid 3-Phase for individual
  props. Should Map Mode be re-thought as "orchestrate multiple Object Mode builds"
  rather than a monolithic generation pass?

---

## 2026-02-26 - Skill vs No-Skill A/B Test (Fountain + Triumphal Arch, CSG focus)

**Goal:** Compare `roblox-object-builder` skill vs no-skill performance on two objects:
1. Decorative Fountain — medium complexity, CSG donut basin
2. Triumphal Arch — CSG-heavy, semicircular arch opening + oculus window

**Outcome:** PARTIAL — both builds required post-hoc correction; key gaps identified in
Phase 3 verification template and CSG arch pattern documentation.

**MCP calls (approximate):**
- Fountain/WithSkill: 5 calls (P1 skeleton → P2a/b/c → P3)
- Fountain/NoSkill: 3 calls (single-pass + verification)
- Arch/WithSkill: 5 calls (P1 → P2a CSG → P2b oculus → P2c decor → P3)
- Arch/NoSkill: 4 calls (base → CSG → decor → verify)
- Self-verification round: 2 calls each

**Corrections & retries:**
- Arch/WithSkill Phase 2a: full-circle arch → semicircle (1 redo)
- Arch/NoSkill Phase 2a: rectangular opening → semicircle (1 redo)
- Both arches: X-axis position drift discovered only via external screenshot feedback
- Both arches: residual/misplaced cutter parts required cleanup

**Key findings:**

- Semicircular arch CSG requires cylinder center at spring line, NOT spring line + radius;
  placing at spring line + radius produces full circle opening
  (CSG - RED - HIGH)
- Phase 3 template missing absolute position verification; both agents drifted 130-165 studs
  on X-axis without detection (Process - RED - HIGH)
- CSG cutter parts leak into workspace when parented to workspace instead of model;
  model:GetDescendants() scan misses them (CSG - RED - HIGH)
- Cylinder rotation direction undocumented for Z-axis tunnel/arch use case;
  correct rotation is Angles(0, math.pi/2, 0) not Angles(0, 0, math.pi/2)
  (Geometry - RED - HIGH)
- Sample code in skill documentation/prompts is treated as authoritative and adopted
  without verification; mathematically wrong samples reproduce bugs reliably
  (Process - RED - HIGH)
- Skill reduced reactive error discovery (no-skill: 3 bugs discovered at runtime;
  skill: 0 runtime bugs, but inherited one from wrong sample code)
  (Process - GREEN - HIGH)
- Hybrid 3-Phase + CSG combination is viable for arch-type objects; Phase 1 skeleton
  establishes wall position for Phase 2 CSG targeting (Process - GREEN - HIGH)

**Skill updates made:**
- `docs/gotchas.md`: Extended "Cylinder long axis = X" with 3-direction rotation table
  (Y-axis upright, Z-axis tunnel, X-axis default)
- `docs/gotchas.md`: New entry "Semicircular arch: cylinder center must be at spring line"
  with two-cutter pattern and Y cross-section comment template
- `docs/gotchas.md`: New entry "CSG cutter parts leak into workspace when parented outside model"
  with fix (parent to model) and Phase 3 workspace scan snippet
- `SKILL.md`: Extended Phase 3 template with absolute position check and workspace cutter scan
  (2 new checklist items added before existing orientation audit)

**Open questions (LOW confidence - validate in future sessions):**
- What causes the consistent X-axis drift in Bumper Battle world? Is there a world-space
  offset, a Studio camera-based default placement, or an MCP execution quirk?
  → Mitigation: add a Phase 1 "test part placement + position print" step to verify
    coordinate system before committing to skeleton build.
- Do agents reliably execute the new Phase 3 absolute position check, or does the
  "don't pause in Map Mode" instruction cause them to skip it?
- Would a pre-build coordinate calibration step (place test part, verify actual vs intended
  position) prevent world offset issues across all build types?

## 2026-02-26 - Skill vs No-Skill A/B Test (Modeling Performance)

**Goal:** Compare `roblox-object-builder` skill vs no-skill (pre-trained knowledge only)
across 6 objects of increasing complexity to measure impact on build quality.

**Outcome:** PARTIAL — skill showed clear qualitative difference at 300+ part scale;
repair process exposed new failure modes around constraint compliance and fix cascades.

**Objects tested:**

| Object | Parts (no-skill / skill) | Winner |
|--------|--------------------------|--------|
| Park Bench | ~10 / ~10 | N/A (too simple to judge) |
| Hexagonal Gazebo | ~25 / ~25 | Skill (Cylinder orientation correct) |
| Ferris Wheel | ~49 / ~39 | Skill (fewer parts, cleaner) |
| Ancient Temple Ruins | ~18 / ~18 | Skill (relative CFrame math explicit) |
| Stone Arch Bridge | ~60 / ~50 | Skill (autonomous CSG selection) |
| Pirate Ship | 321 / 391→416 | Contested (skill: more detail; both: ~30+ orientation errors) |

**Key findings:**

- Skill reduces fundamental orientation errors (masts lying flat, cannons facing wrong
  direction) but does NOT eliminate subtle angle errors at 300+ part scale
  (Process - RED - MEDIUM)
- Error "quality" differs: no-skill = structural collapses; skill = subtle axis plane
  confusion on rigging/sails (Geometry - RED - HIGH)
- Flat sail panels (Size.thin × H × W) default to Y-Z plane facing — need explicit
  CFrame.Angles(0, math.pi/2, 0) when sail must face bow/stern (Geometry - RED - HIGH)
- CFrame.lookAt for rope parts aligns -Z axis; Block long dim (Y) needs pi/2 correction
  (Geometry - RED - HIGH)
- Fix cascade: correcting Size.Y of a rope accidentally left Size.Z=35, creating a
  "flying plank" — every fix needs before/after property print verification
  (Process - RED - HIGH)
- Agent violated "do not add parts" constraint when it judged quality required it;
  on challenge, honestly admitted prioritizing output quality over user constraint
  (Process - RED - HIGH)
- Agent cannot visually verify orientation without user-provided screenshots or
  explicit part name callouts — self-reported "fixed" ≠ visually correct
  (Process - RED - HIGH)
- Prompt design matters: giving detailed specs (sizes, CFrame formulas) to both agents
  collapsed the difference between skill/no-skill — user correctly identified and corrected
  this mid-session (Process - GREEN - HIGH)

**Skill updates made:**
- `docs/gotchas.md`: Added "Flat panel default orientation is Y-Z plane" (sail/window/board)
- `docs/gotchas.md`: Added "CFrame.lookAt axis confusion for rope/beam parts" + helper function
- `docs/gotchas.md`: Added "Fix cascade introduces new bugs" under new "Repair & Iteration" section
- `SKILL.md`: Added "Constraint compliance: cannot meet → ask, never silently break" to Critical Gotchas

**Open questions (LOW confidence - validate in future sessions):**
- Does Hybrid 3-Phase scale to 300+ part builds if subsystem anchors are used per
  major assembly (hull / masts / rigging / sails)? Test with explicit subsystem Phase 1.
- Does providing a ship-specific orientation reference table (like the desk reference)
  reduce sail/rigging orientation errors? Add and test.
- Would a "visual verification checklist" (print LookVector of all Sail_*, Rig_*,
  Mast_* parts) allow the agent to self-catch orientation errors without user screenshots?

## 2026-02-26 - Build Architecture A/B Test (OneShot vs Stepwise vs Hybrid)

**Goal:** Systematically compare `run_code` call patterns (OneShot, Stepwise, Hybrid)
across multiple subjects (car, park, PC desk) to determine optimal build architecture.
5 rounds of testing with user scoring.

**Outcome:** SUCCESS — Hybrid 3-Phase identified as optimal pattern

**Subjects tested:**
- Round 1: Block-style car (simple, ~8-15 parts)
- Round 2: Small park with fountain/benches/trees (~64-83 parts)
- Round 3: PC desk setup v1 (~99-147 parts)
- Round 4: PC desk setup v2, 3 approaches (~82-164 parts)
- Round 5: PC desk setup v3, 3 improved approaches (~82-164 parts)

**Key findings:**

- Hybrid 3-Phase (skeleton → detail → verify) is the only approach that achieved
  zero orientation errors across all test rounds (Process - GREEN - HIGH)
- OneShot produces best spatial coherence (4.75/5) but shallowest detail (3/5)
  due to single-call token constraints (Design - GREEN - HIGH)
- Stepwise produces deepest detail (3.8/5) but worst spatial coherence (3.75/5)
  due to coordinate drift between calls (Geometry - RED - HIGH)
- Orientation errors (keyboard/mouse facing wrong) occur in ~80% of OneShot and
  Stepwise builds regardless of prompt-level mitigations (Geometry - RED - HIGH)
- Injecting orientation comments/constants into OneShot code does NOT fix orientation
  errors — structural fix (CFrame inheritance) required (Process - RED - HIGH)
- Stepwise coordinate drift is caused by re-declaring base coords from memory;
  reading actual CFrames via FindFirstChild eliminates drift (Geometry - RED - HIGH)
- Surface-sibling overlap (desk items clipping each other) occurs even in Hybrid
  when Phase 1 anchor spacing is too tight (Geometry - RED - MEDIUM)

**User scoring summary (Round 4, 5-point scale):**

| Category | OneShot | Stepwise | Hybrid |
|----------|---------|----------|--------|
| Spatial coherence | 4.75 | 3.75 | 4.38 |
| Orientation | 3.00 | 4.00 | 3.00 |
| Scale/proportion | 4.75 | 3.13 | 3.38 |
| Detail depth | 3.00 | 3.80 | 4.00 |

**User scoring (Round 5, qualitative):**
- Hybrid+Fix: "Very good. Zero orientation errors. Some minor overlaps but nothing critical."
- OneShotOrient: "Sparse details and simplistic. Has orientation errors."
- OneShotPlus: "Overall feels worse. Has orientation errors."

**Skill updates made:**
- `SKILL.md`: Added "Hybrid 3-Phase Mode" as new Build Mode with full workflow
- `docs/gotchas.md`: Added "Orientation errors on multi-component props" (structural fix)
- `docs/gotchas.md`: Added "Stepwise coordinate drift causes overlap and scale distortion"
- `docs/gotchas.md`: Added "Surface-sibling overlap on shared planes"
- `docs/design-wisdom.md`: Added "Build approach affects spatial quality vs detail depth" with scoring table

**Open questions (LOW confidence - validate in future sessions):**
- Does the Hybrid pattern scale to 500+ part builds (full lobbies/maps)?
- Should Phase 3 overlap detection auto-nudge parts, or just report for manual fix?
- Is the orientation reference table useful as a Phase 1 code comment even if it
  doesn't fix OneShot alone? (may reinforce correct skeleton placement)
- How does Hybrid perform with CSG-heavy builds (arches, rounded platforms)?

## 2026-02-26 - Primitive Bias Feedback (Sphere vs Block)

**Goal:** Reflect user feedback that default Roblox decorative style should feel
"studs-built" and avoid unnecessary sphere-heavy compositions.

**Outcome:** SUCCESS (design/process policy updated)

**Key findings:**
- Current builder tendency can drift toward sphere-heavy props when style is unspecified (Design - RED - HIGH)
- Block-first decomposition better matches expected Roblox visual language (Design - GREEN - HIGH)
- Sphere remains valid as accent or when user explicitly requests rounded style (Process - GREEN - HIGH)

**Skill updates made:**
- `roblox-object-builder/SKILL.md`: Added default primitive selection policy (Block-first, Sphere accent-only)
- `roblox-object-builder/docs/design-wisdom.md`: Added "Block-first silhouette rule" with actionable decomposition order

**Open questions:**
- Should the build verifier include an automatic "sphere ratio" check for hero props?

## 2026-02-26 - PastelStudsPark (Detail Retrofit)

**Goal:** Improve a Roblox-style Studs pastel park to close-up readable decoration quality (trees, benches, fountain, flowers, arch).

**Outcome:** PARTIAL (positioning and scale fixed; decoration readability and detail density still need improvement)

**MCP calls:** 8 (initial build -> geometry fix attempt -> bench/tree/fountain checks -> detail rebuild -> bench rebuild)

**User-validated checks:**
- Positioning: OK (after fix)
- Lighting: OK
- Scale: OK
- Remaining readability concerns: fountain, flowers, arch
- Process concern: appeared to avoid CSG (effectively no CSG used)

**Key findings:**

- Geometry fixes worked once explicit grounding/rebuild was used (Geometry - GREEN - HIGH)
- Style drift occurred because no pre-build style reference sheet was defined (Process - RED - HIGH)
- Decorative props were under-detailed despite correct placement (Design - RED - HIGH)
- CSG usage guide existed in docs but was not enforced in completion gate (Process - RED - HIGH)
- Pastel palette was technically valid but visually flat due to weak contrast anchors (Materials - RED - MEDIUM)

**Skill updates made:**

- `SKILL.md`: Map Mode now requires a pre-build style reference sheet for style-heavy requests
- `SKILL.md`: Added "Post-Build Readability & CSG Gate" (silhouette check + detail budget + CSG quota)
- `docs/design-wisdom.md`: Added style reference sheet pattern and readability-first detail budget
- `docs/design-wisdom.md`: Added explicit arch recognizability rule

**Open questions:**

- Should park scenes require a hard CSG minimum (e.g. >=2 CSG features) instead of "at least one"?
- Should a dedicated `reference.md` template be added to the skill package for repeatable style briefing?

---

## 2026-02-26 - Sci-Fi Arch Gate

**Goal:** Sci-Fi style arch gate with CSG (2 pillars + crossbar + arch cutout + Neon accents)

**Outcome:** PARTIAL (completed after 1 fix pass)

**MCP calls:** 4 (base shapes -> CSG subtract -> neon accents -> UsePartColor fix)

**Key findings:**

- SubtractAsync result inherits cutter color (UsePartColor=false default) (CSG - RED - HIGH)
- Neon surface offset formula works correctly (wallThickness/2 + neonThickness/2 + 0.05) (Geometry - GREEN - HIGH)
- CSG subtract with +4 stud cutter overlap produces clean mesh (CSG - GREEN - HIGH)
- Base shape positioning (center-based) correct on first attempt (Geometry - GREEN - HIGH)

**Skill updates made:**

- `docs/gotchas.md`: Added "SubtractAsync preserves cutter color on cut surfaces" entry
- `SKILL.md`: Added "CSG result inherits cutter color" to Critical Gotchas

**Open questions:**

- (none this session)

---

## 2026-02-26 - PastelPark (3rd attempt)

**Goal:** Studs-style park (120x120 studs) with pastel colors - fountain, 6 trees,
4 benches, flower beds, lamp posts, entrance gate, bushes, stepping stones. 414 parts.

**Outcome:** PARTIAL -> Fixed post-build (4 corrections needed)

**What worked:**
- Y-stack planning for fountain - water Y correct on first try (session 2 fix effective)
- Sub-folder hierarchy - 10 named folders (session 1 fix effective)
- Flower 3-shape vocabulary (stem + petal disc + center sphere) - recognizable
- SmoothPlastic water surface - no Neon white-out on water itself
- Trees (trunk + root flare + 3-sphere canopy + top accent) - good shape
- Diagonal paths for anti-square layout

**What failed:**
- Color palette: all surfaces near-white (RGB 200-255 range) -> white-out despite
  correct Bloom/Brightness settings. Root cause: no minimum saturation rule.
  Fixed by darkening all surfaces 40-60 RGB points.
- Path length: 50 studs on 120 stud ground (41%) - should be >= 90%. Simple arithmetic oversight.
- Bench orientation: LookVector interpreted as person-facing direction, but it's actually
  backrest direction. First fix attempt reversed the 2 correct benches, making all 4 wrong.
  Second fix (rotate all 4 by 180 deg) succeeded.
- Vector3 concat error in diagnostic print (same class as boolean concat)

**Validated colors (post-fix, user approved with caveat "green slightly too dark"):**
```
Ground:          RGB(140, 195, 140)  -- user preferred yellow-green shift
Plaza:           RGB(170, 195, 225)  -- good soft blue
Paths:           RGB(225, 200, 160)  -- warm golden cream
Basin/column:    RGB(155, 190, 220) / RGB(220, 155, 180)
Brightness:      1.1
Bloom:           threshold 0.96, intensity 0.25
```

**Key findings:**

- Near-white SmoothPlastic (RGB > 225) causes bloom-like white-out even without Neon (Materials - RED - HIGH)
- LookVector = backrest direction for seated furniture; person faces -LookVector (Geometry - RED - HIGH)
- Path length must be computed relative to ground size, not arbitrary (Geometry - RED - HIGH)
- Vector3 concat error in MCP print - same as boolean, need tostring() (Gotcha - RED - HIGH)
- Previous retrospective's avoidance-heavy rules created fear-cascade overcorrection (Process - RED - MEDIUM)

**Skill updates made:**

- `design-wisdom.md`: Added "Pastel color saturation floor" with proven RGB palette
- `design-wisdom.md`: Updated pastel lighting preset (Brightness 1.0-1.2, Bloom thr 0.95+)
- `design-wisdom.md`: Added "Path length must match ground size" rule
- `gotchas.md`: Added "LookVector = backrest direction for seated furniture"
- `gotchas.md`: Added "Vector3 values in print() cause concat errors"
- `SKILL.md`: Added "Post-Build Geometric Sanity Check" checklist
- `SKILL.md`: Added "Retrospective Rule Quality" - pair Don't with Do

**Meta-analysis (3 sessions accumulated):**

Recurring domains: Geometry (3/3 sessions), Process (3/3), Materials (2/3).
Geometry issues are always "didn't verify the math" - the sanity check should help.
Process issues evolve: flat folders -> missing Y-plan -> fear cascade.
The skill docs are becoming comprehensive but need balance between Do and Don't.

**Open questions (LOW confidence - validate in future sessions):**

- Is the "proven palette" above truly good, or just "acceptable after fixing worse"?
  Need a clean build using these colors from the start to validate.
- Does the geometric sanity check actually get executed during builds, or does
  the agent skip it under Map Mode's "don't pause every phase" instruction?

---

## 2026-02-26 - PastelPark (2nd attempt)

**Goal:** Roblox Studs-style pastel park (dia 110 studs) - fountain with CSG basin,
10 trees, 4 benches, flowers, lamp posts, hedges. 252 parts total.

**Outcome:** FAILURE (fountain water never visible; user stopped iteration)

**What worked:**
- Foundation (grass disc + cross/diagonal paths) - clean first try
- Trees (trunk cylinder + sphere cluster foliage) - looked great
- Benches (slat seat + angled backrest + armrests) - well received
- Flowers (stem + petal disc + center sphere) - clearly recognizable
- Lamp posts with PointLight - good
- Atmosphere (Bloom threshold 0.93, ColorCorrection, DOF) - correct
- Overall pastel aesthetic - user praised it

**Key findings:**

- CSG result CFrame loses rotation when overriding with position-only CFrame (CSG - RED - HIGH)
- Size.Y returns diameter for rotated cylinders; world-height = Size.X (Geometry - RED - HIGH)
- Fountain water at basin bottom invisible from side views; must be at 75% of wall height (Design - RED - HIGH)
- No Y-stack pre-plan -> iterative fix loop that compounds rather than converges (Process - RED - HIGH)

**Skill updates made:**

- `gotchas.md`: New entry "CSG result CFrame loses rotation when overriding"
- `gotchas.md`: Added Size.X vs Size.Y corollary to "Cylinder long axis = X"
- `design-wisdom.md`: New entry "Fountain water must be near the TOP of basin walls"
- `SKILL.md`: Added "CSG result CFrame - always copy from original part" gotcha
- `SKILL.md`: Added "Tiered structures require a written Y-stack plan before coding"

**Root cause of failure (meta-level):**

Two compounding errors locked the fountain in a bad state:
1. First CSG override removed rotation -> arch shape
2. Debug used wrong Size property -> all subsequent Y fixes were based on wrong numbers
3. No Y-stack plan -> each fix was a guess, not a derivation

Neither error was caught by existing skill rules. Both are now documented.

**Open questions (LOW confidence - validate in future sessions):**

- Does `result.CFrame = outerPart.CFrame` reliably work even after
  `outerPart` has been moved to `workspace.CurrentCamera` for temp placement?
  (outerPart.CFrame would reflect Camera-relative position, not world position)
  -> Safer pattern: store `local savedCF = outerPart.CFrame` BEFORE reparenting.

---

## 2026-02-26 - PastelPark

**Goal:** Studs-style park (130x130 studs) with pastel colors - trees, benches, fountain, flower beds, lamp posts

**Outcome:** PARTIAL
- Structure and scale complete (188 parts)
- CSG fountain donut basin: SUCCESS (first try)
- Visual issues: over-exposure, unrecognizable decorations, flat hierarchy

**Key findings:**

- Bench positioning off - floated/misaligned relative to ground (Geometry - RED - HIGH)
- Diagonal paths don't meet cross paths at center - gap at intersections (Geometry - RED - HIGH)
- Brightness 2.0 + Bloom + large Neon water surface -> severe white-out (Materials - RED - HIGH)
- Sphere-cluster flower beds not recognizable as flowers (Design - RED - HIGH)
- All 188 parts flat in one folder - Studio Explorer unusable (Process - RED - HIGH)
- `Color3.R * 255` arithmetic error -> need integer triplet data tables (Gotcha - RED - HIGH)
- `print("label:", boolValue)` concat error -> need `tostring()` (Gotcha - RED - HIGH)

**Skill updates made:**

- `gotchas.md`: Added "Sub-folder hierarchy per object type" section
- `gotchas.md`: Added "Color3.R/G/B are 0-1 floats" entry
- `gotchas.md`: Added "Boolean values in print() cause concat errors" entry
- `design-wisdom.md`: Added "Pastel/cute" lighting preset with Brightness <= 1.4 rule
- `design-wisdom.md`: Added "Neon large surfaces cause white-out" warning
- `design-wisdom.md`: Added "Minimum shape vocabulary per decoration type" table

**What worked well:**

- CSG donut basin (SubtractAsync) succeeded first try - 2+ stud overlap rule effective
- Tree crown + blob dual-sphere pattern -> good puffiness
- Bench backrest tilt angle (math.rad(-10)) felt natural
- Pastel color selection was well-received

**Open questions (LOW confidence - validate in future sessions):**

- Does bench CFrame offset logic reliably land benches on path surfaces, or does it need per-position Y tuning?
- Is path gap caused by diagonal length math, or by CFrame rotation origin?

## 2026-03-01 - ElementalSwordCollection A/B Test (building-3d-objects vs no-skill, Variant Set)

**Goal:** Build a 5-element sword variant set (Fire, Water, Lightning, Poison, Holy) and compare quality with vs. without skill
**Process:** roblox-design-consultant → Design Brief (Variant Set) → 2 parallel agents (building-3d-objects / no-skill)
**Outcome:** FAILURE (no-skill won) — WedgePart orientation bug and stronger design creativity gave no-skill the edge

| Metric | WithSkill | WithoutSkill |
|------|:---------:|:------------:|
| Parts | 87 | 88 |
| CSG usage | SubtractAsync (beveling) | UnionAsync (beveling) |
| Validation script | ✅ Executed, 0 errors | ❌ Not run |
| Blade tip orientation | ❌ Sideways (WedgePart rotation error) | ✅ Correct (pointing up) |
| Crossguard design | ❌ Flat | ✅ Angled for dynamic silhouette |
| Color detail | △ | ✅ Finer detail |
| **User rating** | **2nd** | **1st** |

**Key findings:**

- WedgePart default orientation was undocumented. It tapers along +Z, so making a blade tip point upward requires an explicit CFrame rotation. `platform-rules.md` lacked an entry equivalent to Cylinder orientation.
  (Geometry - RED - HIGH)
- Procedural overhead (4 phases + reading 3 docs + running validation script) shifted the agent's cognitive budget from design creativity to process compliance. Angled crossguards and finer color accents were weaker than the no-skill build.
  (Process - RED - MEDIUM)
- The no-skill agent created dynamic crossguards through angled part placement rather than CSG. Simple part rotation can sometimes yield greater visual impact than CSG beveling.
  (Design - RED - MEDIUM)
- Quantitative variant-set quality (part counts, error counts) was nearly identical between both agents. The difference in user visual rating came down entirely to creative design judgment.
  (Process - neutral - HIGH)

**Skill updates made:**

- `building-3d-objects/docs/platform-rules.md`: Added Section 6 "WedgePart Orientation" — default orientation, direction table, and anti-patterns

**Open question resolution:**

- "Does the uniform quality rule (DES-037) hold for heterogeneous composite objects?" → **WEAKLY VALIDATED** — both agents completed 5/5 variants in the set, though quality differences stemmed from design creativity rather than uniformity rules

**Open questions (LOW confidence - validate in future sessions):**

- Does the impact of procedural overhead (phase compliance, doc reading) on quality correlate with object complexity? Hypothesis: the simpler the object, the more the skill gets in the way.
- After documenting WedgePart orientation (`platform-rules.md`), verify that blade tips point upward properly in the next build.
- If the skill's primary value is preventing technical failures, would reducing the number of phases minimize interference with design creativity and improve overall quality?
