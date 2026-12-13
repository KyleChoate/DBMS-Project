/*============================================================
* NAME: Kyle Choate
* ASSIGN: Project (final)
* COURSE: CPSC 321, Fall 2026
* DESC: Initialize the book collection database
*============================================================*/

SET CLIENT_ENCODING TO 'UTF8';

-- Exists views, functions, and other things that might depend on tables
DROP FUNCTION IF EXISTS insert_publication;
DROP FUNCTION IF EXISTS insert_item;
DROP FUNCTION IF EXISTS insert_work;
DROP PROCEDURE IF EXISTS insert_print;
DROP FUNCTION IF EXISTS insert_series;
DROP PROCEDURE IF EXISTS insert_installment;
DROP FUNCTION IF EXISTS get_person_names;
DROP FUNCTION IF EXISTS top_people_match_on_name;
DROP MATERIALIZED VIEW IF EXISTS person_names;
DROP PROCEDURE IF EXISTS insert_work_contributor;
DROP PROCEDURE IF EXISTS insert_publication_contributor;
DROP FUNCTION IF EXISTS insert_person;
DROP FUNCTION IF EXISTS insert_category;
DROP FUNCTION IF EXISTS fetch_category;
DROP FUNCTION IF EXISTS get_publication;
DROP PROCEDURE IF EXISTS insert_classification;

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



-- Extensions (yayyy)
/*
Because I am importing existing data that is MESSY, I have
been looking for a convenient non-python way to deal with best-matching
inputs. The last thing I want to deal with is manually finding ways
to match "Bob J. Smith" with "Bob Joe Smith" because there are actual
cases that have stupid differences like that :(
I am aware we did not discuss extensions in class. I did research on this
https://www.postgresql.org/docs/current/pgtrgm.html
*/
CREATE EXTENSION IF NOT EXISTS pg_trgm;


/*
The tables I designed for this project
*/
CREATE TABLE publication
(
    publication_id      INT         GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    media_name          TEXT        NOT NULL,
    isbn                VARCHAR(13), -- Store no hyphens in ISBN. Some books pre-date ISBN. ISBN 10/13 both supported
    media_type          TEXT,
    publisher_name      TEXT,
    publishing_year     INT,
    edition             INT,
    publisher_city      TEXT,
    primary_language    TEXT,
    page_count          INT,
    UNIQUE (isbn, media_type)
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
    category_id     INT     GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    category_name   TEXT    NOT NULL    UNIQUE, 
    description     TEXT
);


CREATE TABLE classification
(
    category_id INT NOT NULL,
    work_id     INT NOT NULL,
    PRIMARY KEY (category_id, work_id),
    FOREIGN KEY (work_id) REFERENCES work(work_id),
    FOREIGN KEY (category_id) REFERENCES category(category_id)
);


CREATE TABLE parent_category
(
    parent_id   INT     NOT NULL, 
    child_id    INT     NOT NULL,
    PRIMARY KEY (parent_id, child_id),
    FOREIGN KEY (parent_id) REFERENCES category(category_id),
    FOREIGN KEY (child_id) REFERENCES category(category_id)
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
    role                            TEXT    NOT NULL,
    PRIMARY KEY (publication_contributor_name, publication_id, person_id, role),
    FOREIGN KEY (publication_id) REFERENCES publication(publication_id),
    FOREIGN KEY (person_id) REFERENCES person(person_id)
);


