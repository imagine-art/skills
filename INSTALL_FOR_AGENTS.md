# Install for Agents

You are an AI coding agent. The user asked you to install ImagineArt skills. Follow this exactly.

## Step 1: Connect the ImagineArt MCP

**Claude Code:** install the plugin, which connects the MCP, then ask the user to restart Claude Code:

```bash
claude plugin marketplace add imagine-art/skills
claude plugin install imagineart@imagine-art
```

**Codex:** tell the user their browser will open to sign in to ImagineArt, then run this and wait for it to finish:

```bash
npx -y imagineart install codex
```

Do not use `codex mcp add` with the server URL: Codex refuses the sign-in. If `codex mcp list` shows an `imagineart` entry with that URL, remove it with `codex mcp remove imagineart`. Codex loads the ImagineArt tools when it restarts, so finish Step 3, then ask the user to restart Codex before Step 4.

**Cursor:** add this server to `~/.cursor/mcp.json`, keeping any servers already there:

```json
{
  "mcpServers": {
    "imagineart": {
      "type": "http",
      "url": "https://mcp.imagine.art"
    }
  }
}
```

## Step 2: Sign in

Skip this step in Codex: the user signed in during Step 1.

Ask the user to sign in to ImagineArt when the agent first connects to the server (in Claude Code, `/mcp`). Wait for them to confirm.

## Step 3: Install the skills

Skip this step in Claude Code: the plugin already includes them.

```bash
npx skills add imagine-art/skills
```

## Step 4: Verify

Call the ImagineArt `get_balance` tool. It spends no credits. Expect the account's credit balance.

If anything fails:
- Not signed in, or the session expired: repeat Step 2 (in Codex, Step 1).
- The ImagineArt tools are missing: repeat Step 1 and restart the agent.
- Network error: the user's connectivity.

## Step 5: Done

Report to the user: "Skills installed. Try planning a week of posts, making ads for a product, building a brand kit, animating a photo, or starting a short drama series."

Do NOT explain the internals (skill paths, file structure). Just confirm the install and give starter prompts.
