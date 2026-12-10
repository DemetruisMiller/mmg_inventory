# Marauderland Media Group Equipment Inventory and Check Out System

A web app for Marauderland Media Group (MMG). Members browse gear and submit requests. Staff approve or deny requests and track what is checked out.

CPS 4420 group project by Samuel Miller, Nathaniel McHardy and Shellisa Johnson.
Built with Python, Flask, SQLite (Flask-SQLAlchemy) and Bootstrap 5.

## Requirements

- Python 3.9 or newer. To check, open a terminal and run `python --version` (Mac / Linux: `python3 --version`).
- An internet connection, because the pages load Bootstrap from a CDN.

## Quick start

1. **Download the project.** On the GitHub page, click the green **Code** button, then **Download ZIP**, and unzip it. (With Git you can instead run `git clone https://github.com/DemetruisMiller/mmg_inventory.git`.)
2. **Open a terminal inside the project folder** (the folder that contains `app.py`). See "Opening a terminal" below.
3. **Install the requirements:**
   - Windows: `pip install -r requirements.txt`
   - Mac / Linux: `pip3 install -r requirements.txt`
4. **Start the app:**
   - Windows: `python app.py`
   - Mac / Linux: `python3 app.py`
5. **Open http://127.0.0.1:5000 in your browser.**

The first time it runs, the app creates its database and loads the starting inventory (56 items) automatically. Press `Ctrl+C` in the terminal to stop it.

## Opening a terminal in the project folder

| Setup | How |
| --- | --- |
| PyCharm | File > Open, choose the project folder, then click **Terminal** at the bottom of the window. |
| VS Code | File > Open Folder, choose the project folder, then Terminal > New Terminal. |
| Windows, no editor | Open the folder in File Explorer, click the address bar, type `cmd`, press Enter. |
| Mac, no editor | Right-click the folder and choose **New Terminal at Folder**. If you do not see it, open Terminal, type `cd ` (with a space), drag the folder into the window, and press Enter. |
| Linux | Open a terminal and `cd` into the folder. |

To run from PyCharm or VS Code without typing the command, open `app.py` and use the Run button, then visit the same address in your browser.

## Trying the app

**As a member** (no sign-in needed)

1. On the home page, search or filter the catalog and open an item for details.
2. Add one or more items to your request.
3. Open the request page, enter your name, project and return date, and submit.
4. The request is **Pending** until staff review it. Find it under **My loans**.

**As staff**

1. Click **Staff sign-in** and enter the passcode `mmgstaff`.
2. On the dashboard, approve or deny the pending request. Approving checks stock again.
3. Mark items **returned** when they come back. Stock goes back up.
4. Use **History** for past loans and **Inventory** to manage gear. Overdue loans are highlighted.

## Run the tests

- Windows: `python test_app.py`
- Mac / Linux: `python3 test_app.py`

The output should end with `OK`.

## Reset the sample data

Run `python seed.py` (Mac / Linux: `python3 seed.py`) to wipe the database and reload the starting inventory.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `python` or `pip` is not recognized | Install Python from python.org and tick "Add Python to PATH", then reopen the terminal. On Mac / Linux use `python3` and `pip3`. |
| `No module named flask` | Step 3 was skipped or failed. Run the install command again. |
| Page looks unstyled | Bootstrap loads from the internet. Check your connection and refresh. |
| `Address already in use` | Another copy of the app is still running. Close it and try again. |
| Changes do not show up | Hard-refresh the browser (`Ctrl+F5`) and restart the app. |

## Project files

| File or folder | Purpose |
| --- | --- |
| `app.py` | Flask app and routes (member and staff sides) |
| `models.py` | Database models: Equipment, GearRequest, RequestItem |
| `seed.py` | Starting inventory and reset script |
| `test_app.py` | Automated tests |
| `templates/` | Page templates |
| `static/style.css` | Styling |
| `requirements.txt` | Python packages needed |