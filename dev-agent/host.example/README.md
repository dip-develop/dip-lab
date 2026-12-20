# Host overlays (home PC, VPS)

The shared agent config is the same on both hosts. Put what differs in `dev-agent/data/host/`.
That directory is gitignored, so each host keeps its own copy and git never carries it.

Setup on a host:

1. `mkdir -p dev-agent/data/host` (setup.sh does this too).
2. Copy the templates you need from this folder into `dev-agent/data/host/`, dropping the `.example` suffix.
3. Set the host label in `dev-agent/.env`: `DEV_AGENT_HOST=pc` or `DEV_AGENT_HOST=vps`.
4. Start: `./manager.sh restart dev-agent`. The merge runs at container start, so a restart is enough after editing an overlay. Only a change to `.env` or compose needs `./manager.sh update dev-agent`.

Files in `data/host/`:

- `mcp.jsonc`: extra MCP servers for opencode. Only the `mcp` key is read here.
- `provider.jsonc`: a provider for opencode, for example a local model. Only the `provider` key is read here.
- `pi.json`: extra MCP servers for pi, in pi's `mcpServers` format.

Overlays merge on top of the shared files. An overlay can add or replace an entry, but it cannot remove a shared one.

## PC only: local LLM (llama-server)

The container reaches the host through `host.docker.internal`, which is not defined by default on Linux. Add
`docker-compose.override.yml.example` as `dev-agent/docker-compose.override.yml` (gitignored) to define it.
`llama-server` must listen on an address the container can reach: the docker bridge address or `0.0.0.0`
with a firewall rule for the bridge. A listener on `127.0.0.1` is not reachable from the container.
Check the `provider.jsonc` format against the opencode docs on first run, and use the model id that
`/v1/models` on llama-server reports.

The VPS has none of these files. Its agents use the session model, as they do on the PC, because no agent pins a model.
