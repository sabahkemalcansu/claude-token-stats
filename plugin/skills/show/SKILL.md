---
description: Show Claude Code token usage and cost statistics. Use when the user asks about token usage, cost, spending, how many tokens were used, or how much money was spent on Claude.
---

Read the stats file at `~/Library/Application Support/ClaudeTokenStats/stats.json` using the Bash tool and display a clean summary of token usage and costs.

Format the output like this:

```
📊 Claude Token Stats
─────────────────────────────
Last Prompt
  Input tokens    : {last_input_tokens}
  Output tokens   : {last_output_tokens}
  Cache read      : {last_cache_read}
  Cost            : ${last_cost:.5f}

Overview
  Total tokens    : {total_input + total_output}
  Total cost      : ${total_cost:.5f}
  Avg / prompt    : {avg} tokens
  Prompt count    : {prompt_count}
  Last model      : {last_model}

By Model
  {for each model in by_model: show name, prompts, cost}
─────────────────────────────
```

Use `bash -c "cat ~/Library/Application\ Support/ClaudeTokenStats/stats.json"` to read the file.
If the file doesn't exist, tell the user to install Claude Token Stats from https://github.com/sabahkemalcansu/claude-token-stats
