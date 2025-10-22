import json
from datetime import datetime

def create_tables():
    """Create SQL statements for table creation."""
    return '''
-- Drop tables if they exist
DROP TABLE IF EXISTS websockets_statistics_entries;
DROP TABLE IF EXISTS subscription_items;
DROP TABLE IF EXISTS subscriptions;
DROP TABLE IF EXISTS personal_access_tokens;
DROP TABLE IF EXISTS password_resets;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS migrations;
DROP TABLE IF EXISTS jobs;
DROP TABLE IF EXISTS failed_jobs;
DROP TABLE IF EXISTS users;

-- Create users table
CREATE TABLE users (
    id BIGINT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    email_verified_at TIMESTAMP WITH TIME ZONE,
    password VARCHAR(255) NOT NULL,
    remember_token VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    stripe_id VARCHAR(255),
    pm_type VARCHAR(255),
    pm_last_four VARCHAR(4),
    trial_ends_at TIMESTAMP WITH TIME ZONE
);

-- Create failed_jobs table
CREATE TABLE failed_jobs (
    id UUID PRIMARY KEY,
    uuid UUID NOT NULL UNIQUE,
    connection TEXT NOT NULL,
    queue TEXT NOT NULL,
    payload TEXT NOT NULL,
    exception TEXT NOT NULL,
    failed_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create jobs table
CREATE TABLE jobs (
    id UUID PRIMARY KEY,
    queue VARCHAR(255) NOT NULL,
    payload TEXT NOT NULL,
    attempts SMALLINT NOT NULL,
    reserved_at INTEGER,
    available_at INTEGER,
    created_at INTEGER
);

-- Create migrations table
CREATE TABLE migrations (
    id BIGINT PRIMARY KEY,
    migration VARCHAR(255) NOT NULL,
    batch INTEGER NOT NULL
);

-- Create notifications table
CREATE TABLE notifications (
    id UUID PRIMARY KEY,
    type VARCHAR(255) NOT NULL,
    notifiable_type VARCHAR(255) NOT NULL,
    notifiable_id BIGINT NOT NULL,
    data JSONB NOT NULL,
    read_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create password_resets table
CREATE TABLE password_resets (
    id UUID PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    token VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE
);

-- Create personal_access_tokens table
CREATE TABLE personal_access_tokens (
    id UUID PRIMARY KEY,
    tokenable_type VARCHAR(255) NOT NULL,
    tokenable_id BIGINT NOT NULL,
    name VARCHAR(255) NOT NULL,
    token VARCHAR(64) NOT NULL UNIQUE,
    abilities TEXT[],
    last_used_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create subscriptions table
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    stripe_id VARCHAR(255) NOT NULL,
    stripe_status VARCHAR(255),
    stripe_price VARCHAR(255),
    quantity INTEGER,
    trial_ends_at TIMESTAMP WITH TIME ZONE,
    ends_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create subscription_items table
CREATE TABLE subscription_items (
    id UUID PRIMARY KEY,
    subscription_id VARCHAR(255) NOT NULL,
    stripe_id VARCHAR(255) NOT NULL,
    stripe_product VARCHAR(255) NOT NULL,
    stripe_price VARCHAR(255) NOT NULL,
    quantity INTEGER,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create websockets_statistics_entries table
CREATE TABLE websockets_statistics_entries (
    id UUID PRIMARY KEY,
    app_id VARCHAR(255) NOT NULL,
    peak_connection_count INTEGER,
    websocket_message_count INTEGER,
    api_message_count INTEGER,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create indexes
CREATE INDEX idx_notifications_notifiable ON notifications(notifiable_type, notifiable_id);
CREATE INDEX idx_personal_access_tokens_tokenable ON personal_access_tokens(tokenable_type, tokenable_id);
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
'''

