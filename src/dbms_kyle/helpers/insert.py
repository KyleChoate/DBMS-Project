# Inserts add to the SQL database

def publication(publication_data: dict, cur) -> int:
    s = """
        SELECT insert_publication(%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    input = [*publication_data.values()] # Convert to list
    cur.execute(s, input)
    return cur.fetchone()[0] # returns publication_id


def item(publication_id: dict, cur) -> int:
    s = """
        SELECT insert_item (%s)
    """
    input = [publication_id]
    cur.execute(s, input)
    return cur.fetchone()[0] # returns item_id

def works(work_list: list, cur) -> list:
    work_ids = []
    for work_data in work_list:
        s = """
            SELECT insert_work(%s, %s)
        """
        input = [*work_data.values()] # Convert to list
        cur.execute(s, input)
        work_ids.append(cur.fetchone()[0]) # add work_id to work_ids
    return work_ids

def prints(publication_id, work_list: list, cur):
    for work_id in work_list:
        s = """
            CALL insert_print(%s, %s)
        """
        input = [publication_id, work_id] 
        cur.execute(s, input)

def series(series_name: dict, cur) -> int:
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
        person_id: int, 
        primary_name: str, 
        biography: str, 
        birth_year: int, 
        death_year: int,
        cur) -> bool:
    s = """
        CALL insert_installment(%s, %s, %s, %s, %s)
    """
    input = [person_id, primary_name, biography, birth_year, death_year]
    cur.execute(s, input)



def contributors(type: str, match: str, article_id: int, contributors: list, cur)->None:
    # Helper Functions

    def attribute_existing_person(name:str, id: int, person_id: int, role: str, cur)->None:
        print()


    def attribute_new_person(name:str, id: int, person_id: int, role: str, cur)->None:
        print("New person being inserted")

    #
    #
    # Actual code for the function
    if type not in ("publication", "work"):
        raise ValueError("type of contributor must")
    # For each contributor a publication has, insert
    for contributor in contributors:
        name = contributor.get("name")
        role = contributor.get("role")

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
        s = """
            SELECT *
            FROM top_people_match_on_name (%s, %s, %s)
        """
        input = [name, min_percent, limit_num]
        cur.execute(s, input)
        result = cur.fetchone()

        # If there exists a matching person, then use top match id
        if result:
            person_id, _similarity = result
            attribute_existing_person(name, id, person_id, role, cur)
            
        # Else, insert a new person
        else:
            attribute_new_person(name, id, person_id, role, cur)

