DROP TABLE IF EXISTS users_noindex;
DROP TABLE IF EXISTS users_indexed;

CREATE TABLE users_noindex (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    age INTEGER,
    city VARCHAR(100)
);

CREATE TABLE users_indexed (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    age INTEGER,
    city VARCHAR(100)
);

CREATE INDEX idx_users_indexed_email ON users_indexed(email);
