# Configure the Roblox Open Cloud API key

By default, supply `ROBLOX_OPEN_CLOUD_API_KEY` to the process running `scripts/open_cloud_request.py`. If you need a key, use the [Creator Dashboard](https://create.roblox.com/dashboard/credentials?activeTab=ApiKeysTab) and limit it to the required operations and resources.

## Local execution

From the skill directory, run the following in an interactive Bash or Zsh terminal. Enter the key when prompted. The shell does not echo it or pass it as a command argument.

```bash
(
  set +x
  printf 'Roblox API key: ' >&2
  IFS= read -rs ROBLOX_OPEN_CLOUD_API_KEY || exit 1
  printf '\n' >&2
  export ROBLOX_OPEN_CLOUD_API_KEY
  exec python3 scripts/open_cloud_request.py check
)
```

The subshell exports the key only for this invocation. It does not alter the parent shell's environment. After a successful `check`, use the same block with `introspect` or a documented `request` command in place of `check`. Keep the key out of chat, shell history, command arguments, and version control.

For automation, configure the caller to inject the variable when it starts the helper. No particular launcher, secrets manager, or agent runtime is required.

## Git project with an existing `.env`

When project policy stores the key in the main checkout's ignored `.env`, run from that Git checkout or a linked worktree. Pass the option before `check`, `request`, or `introspect`:

```bash
python3 /path/to/open_cloud_request.py --project-dotenv check
```

The process environment still takes precedence. The helper does not read linked worktree copies of `.env`, look up credentials in unrelated repositories, or use a bare repository as a checkout. It does not execute the contents of `.env`.

## CI or hosted execution

Store the key in the execution platform's secret store and inject it as `ROBLOX_OPEN_CLOUD_API_KEY` only into the trusted step or workload that runs the helper. In [GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets#using-secrets-in-a-workflow), map the secret to the calling step's `env`. Some hosted agents expose setup secrets only during installation; verify that the value reaches the helper during the task. Do not copy a setup-only secret into the workspace to make it persist.

## Verify

Run `check` the same way you intend to run the request, including `--project-dotenv` if your project uses it. The check reports presence without a network request and exits with status 2 if the key is missing. It does not validate the key or its permissions.

Passing the key in an environment variable keeps it out of command arguments. It does not hide it from processes that can inspect that environment. If the caller must not access the raw key, keep the key outside its environment and use an interface that exposes only authorized operations.