def format_value(value):
    """Format values for SQL insertion."""
    if value is None:
        return 'NULL'
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, list):
        # Handle arrays (like abilities in personal_access_tokens)
        return f"ARRAY{str(value)}".replace('[', '{').replace(']', '}')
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
        columns = ['id', 'name', 'email', 'email_verified_at', 'password', 
                  'remember_token', 'created_at', 'updated_at', 'stripe_id', 
                  'pm_type', 'pm_last_four', 'trial_ends_at']
        values = [format_value(user[col]) for col in [
            '_id', 'name', 'email', 'email_verified_at', 'password',
            'remember_token', 'created_at', 'updated_at', 'stripe_id',
            'pm_type', 'pm_last_four', 'trial_ends_at'
        ]]
        sql_statements.append(generate_insert_statement('users', columns, values))

    # Insert failed_jobs
    for job in mongo_data['failed_jobs']:
        columns = ['id', 'uuid', 'connection', 'queue', 'payload', 'exception', 'failed_at']
        values = [format_value(job[col]) for col in [
            '_id', 'uuid', 'connection', 'queue', 'payload', 'exception', 'failed_at'
        ]]
        sql_statements.append(generate_insert_statement('failed_jobs', columns, values))

    # Insert jobs
    for job in mongo_data['jobs']:
        columns = ['id', 'queue', 'payload', 'attempts', 'reserved_at', 'available_at', 'created_at']
        values = [format_value(job[col]) for col in [
            '_id', 'queue', 'payload', 'attempts', 'reserved_at', 'available_at', 'created_at'
        ]]
        sql_statements.append(generate_insert_statement('jobs', columns, values))

    # Insert migrations
    for migration in mongo_data['migrations']:
        columns = ['id', 'migration', 'batch']
        values = [format_value(migration[col]) for col in ['_id', 'migration', 'batch']]
        sql_statements.append(generate_insert_statement('migrations', columns, values))

    # Insert notifications
    for notification in mongo_data['notifications']:
        columns = ['id', 'type', 'notifiable_type', 'notifiable_id', 'data', 
                  'read_at', 'created_at', 'updated_at']
        values = [
            format_value(notification['_id']),
            format_value(notification['type']),
            format_value(notification['notifiable_type']),
            format_value(notification['notifiable_id']),
            f"'{json.dumps(notification['data'])}'",
            format_value(notification['read_at']),
            format_value(notification['created_at']),
            format_value(notification['updated_at'])
        ]
        sql_statements.append(generate_insert_statement('notifications', columns, values))

    # Insert password_resets
    for reset in mongo_data['password_resets']:
        columns = ['id', 'email', 'token', 'created_at']
        values = [format_value(reset[col]) for col in ['_id', 'email', 'token', 'created_at']]
        sql_statements.append(generate_insert_statement('password_resets', columns, values))

    # Insert personal_access_tokens
    for token in mongo_data['personal_access_tokens']:
        columns = ['id', 'tokenable_type', 'tokenable_id', 'name', 'token', 
                  'abilities', 'last_used_at', 'created_at', 'updated_at']
        values = [format_value(token[col]) for col in [
            '_id', 'tokenable_type', 'tokenable_id', 'name', 'token',
            'abilities', 'last_used_at', 'created_at', 'updated_at'
        ]]
        sql_statements.append(generate_insert_statement('personal_access_tokens', columns, values))

    # Insert subscriptions
    for sub in mongo_data['subscriptions']:
        columns = ['id', 'user_id', 'name', 'stripe_id', 'stripe_status', 
                  'stripe_price', 'quantity', 'trial_ends_at', 'ends_at', 
                  'created_at', 'updated_at']
        values = [format_value(sub[col]) for col in [
            '_id', 'user_id', 'name', 'stripe_id', 'stripe_status',
            'stripe_price', 'quantity', 'trial_ends_at', 'ends_at',
            'created_at', 'updated_at'
        ]]
        sql_statements.append(generate_insert_statement('subscriptions', columns, values))

    # Insert subscription_items
    for item in mongo_data['subscription_items']:
        columns = ['id', 'subscription_id', 'stripe_id', 'stripe_product', 
                  'stripe_price', 'quantity', 'created_at', 'updated_at']
        values = [format_value(item[col]) for col in [
            '_id', 'subscription_id', 'stripe_id', 'stripe_product',
            'stripe_price', 'quantity', 'created_at', 'updated_at'
        ]]
        sql_statements.append(generate_insert_statement('subscription_items', columns, values))

    # Insert websockets_statistics_entries
    for entry in mongo_data['websockets_statistics_entries']:
        columns = ['id', 'app_id', 'peak_connection_count', 'websocket_message_count', 
                  'api_message_count', 'created_at', 'updated_at']
        values = [format_value(entry[col]) for col in [
            '_id', 'app_id', 'peak_connection_count', 'websocket_message_count',
            'api_message_count', 'created_at', 'updated_at'
        ]]
        sql_statements.append(generate_insert_statement('websockets_statistics_entries', columns, values))

    return '\n'.join(sql_statements)

def main():
    # Read MongoDB JSON file
    with open('bravo_mongo_dummy.json', 'r') as file:
        mongo_data = json.load(file)

    # Convert to PostgreSQL statements
    postgres_sql = convert_mongo_to_postgres(mongo_data)

    # Write to SQL file
    with open('bravo_postgres_import.sql', 'w') as file:
        file.write(postgres_sql)

if __name__ == "__main__":
    main()