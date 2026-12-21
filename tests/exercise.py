ready = "#detail ol"


def check(p, w):
    assert "eight interventions" in p.inner_text("#detail")
    p.select_option("#order", "deadline")
    assert p.is_visible("#caution") and p.is_disabled("#prev")
    initial = p.input_value("#pick")
    p.click("#next")
    assert p.input_value("#pick") != initial
    p.click("#prev")
    assert p.input_value("#pick") == initial
    p.select_option("#order", "")
    p.fill("#q", "no_such_application")
    assert not p.is_visible("#browse")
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
