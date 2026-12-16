-- who made it
CREATE TABLE IF NOT EXISTS manufacturer (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    manufacturer_name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- is it dickens village or a snow village etc
CREATE TABLE IF NOT EXISTS collection (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    collection_name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- is it a tree, figure or a house etc
CREATE TABLE IF NOT EXISTS category (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- bin information
CREATE TABLE IF NOT EXISTS bin (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bin_no NUMERIC UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- location of rooms
CREATE TABLE IF NOT EXISTS location (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    location_name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- items information
CREATE TABLE IF NOT EXISTS item (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    manufacturer_id INT,
    CONSTRAINT fk_manufacturer_id
        FOREIGN KEY (manufacturer_id) REFERENCES manufacturer(id)
        ON DELETE CASCADE,

    collection_id INT,
    CONSTRAINT fk_collection_id
        FOREIGN KEY (collection_id) REFERENCES collection(id)
        ON DELETE CASCADE,

    category_id INT,
    CONSTRAINT fk_category_id
        FOREIGN KEY (category_id) REFERENCES category(id)
        ON DELETE CASCADE,

    bin_id INT,
    CONSTRAINT fk_bin_id
        FOREIGN KEY (bin_id) REFERENCES bin(id)
        ON DELETE CASCADE,

    location_id INT,
    CONSTRAINT fk_location_id
        FOREIGN KEY (location_id) REFERENCES location(id)
        ON DELETE CASCADE,

    sku TEXT,
    item_name TEXT,
    full_set VARCHAR(100),
    org_total_no NUMERIC,
    actual_total_no NUMERIC,
    total_missing_no NUMERIC,
    price NUMERIC,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- how the houses were decorated every year
CREATE TABLE IF NOT EXISTS themes (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id INT,
    CONSTRAINT fk_category_id
        FOREIGN KEY (category_id) REFERENCES category(id)
        ON DELETE CASCADE,

    item_id INT,
    CONSTRAINT fk_item_id
        FOREIGN KEY (item_id) REFERENCES item(id)
        ON DELETE CASCADE,

    bin_id INT,
    CONSTRAINT fk_bin_id
        FOREIGN KEY (bin_id) REFERENCES bin(id)
        ON DELETE CASCADE,

    location_id INT,
    CONSTRAINT fk_location_id
        FOREIGN KEY (location_id) REFERENCES location(id)
        ON DELETE CASCADE,

    manufacturer_id INT,
    CONSTRAINT fk_manufacturer_id
        FOREIGN KEY (manufacturer_id) REFERENCES manufacturer(id)
        ON DELETE CASCADE,

    collection_id INT,
    CONSTRAINT fk_collection_id
        FOREIGN KEY (collection_id) REFERENCES collection(id)
        ON DELETE CASCADE,

    line_no NUMERIC,
    theme_name TEXT,
    theme_year SMALLINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);