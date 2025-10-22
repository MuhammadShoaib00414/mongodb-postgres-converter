# MongoDB to PostgreSQL Converter

A powerful and flexible tool to convert MongoDB JSON exports into PostgreSQL-compatible SQL files.

## Features

- Automatic schema detection
- Smart data type conversion
- Handles nested documents and arrays
- Preserves relationships between collections
- Supports various MongoDB data types
- Creates proper PostgreSQL tables with appropriate data types

## Supported Conversions

- MongoDB ObjectId → UUID
- ISODate → TIMESTAMP WITH TIME ZONE
- Nested Objects → JSONB
- Arrays → TEXT[] or JSONB
- Numbers → INTEGER/BIGINT/DECIMAL
- Strings → TEXT
- Booleans → BOOLEAN

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/mongodb-postgres-converter.git

# Navigate to the project directory
cd mongodb-postgres-converter

# Optional: Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Usage

1. Run the converter:
```bash
python generic_mongo_to_postgres.py
```

2. When prompted:
   - Enter the path to your MongoDB JSON file
   - Enter the desired output SQL file path (or press Enter for default)

3. Import the generated SQL file into PostgreSQL:
   - Open pgAdmin
   - Connect to your PostgreSQL server
   - Create a new database (if needed)
   - Open the Query Tool
   - Load and execute the generated SQL file

## Example

Input MongoDB JSON structure:
```json
{
  "users": [
    {
      "_id": { "$oid": "507f1f77bcf86cd799439011" },
      "name": "John Doe",
      "created_at": { "$date": "2025-01-01T00:00:00Z" }
    }
  ]
}
```

Generated PostgreSQL SQL:
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    name TEXT,
    created_at TIMESTAMP WITH TIME ZONE
);

INSERT INTO users (id, name, created_at) 
VALUES ('507f1f77bcf86cd799439011', 'John Doe', '2025-01-01T00:00:00Z');
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

[Your Name]

## Acknowledgments

- MongoDB documentation
- PostgreSQL documentation
- Python community