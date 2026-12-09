# Quality Gate: Self-Review & Verification Rules

After making code changes, you **MUST** pass the following gates before declaring work complete.

---

## Gate 1: `rojo build` Verification

After modifying files, always run `rojo build -o /tmp/bumper-battle-check.rbxl` to confirm there are no build errors.

```bash
rojo build -o /tmp/bumper-battle-check.rbxl
```

If it fails, fix the errors before proceeding.

---

## Gate 2: Luau Syntax Self-Review

Re-read all modified `.luau` files with the Read tool and verify the checklist below:

### Mandatory Checklist

- [ ] **Type annotation syntax**: No type annotations on table property assignments
  ```lua
  -- NG: Luau does not allow type annotations on table property assignments
  Module.ITEMS: { string } = { "A", "B" }

  -- OK: Use type cast syntax
  Module.ITEMS = { "A", "B" } :: { string }

  -- OK: Omit type annotation (when obvious)
  Module.ITEMS = { "A", "B" }
  ```

- [ ] **Method chaining**: No chaining `:Method()` directly on a function call result
  ```lua
  -- NG: Confuses the parser
  ClientRemotes.SomeEvent():OnClientEvent:Connect(handler)

  -- OK: Split into a temporary variable
  local remote = ClientRemotes.SomeEvent()
  remote.OnClientEvent:Connect(handler)
  ```

- [ ] **`pcall` wrapping**: RemoteFunction `InvokeServer()` calls are wrapped in `pcall`
  ```lua
  local success, result = pcall(function()
      return remote:InvokeServer(args)
  end)
  if not success then return end
  ```

- [ ] **`export type` placement**: `export type` is declared at module top level (not inside functions)

- [ ] **String interpolation**: Correct `{expression}` syntax inside backticks
  ```lua
  -- OK
  Text = `Lv.{level}`

  -- NG: Luau uses {}, not ${}
  Text = `Lv.${level}`
  ```

- [ ] **Atomic coin operations**: Uses `DataStoreManager.transaction` (separate get → add → set is not allowed)

- [ ] **Safe lock release**: When using `processingLock` etc., wrap in `pcall` and always release in a finally-style block

- [ ] **Memory leaks**: Disconnect event connections via `.Destroying` or a cleanup function

---

## Gate 3: Roblox MCP Runtime Verification

If Roblox Studio is running, perform live verification using `mcp__roblox__run_code`.

### 3a. Module Existence Check

After creating new files, verify they load in Studio:

```lua
-- Example: verify a new service loads cleanly
local ok, err = pcall(function()
    return require(game.ServerScriptService.services.LevelService)
end)
print("LevelService loaded:", ok, err)
```

### 3b. RemoteEvent / RemoteFunction Check

When modifying `remotes.luau`, verify Remote instances exist:

```lua
local remotes = game.ReplicatedStorage:FindFirstChild("Remotes")
if remotes then
    for _, child in remotes:GetChildren() do
        print(child.ClassName, child.Name)
    end
end
```

### 3c. Runtime Error Check

After running Play mode (F5), check Output for errors:

```lua
-- Confirm there are no red errors in Studio's Output window
-- If not directly inspectable via MCP, ask the user to check
```

### 3d. UI Display Check (when applicable)

```lua
-- Check ScreenGui presence inside PlayerGui
local player = game.Players:GetPlayers()[1]
if player then
    local gui = player:FindFirstChild("PlayerGui")
    if gui then
        for _, sg in gui:GetChildren() do
            if sg:IsA("ScreenGui") then
                print("ScreenGui:", sg.Name, "Enabled:", sg.Enabled)
            end
        end
    end
end
```

---

## Gate 4: Change Impact Check

### Dependent Modules

Search with Grep for other files calling `require()` on any modified file to check for breaking changes.

```
Example: when modifying LevelConfig.luau
→ Grep for "LevelConfig" across all files
→ Confirm all callers remain compatible with the updated API
```

### Initialization Order

When adding or modifying services, confirm that initialization order in `main.server.luau` and `main.client.luau` satisfies dependencies.

---

## When Each Gate Applies

| Scenario | Required Gates |
|----------|----------------|
| New `.luau` file created | Gate 1 + 2 + 3a + 4 |
| Existing `.luau` file edited | Gate 1 + 2 + 4 |
| `remotes.luau` modified | Gate 1 + 2 + 3b + 4 |
| UI component modified | Gate 1 + 2 + 3d |
| Final completion | Gate 1 + 2 + 3 (all) + 4 |

---

## Common Luau Pitfalls (from Past Bugs)

1. **Type annotation on table property** → Use cast syntax `:: Type` or omit
2. **Method chaining on function return value** → Split into a temporary variable
3. **Mixing boolean and string types** → Choose a consistent type (e.g., `""` / `"completed"`)
4. **Missing error handling on `InvokeServer`** → Always wrap in `pcall`
5. **Non-atomic coin updates** → Use `DataStoreManager.transaction`
6. **Unreleased locks** → Use `pcall` + finally-style cleanup
7. **Missing cleanup on Character destruction** → Disconnect via `.Destroying`
