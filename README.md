# MMG Equipment Inventory and Check Out System

CPS 4420 final project: Samuel Miller, Nathaniel McHardy, Shellisa Johnson.

Members request gear; staff approve, track and return it.
Built with Flask, SQLite (SQLAlchemy) and Bootstrap 5.

## Run it
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000. Default gear loads on first launch.
Staff passcode for the demo: `mmgstaff`

## Test it
    python test_app.py

## Reset all data
    python seed.py

## Limitations
Class prototype: members are identified by name only and staff share one passcode.