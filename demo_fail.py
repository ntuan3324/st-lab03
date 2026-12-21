from parking_app import is_valid_plate


def test_wrong_expected_on_purpose():
    assert is_valid_plate("abcd") is True
