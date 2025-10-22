import json
from datetime import datetime

def create_tables():
    """Create SQL statements for table creation."""
    return '''
-- Drop tables if they exist
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

-- Create users table
CREATE TABLE users (
    id VARCHAR(24) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Create categories table
CREATE TABLE categories (
    id VARCHAR(24) PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- Create products table
CREATE TABLE products (
    id VARCHAR(24) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    category_id VARCHAR(24) REFERENCES categories(id),
    stock INTEGER NOT NULL
);

-- Create orders table
CREATE TABLE orders (
    id VARCHAR(24) PRIMARY KEY,
    user_id VARCHAR(24) REFERENCES users(id),
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) NOT NULL,
    order_date TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Create order_items table
CREATE TABLE order_items (
    order_id VARCHAR(24) REFERENCES orders(id),
    product_id VARCHAR(24) REFERENCES products(id),
    PRIMARY KEY (order_id, product_id)
);

-- Create reviews table
CREATE TABLE reviews (
    id VARCHAR(24) PRIMARY KEY,
    product_id VARCHAR(24) REFERENCES products(id),
    user_id VARCHAR(24) REFERENCES users(id),
    rating INTEGER CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);
'''

def format_value(value):
    """Format values for SQL insertion."""
    if value is None:
        return 'NULL'
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, dict):
        if '$oid' in value:
            return f"'{value['$oid']}'"
        elif '$date' in value:
            return f"'{value['$date']}'"
    return f"'{str(value).replace(chr(39), chr(39)+chr(39))}'"

def generate_insert_statement(table_name, columns, values):
    """Generate an INSERT statement."""
    columns_str = ', '.join(columns)
    values_str = ', '.join(values)
    return f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str});"

def convert_mongo_to_postgres(mongo_data):
    """Convert MongoDB data to PostgreSQL statements."""
    sql_statements = [create_tables()]
    
    # Insert users
    for user in mongo_data['users']:
        values = [
            format_value(user['_id']),
            format_value(user['name']),
            format_value(user['email']),
            format_value(user['created_at'])
        ]
        sql_statements.append(generate_insert_statement('users', 
            ['id', 'name', 'email', 'created_at'], values))

    # Insert categories
    for category in mongo_data['categories']:
        values = [
            format_value(category['_id']),
            format_value(category['name'])
        ]
        sql_statements.append(generate_insert_statement('categories',
            ['id', 'name'], values))

    # Insert products
    for product in mongo_data['products']:
        values = [
            format_value(product['_id']),
            format_value(product['name']),
            format_value(product['price']),
            format_value(product['category_id']),
            format_value(product['stock'])
        ]
        sql_statements.append(generate_insert_statement('products',
            ['id', 'name', 'price', 'category_id', 'stock'], values))

    # Insert orders and order_items
    for order in mongo_data['orders']:
        # Insert order
        values = [
            format_value(order['_id']),
            format_value(order['user_id']),
            format_value(order['total_amount']),
            format_value(order['status']),
            format_value(order['order_date'])
        ]
        sql_statements.append(generate_insert_statement('orders',
            ['id', 'user_id', 'total_amount', 'status', 'order_date'], values))
        
        # Insert order_items
        for product_id in order['product_ids']:
            values = [
                format_value(order['_id']),
                format_value(product_id)
            ]
            sql_statements.append(generate_insert_statement('order_items',
                ['order_id', 'product_id'], values))

    # Insert reviews
    for review in mongo_data['reviews']:
        values = [
            format_value(review['_id']),
            format_value(review['product_id']),
            format_value(review['user_id']),
            format_value(review['rating']),
            format_value(review['comment']),
            format_value(review['created_at'])
        ]
        sql_statements.append(generate_insert_statement('reviews',
            ['id', 'product_id', 'user_id', 'rating', 'comment', 'created_at'], values))

    return '\n'.join(sql_statements)

def main():
    # Read MongoDB JSON file
    with open('sample_mongo.json', 'r') as file:
        mongo_data = json.load(file)

    # Convert to PostgreSQL statements
    postgres_sql = convert_mongo_to_postgres(mongo_data)

    # Write to SQL file
    with open('postgres_import.sql', 'w') as file:
        file.write(postgres_sql)

if __name__ == "__main__":
    main()