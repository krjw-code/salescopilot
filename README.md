# Sales Copilot

An Azure Function that enables natural language queries against a Snowflake sales database using Azure OpenAI.

## Overview

This function allows users to ask questions about sales data in plain English. It:
1. Converts natural language queries to SQL using Azure OpenAI
2. Executes the SQL against a Snowflake database
3. Returns a natural language summary of the results

## Example

**Query:** "What were the total sales for last month?"

**Response:** "Total sales for last month were $125,430 across 342 transactions..."

## API Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/nlptosflakeaz` | Process natural language query |

## Request Format

```json
{
  "query": "Show me the top 5 customers by total sales"
}
```

## Response

Returns a natural language summary of the query results.

## Database Schema

The function queries a `SALESDB` table with the following columns:
- `SALEID` - Unique sale identifier
- `CUSTOMERTYPE` - Type of customer
- `CUSTOMERNAME` - Customer name
- `PRODUCT` - Product sold
- `QUANTITY` - Quantity sold
- `UNITPRICE_$` - Price per unit
- `TOTALPRICE_$` - Total sale amount
- `SALEDATE` - Date of sale

## Quick Start

### Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Azure OpenAI resource
- Snowflake account with sales data

### Setup

1. Clone the repository
2. Create virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `local.settings.json` from template:
```bash
cp local.settings.template.json local.settings.json
# Edit with your credentials
```

5. Run locally:
```bash
func start
```

### Test

```bash
curl -X POST http://localhost:7071/api/nlptosflakeaz \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the total sales by product?"}'
```

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | Yes |
| `AZURE_OPENAI_KEY` | Azure OpenAI API key | Yes |
| `SNOWFLAKE_ACCOUNT` | Snowflake account identifier | Yes |
| `SNOWFLAKE_USER` | Snowflake username | Yes |
| `SNOWFLAKE_PASSWORD` | Snowflake password | Yes |
| `SNOWFLAKE_WAREHOUSE` | Snowflake warehouse name | Yes |
| `SNOWFLAKE_DATABASE` | Snowflake database name | Yes |
| `SNOWFLAKE_SCHEMA` | Snowflake schema name | Yes |

## Architecture

```
User Query (Natural Language)
        │
        ▼
┌───────────────────┐
│  Azure Function   │
│  (nlptosflakeaz)  │
└────────┬──────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│ Azure  │ │Snowflake │
│ OpenAI │ │ Database │
└────────┘ └──────────┘
    │            │
    └────┬───────┘
         ▼
  Natural Language
     Response
```

## License

MIT
