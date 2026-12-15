# These inserts add to the SQL database

def publication(
        media_name: int,
        isbn: str,
        publisher_name: str,
        publisher_city: str,
        edition: int,
        publishing_year: int,
        primary_language: str,
        media_type: str,
        page_count: int,
        cur) -> int:

    def insert_publication()->int:
        s = """
            SELECT insert_publication(%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        input = [media_name, isbn, publisher_name, 
                 publisher_city, edition, publishing_year, 
                 primary_language, media_type, page_count] # Convert to list
        cur.execute(s, input)
        result = cur.fetchone()[0] # returns publication_id
        return result 
    # 
    #
    # The actual function
    s = """
        SELECT get_publication(%s, %s::TEXT)
    """
    input = [isbn, media_type] # Convert to list
    cur.execute(s, input)
    result = cur.fetchone()[0]
    if result is not None:
        return result
    else:
        return insert_publication()


def item(
        publication_id: int, 
        condition: str,
        location: str,
        notes: str,
        date_acquired: str,
        acquired_from: str,
        cur) -> int:
    s = """
        SELECT insert_item (%s)
    """
    input = [publication_id]
    cur.execute(s, input)
    return cur.fetchone()[0] # returns item_id

def prints(publication_id, work_list: list, cur):
    for work_id in work_list:
        iprint(publication_id, work_id, cur)

def iprint(publication_id: int, work_id: int, cur):
    s = """
        CALL insert_print(%s, %s)
    """
    input = [publication_id, work_id] 
    cur.execute(s, input)

def series(series_name: str, cur) -> int:
    # Check if series already exists, which is likely
    check = """
            SELECT series_id FROM series WHERE series_name = %s
    """
    input = [series_name]
    series_num = cur.execute(check, input).fetchone()
    if not series_num:
        s = """
            SELECT insert_series (%s)
        """
        cur.execute(s, input)
        return cur.fetchone()[0] # returns newly made series_id
    else:
        return series_num[0]# returns already existing series_id

def installment(publication_id, series_id, volume: list, cur):
    s = """
        CALL insert_installment(%s, %s, %s)
    """
    input = [publication_id, series_id, volume]
    cur.execute(s, input)


def person(
        primary_name: str, 
        biography: str, 
        birth_year: int, 
        death_year: int,
        cur) -> int:
    s = """
        SELECT insert_person(%s::TEXT, %s::TEXT, %s::INT, %s::INT)
    """
    input = [primary_name, biography, birth_year, death_year]
    cur.execute(s, input)
    person_id = cur.fetchone()[0] # returns person_id

    return person_id


# Inserts a list of contributors for a given article (either a work or publication)
# contributors is a list of tuples: (contributor_name, role)
def contributors(
        article_type: str,
        article_id: int, 
        contributors: list[tuple[str, str]],
        match: str, 
        cur
    )->None:
    for contributor_name, role in contributors:
        contributor(article_type, article_id, contributor_name, role, match, cur)


# Inserts a singular contributor
def contributor(
        article_type: str, 
        article_id: int, 
        contributor_name: str, 
        role: str, 
        match: str, 
        cur
    )->None:

    # Helper Functions
    def attribute_existing_person(person_id)->None:
        # article_type is used to define a
        # this can
        s = ""
        if article_type == "work":
            s = "CALL insert_work_contributor (%s::TEXT, %s::INT, %s::INT, %s::TEXT)"
        if article_type == "publication":
            s = "CALL insert_publication_contributor (%s::TEXT, %s::INT, %s::INT, %s::TEXT)"
        input = [contributor_name, article_id, person_id, role]
        cur.execute(s, input)

    def attribute_new_person()->None:
        person_id = person(contributor_name, None, None, None, cur)
        attribute_existing_person(person_id)

    #
    #
    # Actual code for the function

    # Makes sure contributor_r
    if article_type not in ("publication", "work"):
        raise ValueError(
            f"type of contributor is wrong\n"
            f"Expected: \"publication\" or \"work\"\n"
            f"Actual: \"{article_type}\""
        )

    # Check if person with a similar name already exists, which is 
    # plausible. If a contributor already exists, then the name will be
    # matched (or not) to an existing person depending on the match arg

    # Initialize parameters for person query
    contributor_match_options = {
        "lenient": (0.5, 1),
        "balanced": (0.75, 1),
        "strict": (1.0, 1),
    }
    min_percent, limit_num = contributor_match_options[match]
    # Run the actual search person query
    # Kept getting error so had to add explicit type casts
    # I think it is because REAL vs DOUBLE PRECISION
    s = """
        SELECT *
        FROM top_people_match_on_name (%s::TEXT, %s::REAL, %s::INT);
    """
    input = [contributor_name, min_percent, limit_num]
    cur.execute(s, input)
    result = cur.fetchone()

    # If there exists a matching person, then use top match id
    if result:
        person_id, _similarity = result
        attribute_existing_person(person_id)
        
    # Else, insert a new person
    else:
        attribute_new_person()

    # Update the materialized view 
    s = """
        REFRESH MATERIALIZED VIEW person_names
    """
    cur.execute(s)


# Inserts a list of works
def works(
        work_list: list[tuple[str, str]], 
        cur) -> list:
    work_ids = []
    for work_name, description in work_list:
        work_id = work(work_name,description, cur)
        work_ids.append(work_id) # add work_id to work_ids
    return work_ids

def work(
        work_name: str,
        description: str,
        cur) -> int:
    s = """
        SELECT insert_work(%s, %s)
    """
    input = [work_name, description] # Convert to list
    cur.execute(s, input)
    return cur.fetchone()[0] # return work_id



# Inserts a list of categories
def categories(
        category_list: list[tuple[str, str]], 
        cur) -> list:
    category_ids = []
    for category_name, description in category_list:
        category_id = category(category_name,description, cur)
        category_ids.append(category_id)
    return category_ids

# Inserts a singular category
def category(
        category_name: str,
        description: str,
        cur,
        match: float) -> int:

    def insert_category():
        s = """
            SELECT insert_category(%s, %s)
        """
        input = [category_name, description] # Convert to list
        cur.execute(s, input)
        result = cur.fetchone()[0] # get category_name
        return result

    #
    #
    # Actual function starts here
    s = """
        SELECT fetch_category(%s::TEXT, %s::REAL)
    """
    input = [category_name, match] # Convert to list
    cur.execute(s, input)
    result = cur.fetchone()
    # If category already exists, leave it alone and return its name
    if result[0]:
        return result[0]
    # Else make a new one
    else: 
        return insert_category()

def classification(
        category_id: int,
        work_id: int,
        cur)->None:
    s = """
        CALL insert_classification(%s, %s)
    """
    input = [category_id, work_id]
    cur.execute(s, input)

