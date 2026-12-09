const form = document.querySelector("#search-form");
const button = form.querySelector("button");
const statusMessage = document.querySelector("#status");
const compoundSection = document.querySelector("#compound");
const properties = document.querySelector("#properties");
const preview = document.querySelector("#preview");
const molecule = document.querySelector("#molecule");

function showCompound(compound) {
    const data = compound.molecule_properties ?? {};
    const fields = [
        ["Name", compound.preferred_name || compound.molecule_synonyms?.[0]?.molecule_synonym],
        ["ChEMBL ID", compound.molecule_chembl_id],
        ["Molecule type", compound.molecule_type],
        ["Molecular formula", data.full_molformula],
        ["Molecular weight", data.full_mwt == null ? null : `${data.full_mwt} g/mol`],
        ["LogP", data.alogp],
        ["Hydrogen bond donors", data.hbd],
        ["Hydrogen bond acceptors", data.hba],
        ["Canonical SMILES", compound.molecule_structures?.canonical_smiles],
    ];

    for (const [label, value] of fields) {
        const name = document.createElement("dt");
        const description = document.createElement("dd");
        name.textContent = label;
        description.textContent = value ?? "Not available";
        properties.append(name, description);
    }
    compoundSection.hidden = false;
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;

    button.disabled = true;
    compoundSection.hidden = true;
    properties.replaceChildren();
    preview.hidden = true;
    molecule.removeAttribute("src");
    statusMessage.textContent = "Searching ChEMBL and rendering the molecule…";

    try {
        const response = await fetch(form.action, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({smiles: form.elements.smiles.value}),
        });
        const result = await response.json();

        if (!response.ok) {
            statusMessage.textContent = result.error;
            return;
        }

        if (result.compound) showCompound(result.compound);
        if (result.image_url) {
            molecule.src = result.image_url;
            preview.hidden = false;
        }

        statusMessage.textContent = result.warning ||
            (result.compound ? "" : "No compound found in ChEMBL.");
    } catch {
        statusMessage.textContent = "Unable to complete the request. Please try again.";
    } finally {
        button.disabled = false;
    }
});
