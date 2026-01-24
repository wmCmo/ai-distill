# Notion Note Distill with AI

> Using Notion API to convert [Notion's JSON block structure](https://developers.notion.com/reference/block) to LLM-friendly Markdown for [Pipedream](https://pipedream.com/) automation.

- Following Tiago Forte's principles, notes should be discoverable and be useful for your future self.
- Using Notion's webhook, you can generate callout inside your Notion page.

## How to use this project

- Get your [Notion API key](https://www.notion.so/profile/integrations)
- Create `.env` file to store your key with `API_KEY=YOUR_KEY`
- To convert Notion's block (JSON) to Markdown, reference `/json-2-md.py`
- To convert LLM's output back to callout block, `/reference md-2-json.ipynb`
- Prompt for LLM to generate a callout text, reference `/prompt.md`

> JSONs and MDs examples are stored in `/json`
