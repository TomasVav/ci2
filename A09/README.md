# A09 – ChEMBL Compound Search and 3D Rendering

Enter a SMILES string to look up compound data in ChEMBL and generate a
3D ball-and-stick image. JavaScript sends a JSON request to Flask and
updates the current page with the compound data and rendered image.
The server uses Open Babel (`obabel`) to generate 3D coordinates and a
POV-Ray scene, then runs `povray` to save a PNG in `static/renders/`.

## 1. Install the system packages

Run the following commands in Ubuntu or Debian Linux. On Windows, use
an Ubuntu terminal in Windows Subsystem for Linux (WSL).

```bash
sudo apt update
sudo apt install git python3 python3-venv openbabel povray povray-includes
```

## 2. Clone the repository and install Python packages

```bash
git clone https://github.com/TomasVav/ci2.git
cd ci2/A09
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If you already cloned the repository, open its `A09` folder before
creating the virtual environment.

## 3. Start the server

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser with
JavaScript enabled. The server needs internet access to query ChEMBL.

## 4. Search for a compound

Try malic acid with the SMILES `O=C(O)CC(O)C(=O)O` and click **Search**.
The compound details and the 3D image appear below the form. The ChEMBL
search matches molecular connectivity and returns the first matching
record. The 3D image is generated from the submitted SMILES. When
ChEMBL has no match, a molecule that can be rendered still gets an image.
