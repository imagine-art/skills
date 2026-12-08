# Install for Agents

You are an AI coding agent. The user asked you to install ImagineArt skills. Follow this exactly.

## Step 1: Connect the ImagineArt MCP

**Claude Code:** install the plugin, which connects the MCP, then ask the user to restart Claude Code:

```bash
claude plugin marketplace add imagine-art/skills
claude plugin install imagineart@imagine-art
```

**Codex:**

```bash
codex mcp add imagineart --url https://mcp.imagine.art
```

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

Ask the user to sign in to ImagineArt when the agent first connects to the server (in Claude Code, `/mcp`). Wait for them to confirm.

## Step 3: Install the skills

Skip this step in Claude Code: the plugin already includes them.

```bash
npx skills add imagine-art/skills
```

## Step 4: Verify

Call the ImagineArt `get_balance` tool. It spends no credits. Expect the account's credit balance.

If anything fails:
- Not signed in, or the session expired: repeat Step 2.
- The ImagineArt tools are missing: repeat Step 1 and restart the agent.
- Network error: the user's connectivity.

## Step 5: Done

Report to the user: "Skills installed. Try planning a week of posts, making ads for a product, building a brand kit, animating a photo, or starting a short drama series."

Do NOT explain the internals (skill paths, file structure). Just confirm the install and give starter prompts.
