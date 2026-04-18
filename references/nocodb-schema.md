# NocoDB Schema Reference

## Base: pu5p6vhbkhr23ge

## Core Tables

### Projects (mk2elf2d6gv6nwx)
| Field | Type | Description |
|-------|------|-------------|
| Projeto | text | Project name |
| Status | select | Ativo / Pausado / Standby / Arquivado |
| Prioridade | select | critical / high / medium / low |
| Categoria | text | Category (marketing, dev, ops) |
| Stack | text | Tech stack |
| Dono | text | Owner name |
| Progresso % | number | 0-100 |
| Bloqueador | text | Current blocker |
| Próximo Passo | text | Next action |
| Deadline | date | Target date |
| Receita Mensal | text | Monthly revenue |
| URL | url | Project URL |
| Paperclip ID | text | Linked Paperclip project |

### Features (mjd0pzfk5p93xtj)
| Field | Type | Description |
|-------|------|-------------|
| Feature | text | Feature name |
| Projeto | text | Linked project |
| Status | select | ✅ Funcionando / 🟡 Em andamento / 🔴 Pendente |
| Prioridade | select | critical / high / medium / low |

### Goals (mloe0isws903rom)
| Field | Type | Description |
|-------|------|-------------|
| Meta | text | Goal description |
| Projeto | text | Linked project |
| Status | select | ✅ Concluído / 🟡 Em andamento / 🔴 Pendente |
| KPI | text | Key metric |
| Dono | text | Owner |
| Semana | text | Week reference |
| Deadline | date | Due date |

### AdsIntel (mtjdjrowgerzf9c)
| Field | Type | Description |
|-------|------|-------------|
| Ad Title | text | Ad title |
| Ad Copy | text | Ad copy text |
| Platform | text | Platform source |
| Niche | text | Niche category |
| Date Found | date | When discovered |

### ViralVideos (mhgu2mpwtted874)
| Field | Type | Description |
|-------|------|-------------|
| Title | text | Video title |
| Platform | text | TikTok / Kwai / YouTube |
| Views | number | View count |
| Engagement | number | Engagement rate |

### Changelog (mxogp4qq1apiz9w)
| Field | Type | Description |
|-------|------|-------------|
| Title | text | Event title |
| Type | select | deployed / fixed / added / removed |
| Category | text | Category |
| Description | text | Details |
| Source | text | Who/what triggered |
| Date | date | When |

### Tasks (mn553uwvb12cszw)
| Field | Type | Description |
|-------|------|-------------|
| Title | text | Task name |
| Priority | select | urgent / high / medium / low |
| Status | select | pending / in_progress / done / blocked |
| Assigned To | text | Owner |
| Front | text | Business front |
| Due Date | date | Deadline |
| Notes | text | Additional context |

## API Authentication
- Header: `xc-token: x4t2W9BSXeIFr3go6oNPO3kckCO66-rLr53Map2V`
- Base URL: `http://localhost:8080`

## Query Patterns
```bash
# Filter by status
curl -s "$URL/api/v2/tables/$ID/records?where=(Status,eq,Ativo)" -H "xc-token: $TOKEN"

# Sort by date desc
curl -s "$URL/api/v2/tables/$ID/records?sort=-CreatedAt&limit=10" -H "xc-token: $TOKEN"

# Count records
curl -s "$URL/api/v2/tables/$ID/records?limit=0" -H "xc-token: $TOKEN" | python3 -c "import sys,json;print(json.load(sys.stdin).get('totalRecords',0))"
```
