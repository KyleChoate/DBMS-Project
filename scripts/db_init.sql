/*============================================================
* NAME: Kyle Choate
* ASSIGN: Project (final)
* COURSE: CPSC 321, Fall 2026
* DESC: Initialize the book collection database
*============================================================*/

-- Clears existing tables
DROP TABLE IF EXISTS installment;
DROP TABLE IF EXISTS series;
DROP TABLE IF EXISTS checkout;
DROP TABLE IF EXISTS item;
DROP TABLE IF EXISTS print;
DROP TABLE IF EXISTS classification;
DROP TABLE IF EXISTS parent_category;
DROP TABLE IF EXISTS publication_contributor;
DROP TABLE IF EXISTS work_contributor;
DROP TABLE IF EXISTS category_association;
DROP TABLE IF EXISTS publication;
DROP TABLE IF EXISTS account;
DROP TABLE IF EXISTS work;
DROP TABLE IF EXISTS category;
DROP TABLE IF EXISTS person;
DROP FUNCTION IF EXISTS insert_publication;
DROP FUNCTION IF EXISTS insert_item;
DROP FUNCTION IF EXISTS insert_work;
DROP PROCEDURE IF EXISTS insert_print;
DROP FUNCTION IF EXISTS insert_series;
DROP PROCEDURE IF EXISTS insert_installment;

CREATE TABLE publication
(
    publication_id      INT         GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    media_name          TEXT        NOT NULL,
    isbn                VARCHAR(13) UNIQUE, -- Store no hyphens in ISBN. Some books pre-date ISBN. ISBN 10/13 both supported
    media_type          TEXT,
    publisher_name      TEXT,
    publishing_year     INT,
    edition             INT,
    publisher_city      TEXT,
    primary_language    TEXT,
    page_count          INT
);

CREATE TABLE item
(
    item_id         INT     GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    publication_id  INT     NOT NULL,
    location        TEXT, 
    condition       TEXT,
    notes           TEXT,
    date_acquired   DATE,
    acquired_from   TEXT,
    FOREIGN KEY (publication_id) REFERENCES publication(publication_id)
);

CREATE TABLE account
(
    zag_id          INT          NOT NULL,
    password_hash   TEXT         NOT NULL, -- Note: Python should handle hashing/salting
    email           VARCHAR(320) NOT NULL   UNIQUE, -- Internet standards limit address length at 320 chars
    name            TEXT         NOT NULL,
    PRIMARY KEY (zag_id)
);

CREATE TABLE checkout
(
    checkout_id     INT     GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    item_id         INT     NOT NULL,
    zag_id          INT     NOT NULL,
    checkout_date   DATE    NOT NULL,
    due_date        DATE    NOT NULL,
    return_date     DATE,
    FOREIGN KEY (item_id) REFERENCES item(item_id),
    FOREIGN KEY (zag_id) REFERENCES account(zag_id),
    CONSTRAINT valid_due_date CHECK (checkout_date < due_date),
    CONSTRAINT valid_return_date CHECK (return_date IS NULL OR checkout_date <= return_date)
    -- Python will check if a book is already checked out
);

CREATE TABLE work
(
    work_id     INT     GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    work_name   TEXT    NOT NULL,
    description TEXT
);

CREATE TABLE print
(
    publication_id  INT     NOT NULL,
    work_id         INT     NOT NULL,
    PRIMARY KEY (publication_id, work_id),
    FOREIGN KEY (publication_id) REFERENCES publication(publication_id),
    FOREIGN KEY (work_id) REFERENCES work(work_id)
);


CREATE TABLE category
(
    category_name TEXT NOT NULL, 
    description TEXT,
    PRIMARY KEY (category_name)
);


CREATE TABLE classification
(
    category_name   TEXT  NOT NULL, 
    work_id             INT NOT NULL,
    PRIMARY KEY (category_name, work_id),
    FOREIGN KEY (work_id) REFERENCES work(work_id),
    FOREIGN KEY (category_name) REFERENCES category(category_name)
);


CREATE TABLE parent_category
(
    parent_name TEXT    NOT NULL, 
    child_name  TEXT    NOT NULL,
    PRIMARY KEY (parent_name, child_name),
    FOREIGN KEY (parent_name) REFERENCES category(category_name),
    FOREIGN KEY (child_name) REFERENCES category(category_name)
);



