# A10 – Playwright Tests for the ChEMBL Web App

The Flask app accepts a SMILES string, retrieves compound data from ChEMBL,
and displays a 3D ball-and-stick image generated with Open Babel and POV-Ray.

## Set up the application

Run these commands on Ubuntu or Debian. On Windows, use an Ubuntu terminal in
Windows Subsystem for Linux (WSL).

```bash
sudo apt update
sudo apt install git python3 python3-venv openbabel povray povray-includes
git clone https://github.com/TomasVav/ci2.git
cd ci2/A10
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
```

If you already have the repository, update your local copy and open its
`A10` directory before creating the virtual environment.

## Run the application and record a search

Start the Flask server from `A10`.

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) to use the app manually.
To record the workflow, open a second terminal in `A10` and run the following
command. The recorder opens a GUI and requires a graphical desktop or WSLg.

```bash
source .venv/bin/activate
python -m playwright codegen --target=python-pytest http://127.0.0.1:5000
```

Enter `CCO` in **Enter SMILES**, click **Search**, and wait for the compound
information and 3D image to appear. The recorder displays the generated
Python actions. The final tests are in `tests/test_web.py`.

## Run the tests

From `A10` with the virtual environment active, run

```bash
python -m pytest -v
```

Pytest starts and stops its own Flask server on an available port. The
successful search test checks the submitted SMILES, the ChEMBL identifier
`CHEMBL545`, the molecular formula `C2H6O`, and the loaded 640 × 480 PNG.
This test needs internet access to ChEMBL and the installed Open Babel and
POV-Ray commands. The validation test checks that a SMILES containing
spaces produces an error and displays neither compound data nor an image.
