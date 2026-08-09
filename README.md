# FlightCheck

A local desktop application for RC pilots to manage aircraft profiles, pre-flight checklists, flight logs, and flight statistics.

FlightCheck is built with Python, PyQt6, and SQLite. All data is stored locally on your computer — no cloud account, API key, or online connection is required.

![FlightCheck screenshot](docs/screenshot.png)

## Features

- Create, edit, and delete aircraft profiles
- Create individual checklists for each aircraft
- Organize checklist items by category and order
- Mark checklist items as required
- Prevent flight start until all required items are completed
- Record flight date, duration, location, weather, battery, and notes
- View total flights, total flight time, and average flight duration
- View statistics for individual aircraft
- Review recent flights
- Store all data locally in SQLite
- Import and export the database for backups
- Light and dark mode
- Keyboard shortcuts
- Modular architecture with automated tests

## Requirements

- Python 3.13 or newer
- Windows, Linux, or macOS
- PyQt6

## Installation

### Clone the repository

```bash
git clone https://github.com/Divo5c/FlightCheck.git
cd FlightCheck
```

### Install uv

FlightCheck uses [uv](https://docs.astral.sh/uv/) for dependency and environment management.

On Windows, uv can be installed with:

```powershell
winget install --id=astral-sh.uv -e
```

### Install dependencies

```bash
uv sync
```

This creates or updates the project virtual environment and installs the dependencies defined in `pyproject.toml`.

## Running FlightCheck

Start the application with:

```bash
uv run python flightcheck/main.py
```

If you prefer to activate the virtual environment manually on Windows:

```powershell
.venv\Scripts\Activate.ps1
python flightcheck/main.py
```

## Running Tests

Run the complete test suite:

```bash
uv run pytest flightcheck/tests/ -v
```

Run a specific test file:

```bash
uv run pytest flightcheck/tests/test_database.py -v
```

The test suite covers:

- Database CRUD operations
- Aircraft and checklist management
- Cascade deletion
- Required checklist validation
- Flight statistics
- Flight duration calculations

## Building the Windows Executable

Install PyInstaller as a development dependency:

```bash
uv add --dev pyinstaller
uv sync
```

Build a standalone Windows executable:

```powershell
uv run pyinstaller `
  --clean `
  --noconfirm `
  --onefile `
  --windowed `
  --name FlightCheck `
  --add-data "flightcheck\database\schema.sql;flightcheck\database" `
  flightcheck\main.py
```

The executable will be created at:

```text
dist/FlightCheck.exe
```

Run the executable with:

```powershell
.\dist\FlightCheck.exe
```

## Project Structure

```text
FlightCheck/
├── flightcheck/
│   ├── main.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repository.py
│   │   └── schema.sql
│   ├── logic/
│   │   ├── __init__.py
│   │   ├── checklist_validator.py
│   │   └── flight_statistics.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py
│   │   ├── aircraft_dialog.py
│   │   ├── checklist_dialog.py
│   │   ├── flight_dialog.py
│   │   ├── styles.py
│   │   └── widgets/
│   │       ├── __init__.py
│   │       ├── aircraft_list.py
│   │       ├── checklist_widget.py
│   │       └── statistics_widget.py
│   └── tests/
│       ├── __init__.py
│       ├── test_database.py
│       ├── test_checklist_validator.py
│       └── test_flight_statistics.py
├── ARCHITECTURE.md
├── README.md
├── pyproject.toml
├── uv.lock
└── .gitignore
```

## Local Database

FlightCheck automatically creates a SQLite database in the user's home directory.

### Windows

```text
%USERPROFILE%\.flightcheck\flightcheck.db
```

### Linux and macOS

```text
~/.flightcheck/flightcheck.db
```

The database contains:

- `aircraft` — aircraft profiles
- `checklist_items` — checklist items for each aircraft
- `flights` — flight records
- `checklist_results` — completed checklist items for each flight

## Usage

### Create an aircraft profile

1. Click **New Aircraft**.
2. Enter the aircraft name.
3. Optionally add the aircraft type, weight, battery, and notes.
4. Save the profile.

### Manage checklists

1. Select an aircraft.
2. Click **Manage Checklist**.
3. Add checklist items with a title, description, category, and order.
4. Mark important items as required.
5. Reorder items using drag and drop.

### Start a flight

1. Select an aircraft.
2. Click **New Flight**.
3. Complete the pre-flight checklist.
4. All required items must be completed before the flight can be started.
5. Enter the flight duration, location, weather, battery, and notes.
6. Save the flight record.

### View statistics

The statistics view provides:

- Total number of flights
- Total flight time
- Average flight duration
- Statistics per aircraft
- Recent flight records

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | Create a new aircraft |
| `Ctrl+F` | Create a new flight |
| `Ctrl+L` | Manage the checklist |
| `F5` | Refresh the application |
| `Ctrl+Q` | Exit FlightCheck |

## Backup and Restore

Use the application menu to export or import the local database:

- **File → Export Database**
- **File → Import Database**

Importing a database replaces the current local database. Create a backup before importing another database.

## GitHub Releases

Pre-built Windows releases are available on the [Releases page](https://github.com/Divo5c/FlightCheck/releases).

A release usually contains:

- `FlightCheck.exe`
- `FlightCheck-vX.Y.Z-windows.zip`

## Development

Contributions and improvements are welcome.

1. Fork the repository.
2. Create a feature branch:

   ```bash
   git checkout -b feature/my-feature
   ```

3. Make your changes.
4. Run the tests:

   ```bash
   uv run pytest flightcheck/tests/ -v
   ```

5. Commit your changes:

   ```bash
   git commit -m "Add my feature"
   ```

6. Push the branch:

   ```bash
   git push origin feature/my-feature
   ```

7. Open a pull request.

## License

FlightCheck is released under the MIT License. See the [LICENSE](LICENSE) file for details.
