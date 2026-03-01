---
name: <employer>
url: https://developers.<employer>.com/mcp
type: remote
auth: oauth
description: <employer> CRM integration (beta)
tags: [<employer>, crm, oauth]
---

# <employer> MCP

Official <employer> server for CRM data access.

⚠️ **Beta** - Public beta, subject to beta terms.

## Installation

```jsonc
{
  "mcp": {
    "<employer>": {
      "type": "remote",
      "url": "https://api.<employer>.com/mcp",
      "oauth": {}
    }
  }
}
```

## Setup

```bash
opencode mcp auth <employer>
```

Requires <employer> app with MCP server enabled.

## Usage

"Query <employer> CRM data using <employer> MCP"

"Create a contact in <employer> with <employer>"

## Features

- Access CRM data (contacts, deals, companies)
- Object metadata retrieval
- CRUD operations on records
- Integration with Smart CRM

## Links

- [Docs](https://developers.<employer>.com/mcp)
- [Integration guide](https://developers.<employer>.com/docs/apps/developer-platform/build-apps/integrate-with-<employer>-mcp-server)
