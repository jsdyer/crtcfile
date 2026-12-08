ready = "#detail ol"


def check(p, w):
    assert "eight interventions" in p.inner_text("#detail")
    p.fill("#q", "no_such_application")
    assert "No matching" in p.inner_text("#detail")
    p.fill("#q", "2026-0346-4")
    assert "2026-11-27" in p.inner_text("#detail")
    p.reload()
    p.wait_for_selector(ready)
    assert p.input_value("#q") == "2026-0346-4"

    p.fill("#q", "")
    p.click("#trend summary")
    p.locator("#years button").first.click()
    assert p.input_value("#year") == "2011"
    assert p.locator("#list button").count() == 10
    p.reload()
    p.wait_for_selector(ready)
    assert p.input_value("#year") == "2011"
