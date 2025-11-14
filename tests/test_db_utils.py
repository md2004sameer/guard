import os
import tempfile
from pathlib import Path

import db_utils


def test_upsert_and_get_profile(tmp_path):
    dbfile = tmp_path / "test_upi.sqlite"
    # initialize DB at custom path
    db_utils.init_db(path=dbfile)

    # upsert profile
    db_utils.upsert_profile(upi_id="bob@bank", name="Bob", age=29, location="Pune", path=dbfile)

    prof = db_utils.get_profile("bob@bank", path=dbfile)
    assert prof is not None
    assert prof["upi_id"] == "bob@bank"
    assert prof["name"] == "Bob"
    assert prof["age"] == 29

