import os
import shutil
import argparse
import sys
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import requests
from flask import Flask, jsonify, render_template, request, url_for

app = Flask(__name__)


def search_compound(smiles):
    url = "https://www.ebi.ac.uk/chembl/api/data/molecule.json"

    params = {
        "molecule_structures__canonical_smiles__connectivity": smiles,
        "limit": 1
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    molecules = data["molecules"]

    if molecules:
        return molecules[0]

    return None


def render_molecule(smiles):
    app_dir = Path(app.root_path)
    image_dir = Path(app.static_folder) / "renders"
    image_dir.mkdir(exist_ok=True)
    filename = f"{uuid4().hex}.png"

    with TemporaryDirectory(dir=app_dir) as directory:
        work = Path(directory)
        (work / "molecule.smi").write_text(smiles + "\n", encoding="utf-8")
        shutil.copyfile(app_dir / "babel_povray3.inc", work / "babel_povray3.inc")
        subprocess.run(
            ["obabel", "molecule.smi", "-O", "molecule.pov", "--gen3d"],
            cwd=work, check=True, capture_output=True, timeout=60,
            env={**os.environ, "OMP_NUM_THREADS": "1"},
        )
        scene = work / "molecule.pov"
        if not scene.is_file() or scene.stat().st_size == 0:
            raise ValueError("Open Babel did not produce a scene.")

        subprocess.run(
            ["povray", "+Imolecule.pov", "+Omolecule.png", "+W640", "+H480", "+FN", "-D"],
            cwd=work, check=True, capture_output=True, timeout=60,
        )
        (work / "molecule.png").replace(image_dir / filename)

    return url_for("static", filename=f"renders/{filename}")


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/search")
def search():
    data = request.get_json(silent=True)
    value = data.get("smiles") if isinstance(data, dict) else None
    smiles = value.strip() if isinstance(value, str) else ""
    if not smiles or len(smiles) > 2000 or any(char.isspace() for char in smiles):
        return jsonify(error="Enter one SMILES string without spaces (max. 2000 characters)."), 400

    try:
        compound = search_compound(smiles)
    except requests.RequestException:
        return jsonify(error="Unable to retrieve compound data from ChEMBL."), 502

    try:
        image_url = render_molecule(smiles)
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        app.logger.warning("Molecule rendering failed: %s", error)
        message = "Unable to render a 3D image. Check the SMILES and try again."
        if compound is None:
            return jsonify(error=f"No compound found in ChEMBL. {message}"), 422
        return jsonify(compound=compound, image_url=None, warning=message)

    return jsonify(compound=compound, image_url=image_url)


if __name__ == "__main__":
    app.run()
def main(argv):
    parser = argparse.ArgumentParser(description="Run the ChEMBL search server.")
    parser.parse_args(argv)
    app.run()


if __name__ == "__main__":
    main(sys.argv[1:])
