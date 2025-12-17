# JSON to CSV Parser

This project converts structured JSON data into a CSV file.

## Overview

The parser reads an input JSON file named `input.json`. Inside this file, it expects a field called `response`, which must contain an array of objects. Each object in this array represents a row that will be written to the output CSV file.

The result of the parsing process is a file named `output.csv`.

## Input File

### File Name

The input file **must** be named:

```
input.json
```

### Expected Structure

The JSON file must contain a top-level field called `response`, structured as an array of objects:

```json
{
  "response": [
    {
      "id": 1,
      "name": "Item A",
      "status": "active"
    },
    {
      "id": 2,
      "name": "Item B",
      "status": "inactive"
    }
  ]
}
```

* Each object inside the `response` array represents a single CSV row.
* Object keys will be used as CSV headers.

## Output File

### File Name

The generated CSV file will be named:

```
output.csv
```

### Output Rules

* The CSV header is generated from the keys of the objects in the `response` array.
* All objects are expected to share the same structure.
* Missing fields may result in empty CSV values, depending on implementation.

## Example Output

```csv
id,name,status
1,Item A,active
2,Item B,inactive
```

## Notes

* The `response` field is mandatory.
* The parser will fail if `input.json` is missing or malformed.
* Nested objects or arrays inside `response` items are not supported unless explicitly handled by the parser.

Ensure `input.json` is correctly formatted before running the parser.
