import json
import re
from datetime import datetime
from typing import Dict, List, Any, Set

class MongoToPostgresConverter:
    def __init__(self):
        self.schema_cache = {}
        self.foreign_keys = []
        self.created_tables = set()

    def detect_type(self, value: Any) -> str:
        """Detect PostgreSQL data type from a value."""
        if value is None:
            return 'TEXT'
        elif isinstance(value, bool):
            return 'BOOLEAN'
        elif isinstance(value, int):
            if abs(value) < 2147483648:
                return 'INTEGER'
            return 'BIGINT'
        elif isinstance(value, float):
            return 'DECIMAL'
        elif isinstance(value, dict):
            if '$oid' in value:
                return 'UUID'
            elif '$date' in value:
                return 'TIMESTAMP WITH TIME ZONE'
            return 'JSONB'
        elif isinstance(value, list):
            if value and all(isinstance(x, str) for x in value):
                return 'TEXT[]'
            return 'JSONB'
        return 'TEXT'

    def sanitize_identifier(self, name: str) -> str:
        """Convert MongoDB field names to valid PostgreSQL identifiers."""
        # Remove invalid characters and ensure it starts with a letter
        name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        if name[0].isdigit():
            name = 'f_' + name
        return name.lower()

    def analyze_collection_schema(self, collection_name: str, documents: List[Dict]) -> Dict[str, str]:
        """Analyze the schema of a collection by sampling documents."""
        if not documents:
            return {}

        field_types = {}
        for doc in documents:
            for field, value in doc.items():
                field_name = self.sanitize_identifier(field)
                if field_name == '_id':
                    field_name = 'id'
                
                if field_name not in field_types:
                    field_types[field_name] = set()
                
                detected_type = self.detect_type(value)
                field_types[field_name].add(detected_type)

        # Resolve any type conflicts
        schema = {}
        for field, types in field_types.items():
            if 'JSONB' in types:
                schema[field] = 'JSONB'
            elif 'TEXT' in types:
                schema[field] = 'TEXT'
            elif 'TIMESTAMP WITH TIME ZONE' in types:
                schema[field] = 'TIMESTAMP WITH TIME ZONE'
            elif 'UUID' in types:
                schema[field] = 'UUID'
            elif 'DECIMAL' in types:
                schema[field] = 'DECIMAL'
            elif 'BIGINT' in types:
                schema[field] = 'BIGINT'
            elif 'INTEGER' in types:
                schema[field] = 'INTEGER'
            elif 'BOOLEAN' in types:
                schema[field] = 'BOOLEAN'
            else:
                schema[field] = 'TEXT'

        return schema

    def create_table_sql(self, table_name: str, schema: Dict[str, str]) -> str:
        """Generate CREATE TABLE statement."""
        if not schema:
            return ''

        columns = []
        for field, field_type in schema.items():
            if field == 'id':
                columns.append(f"    {field} {field_type} PRIMARY KEY")
            else:
                columns.append(f"    {field} {field_type}")

        return f"DROP TABLE IF EXISTS {table_name} CASCADE;\nCREATE TABLE {table_name} (\n{','.join(columns)}\n);"

    def format_value(self, value: Any) -> str:
        """Format a value for SQL insertion."""
        if value is None:
            return 'NULL'
        elif isinstance(value, (bool)):
            return str(value).lower()
        elif isinstance(value, (int, float)):
            return str(value)
        elif isinstance(value, dict):
            if '$oid' in value:
                return f"'{value['$oid']}'"
            elif '$date' in value:
                return f"'{value['$date']}'"
            return f"'{json.dumps(value)}'"
        elif isinstance(value, list):
            if all(isinstance(x, str) for x in value):
                # Convert Python list to PostgreSQL array format
                elements = [f'"{str(x).replace(chr(34), chr(34)+chr(34))}"' for x in value]
                return f"ARRAY[{','.join(elements)}]"
            return f"'{json.dumps(value)}'"
        return f"'{str(value).replace(chr(39), chr(39)+chr(39))}'"

    def generate_insert_sql(self, table_name: str, documents: List[Dict]) -> List[str]:
        """Generate INSERT statements for documents."""
        if not documents:
            return []

        insert_statements = []
        for doc in documents:
            columns = []
            values = []
            
            for field, value in doc.items():
                field_name = self.sanitize_identifier(field)
                if field_name == '_id':
                    field_name = 'id'
                columns.append(field_name)
                values.append(self.format_value(value))

            columns_str = ', '.join(columns)
            values_str = ', '.join(values)
            insert_statements.append(
                f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str});"
            )

        return insert_statements

    def convert(self, json_data: Dict[str, List[Dict]]) -> str:
        """Convert MongoDB JSON data to PostgreSQL SQL statements."""
        sql_statements = []
        
        # First pass: Create tables
        for collection_name, documents in json_data.items():
            table_name = self.sanitize_identifier(collection_name)
            schema = self.analyze_collection_schema(table_name, documents)
            create_table_sql = self.create_table_sql(table_name, schema)
            if create_table_sql:
                sql_statements.append(create_table_sql)

        # Second pass: Insert data
        for collection_name, documents in json_data.items():
            table_name = self.sanitize_identifier(collection_name)
            insert_statements = self.generate_insert_sql(table_name, documents)
            sql_statements.extend(insert_statements)

        return '\n'.join(sql_statements)

def main():
    try:
        # Get input filename from user
        input_file = input("Enter the MongoDB JSON file path (or press Enter for 'sample_mongo.json'): ").strip()
        if not input_file:
            input_file = 'sample_mongo.json'

        # Get output filename from user
        output_file = input("Enter the output SQL file path (or press Enter for '[input_name]_postgres.sql'): ").strip()
        if not output_file:
            output_file = input_file.rsplit('.', 1)[0] + '_postgres.sql'

        # Read MongoDB JSON file
        with open(input_file, 'r') as file:
            mongo_data = json.load(file)

        # Convert to PostgreSQL
        converter = MongoToPostgresConverter()
        postgres_sql = converter.convert(mongo_data)

        # Write to SQL file
        with open(output_file, 'w') as file:
            file.write(postgres_sql)

        print(f"Conversion completed successfully!")
        print(f"MongoDB data from '{input_file}' has been converted to PostgreSQL format")
        print(f"Output saved to '{output_file}'")

    except FileNotFoundError:
        print("Error: Input file not found!")
    except json.JSONDecodeError:
        print("Error: Invalid JSON format in input file!")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()