CREATE TABLE person
(
    person_id       INT     GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    primary_name    TEXT    NOT NULL    UNIQUE,
    biography       TEXT,
    birth_year      INT,
    death_year      INT,
    CONSTRAINT appropriate_death_year CHECK (death_year IS NULL OR birth_year IS NULL OR death_year >= birth_year)
);


CREATE TABLE publication_contributor
(
    publication_contributor_name    TEXT    NOT NULL,
    publication_id                  INT     NOT NULL,
    person_id                       INT     NOT NULL,
    role                            VARCHAR NOT NULL,
    PRIMARY KEY (publication_contributor_name, publication_id, person_id),
    FOREIGN KEY (publication_id) REFERENCES publication(publication_id),
    FOREIGN KEY (person_id) REFERENCES person(person_id)
);


CREATE TABLE work_contributor
(
    work_contributor_name   TEXT    NOT NULL,
    work_id                 INT     NOT NULL,
    person_id               INT     NOT NULL,
    role                    VARCHAR NOT NULL,
    PRIMARY KEY (work_contributor_name, work_id, person_id),
    FOREIGN KEY (work_id) REFERENCES work(work_id),
    FOREIGN KEY (person_id) REFERENCES person(person_id)
);


CREATE TABLE category_association
(
    category_name TEXT NOT NULL,
    person_id     INT NOT NULL,
    PRIMARY KEY (category_name, person_id),
    FOREIGN KEY (category_name) REFERENCES category(category_name),
    FOREIGN KEY (person_id) REFERENCES person(person_id)
);


CREATE TABLE series
(
    series_id       INT     GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    series_name     TEXT    NOT NULL    UNIQUE
);


CREATE TABLE installment
(
    publication_id  INT     NOT NULL,
    series_id       INT     NOT NULL,
    volume          INT     NOT NULL,
    PRIMARY KEY (publication_id, series_id)
);



/*
I had to do some research about RETURNING to do this
Source: https://www.geeksforgeeks.org/postgresql/returning-in-postgresql/
This is so messy but it works
*/
CREATE FUNCTION insert_publication
(
    media_name          TEXT,
    isbn                VARCHAR(13),
    publisher_name      TEXT,
    publisher_city      TEXT,
    edition             INT,
    publishing_year     INT,
    primary_language    TEXT,
    media_type          TEXT,
    page_count          INT
)
RETURNS INT
LANGUAGE SQL
AS $$
    INSERT INTO publication
    (
        media_name,
        isbn,
        publisher_name,
        publisher_city,
        edition,
        publishing_year,
        primary_language,
        media_type,
        page_count
    )
    VALUES
    (
        media_name,
        isbn,
        publisher_name,
        publisher_city,
        edition,
        publishing_year,
        primary_language,
        media_type,
        page_count
    )
    RETURNING publication_id;
$$;

CREATE FUNCTION insert_item
(
    publication_id  INT
)
RETURNS INT
LANGUAGE SQL
AS $$
    INSERT INTO item
    (
        publication_id
    )
    VALUES
    (
        publication_id
    )
    RETURNING item_id;
$$;

-- work
CREATE FUNCTION insert_work
(
    work_name       TEXT,
    description     TEXT
)
RETURNS INT
LANGUAGE SQL
AS $$
    INSERT INTO work
    (
        work_name,
        description
    )
    VALUES
    (
        work_name,
        description
    )
    RETURNING work_id;
$$;


-- print
CREATE PROCEDURE insert_print
(
    publication_id  INT,
    work_id         INT
)
LANGUAGE SQL
AS $$
    INSERT INTO print
    (
        publication_id,
        work_id
    )
    VALUES
    (
        publication_id,
        work_id
    )
$$;

-- series
CREATE FUNCTION insert_series
(
    series_name       TEXT
)
RETURNS INT
LANGUAGE SQL
AS $$
    INSERT INTO series
    (
        series_name
    )
    VALUES
    (
        series_name
    )
    RETURNING series_id;
$$;

-- installment
CREATE PROCEDURE insert_installment
(
    publication_id  INT,
    series_id       INT,
    volume          INT
)
LANGUAGE SQL
AS $$
    INSERT INTO installment
    (
        publication_id,
        series_id,
        volume
    )
    VALUES
    (
        publication_id,
        series_id,
        volume
    )
$$;

