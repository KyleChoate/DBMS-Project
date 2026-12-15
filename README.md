# DBMS-Project


## Setup

1.) Initialize a Virtual Environment
```BASH
python -m venv .venv
```

2.) Install the Project
```BASH
python -m pip install -e . 
```

3.) Add `src\dbms_kyle\db_config.py`

## Running the Program

### Starting the GUI
To use the Streamlit GUI, run:
```BASH
streamlit run .\src\home.py
```

### Basic Command
If you'd like to run specific python commands without a GUI, do:
```BASH
python -m dbms_kyle.main
```

#### Command Flags

| Long Option | Short Option | Default | Description |
| :- | :- | :- | :- |
| `--mode` | `-m` | `default` | Determines the mode to perform. `run` will open the main menu. `migrate` will migrate specified JSONs into the database |
| --path | -p | `.` | The file or directory path to perform a task |

### Import LibraryThing JSON

All existing data uses publically accessible information from a [LibraryThing](https://www.librarything.com/catalog/JP2_Gonzaga) database, which catalogs books at the Catholic Studies House. 

Portions of the collection have been extracted as a JSON, and a Python program reformats it then inserts it into the database. 

To convert JSONs, do:
```BASH
python -m dbms_kyle.main -m migrate -p <file/folder>
```
**Note: The path starts inside `/data/librarything/`

Some data has been modified and adjusted to accomodate the needs of this project

## Connecting to the DB
```BASH
psql -U kchoate -h cps-postgresql.gonzaga.edu -d kchoate_db 
```