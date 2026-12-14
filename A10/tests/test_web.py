import re
from threading import Thread

import pytest
from playwright.sync_api import Page, expect
from werkzeug.serving import make_server

from app import app


@pytest.fixture(scope="session")
def app_url():
    server = make_server("127.0.0.1", 0, app)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        worker.join()
        server.server_close()


def test_ethanol_search_displays_chembl_data_and_renders_png(page: Page, app_url):
    page.goto(app_url)
    smiles = page.get_by_role("textbox", name="Enter SMILES")
    smiles.fill("CCO")
    expect(smiles).to_have_value("CCO")

    # ChEMBL, Open Babel and POV-Ray may each take time to finish.
    with page.expect_response(f"{app_url}/api/search", timeout=160_000) as pending:
        page.get_by_role("button", name="Search").click()

    response = pending.value
    assert response.request.method == "POST"
    assert response.request.post_data_json == {"smiles": "CCO"}
    assert response.ok, response.text()

    expect(page.get_by_role("heading", name="Compound information")).to_be_visible()
    expect(page.get_by_text("CHEMBL545", exact=True)).to_be_visible()
    expect(page.get_by_text("C2H6O", exact=True)).to_be_visible()
    expect(page.get_by_text("CCO", exact=True)).to_be_visible()

    image = page.get_by_role("img", name="Ball-and-stick model of the submitted molecule")
    expect(image).to_be_visible()
    expect(image).to_have_attribute("src", re.compile(r"^/static/renders/[0-9a-f]{32}\.png$"))
    page.wait_for_function(
        """() => {
            const image = document.querySelector('#molecule');
            return image.complete && image.naturalWidth === 640 && image.naturalHeight === 480;
        }"""
    )


def test_search_rejects_smiles_with_spaces(page: Page, app_url):
    page.goto(app_url)
    page.get_by_role("textbox", name="Enter SMILES").fill("C C O")

    with page.expect_response(f"{app_url}/api/search") as pending:
        page.get_by_role("button", name="Search").click()

    assert pending.value.status == 400
    expect(page.get_by_role("status")).to_contain_text("Enter one SMILES string without spaces")
    expect(page.get_by_role("heading", name="Compound information")).to_be_hidden()
    expect(page.get_by_role("heading", name="3D structure")).to_be_hidden()