CREATE TABLE work_contributor
(
    work_contributor_name   TEXT    NOT NULL,
    work_id                 INT     NOT NULL,
    person_id               INT     NOT NULL,
    role                    VARCHAR NOT NULL,
    PRIMARY KEY (work_contributor_name, work_id, person_id, role),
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
Returns a table of a person_id, each name they are attributed
with, and the quantity of times they are attributed with that name
A person will be attributed either as a publication_contributor or
in work_contributor
*/
CREATE MATERIALIZED VIEW person_names AS
WITH all_attributions AS 
(
    SELECT person_id, publication_contributor_name AS name
    FROM publication_contributor
    UNION ALL
    SELECT person_id, work_contributor_name AS name
    FROM work_contributor
)
SELECT 
    person_id, 
    name, 
    COUNT(*) AS attribution_count
FROM all_attributions
GROUP BY person_id, name;


/*
Finds the top n number of names that are at least
matching by a given percentage. Sorts by persons with 
the best percentage
This is the function that uses the extension
https://www.postgresql.org/docs/current/pgtrgm.html
*/
CREATE OR REPLACE FUNCTION top_people_match_on_name
(
    input_name      TEXT,
    match_percent   REAL,
    limit_num       INT
)
RETURNS TABLE (
    person_id   INT,
    similarity  REAL
)
LANGUAGE SQL
AS $$
    SELECT  person_id,
            MAX(word_similarity(name, input_name)) AS similarity

    FROM person_names
    WHERE word_similarity(name, input_name) >= match_percent
    GROUP BY person_id
    ORDER BY similarity DESC, SUM(word_similarity(name, input_name)) DESC
    LIMIT limit_num;
$$;

/*
Gets all the names that a person's ID is given
*/
CREATE FUNCTION get_person_names
(
    searched_id   INT
)
RETURNS TABLE 
(
    name    TEXT
)
LANGUAGE SQL
AS $$
    SELECT name
    FROM person_names
    WHERE person_id = searched_id
$$;






/*
I had to do some research about RETURNING to do this
Source: https://www.geeksforgeeks.org/postgresql/returning-in-postgresql/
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

-- work_contributor
CREATE PROCEDURE insert_work_contributor
(
    work_contributor_name   TEXT,
    work_id                 INT,
    person_id               INT,
    role                    TEXT
)
LANGUAGE SQL
AS $$
    INSERT INTO work_contributor
    (
        work_contributor_name,
        work_id,
        person_id,
        role
    )
    VALUES
    (
        work_contributor_name,
        work_id,
        person_id,
        role
    )
$$;


-- publication_contributor
CREATE PROCEDURE insert_publication_contributor
(
    publication_contributor_name   TEXT,
    publication_id                 INT,
    person_id               INT,
    role                    TEXT
)
LANGUAGE SQL
AS $$
    INSERT INTO publication_contributor
    (
        publication_contributor_name,
        publication_id,
        person_id,
        role
    )
    VALUES
    (
        publication_contributor_name,
        publication_id,
        person_id,
        role
    )
$$;

-- person
CREATE FUNCTION insert_person
(
    primary_name    TEXT,
    biography       TEXT,
    birth_year      INT,
    death_year      INT
)
RETURNS INT
LANGUAGE SQL
AS $$
    INSERT INTO person
    (
        primary_name,
        biography,
        birth_year,
        death_year
    )
    VALUES
    (
        primary_name,
        biography,
        birth_year,
        death_year
    )
    RETURNING person_id;
$$;

-- category
CREATE FUNCTION insert_category
(
    category_name   TEXT,
    description     TEXT
)
RETURNS INT
LANGUAGE SQL
AS $$
    INSERT INTO category
    (
        category_name,
        description
    )
    VALUES
    (
        category_name,
        description
    )
    RETURNING category_id;
$$;



/*
Searches for categories with names that are closely named
and returns the top result

Primarily, this is to prevent duplicate tags caused by typos
May have other uses cases... maybe
*/
CREATE FUNCTION fetch_category
(
    searched_category_name  TEXT,
    match_percent           REAL DEFAULT 1
)
RETURNS INT
LANGUAGE SQL
AS $$
    SELECT category_id
    FROM category
    WHERE similarity(category_name, searched_category_name) >= match_percent
    ORDER BY similarity(category_name, searched_category_name) DESC
    LIMIT 1;
$$;


/*
Used to check if a publication with the same ISBN exists
This assumes that all publications share the same ISBN
*/
CREATE FUNCTION get_publication
(
    searched_isbn       VARCHAR(13),
    searched_media_type TEXT
)
RETURNS INT
LANGUAGE SQL
AS $$
    SELECT publication_id
    FROM publication
    WHERE isbn = searched_isbn
        AND media_type = searched_media_type
$$;


-- classification
CREATE PROCEDURE insert_classification
(
    category_id INT,
    work_id     INT
)
LANGUAGE SQL
AS $$
    INSERT INTO classification
    (
        category_id,
        work_id
    )
    VALUES
    (
        category_id,
        work_id
    )
$$;