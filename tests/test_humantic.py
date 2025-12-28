import pytest
from humantic import get_validator
from datetime import datetime, date

@pytest.fixture(scope="function")
def humantic():
    yield get_validator()


def test_show_configure(humantic):
    assert humantic.get_config() == {
        'min_age': 13, 'max_age': 120, 'min_name_length': 2, 'max_name_length': 50, 
        'allowed_name_char': 'letter, hyphen, apostrophe, spaces, dots', 'allow_multinames': False, 
        'allow_initial': False, 'strict_email_check': True, 'screen_unwanted_tlds': False, 
        'allow_disposable_email': False, 'age_calculation_base': datetime.now().date()
    }


def test_add_config(humantic):
    settings = {
        "min_age": 12, "max_name_length": 40,
        "max_age": 50, "min_name_length": 3
    }

    assert humantic.configure(**settings) == None
    assert humantic.configure(max_age=12, min_age=12) == None


def test_validate_name(humantic):
    name = "John"
    full_name = "John Stares"

    # With the inital config
    result = humantic.validate_name(name)
    assert result["valid"] == True

    result = humantic.validate_name(full_name)
    assert result["valid"] != True


def test_validate_name_with_few_config(humantic):
    name = "John"
    full_name = "John Stares"
    name_with_initials = "John J Stares"
    name_with_wrong_initial_placement = "J John Stares"

    # With allow_multinames config
    humantic.configure(allow_multinames=True)

    result = humantic.validate_name(name)
    assert result["valid"] == False

    result = humantic.validate_name(full_name)
    assert result["valid"] == True


def test_validate_name_with_few_config_ii(humantic):
    full_name = "John Stares"
    name_with_initials = "John J Stares"
    name_with_wrong_initial_placement = "J John Stares"

    # Ensure it works first
    result = humantic.validate_name(full_name)
    assert result["valid"] == True

    # set allow_multinames and allow_initials to True
    humantic.configure(allow_multinames=True, allow_initial=True)

    result = humantic.validate_name(name_with_initials)
    assert result["valid"] == True

    # Ensure initials as first names doesn't work
    result = humantic.validate_name(name_with_wrong_initial_placement)
    assert result["valid"] == False


def test_with_mixed_configs(humantic):
    name = "John"
    full_name = "John Stares"

    humantic.configure(allow_multinames=False, allow_initial=True)

    result = humantic.validate_name(name)
    assert result["valid"] == False

    result = humantic.validate_name(full_name)
    assert result["valid"] == False
    assert result["message"] == "'allow_initials' only work if 'allow_multinames' is turned on"


def test_min_validate_name(humantic):
    settings = {
        "max_name_length": 10, "min_name_length": 2,
        "allow_multinames": False, "allow_initial": False
    }

    humantic.configure(**settings)
    
    short_name = "J"

    result = humantic.validate_name(short_name)
    assert result["valid"] == False
    assert result["message"] == "name: J must be at least 2 characters long"

    

def test_max_validate_name(humantic):
    settings = {
        "max_name_length": 10, "min_name_length": 2,
        "allow_multinames": False, "allow_initial": False
    }

    long_name = "Lumberjackman"

    result = humantic.validate_name(long_name)
    assert result["valid"] == False
    assert result["message"] == "name: Lumberjackman cannot exceed 10 characters"



def test_validate_age(humantic):
    settings = {
        "min_age": 12, "max_age": 50
    }
     
    humantic.configure(**settings)

    result = humantic.validate_age(age=13)
    assert result["valid"] == True

    result = humantic.validate_age(age=11)
    assert result["valid"] == False
    assert result["message"] == "age must be at least 12"

    result = humantic.validate_age(age=51)
    assert result["valid"] == False
    assert result["message"] == "age cannot exceed 50"
     
    result = humantic.validate_age(age="hello")
    assert result["valid"] == False
    assert result["message"] == "age must be an integer"


def test_validate_date_of_birth(humantic):
    settings = {
        "min_age": 12, "max_age": 50
    }
     
    humantic.configure(**settings)

    result = humantic.validate_age(date_of_birth="07-05-2000")
    assert result["valid"] == True
    assert result["calculated_age"] == 25

    result = humantic.validate_age(date_of_birth=date(2000, 5, 7))
    assert result["valid"] == True
    assert result["calculated_age"] == 25

    result = humantic.validate_age(date_of_birth="07-05-2015")
    assert result["valid"] == False
    assert result["message"] == "age must be at least 12"

    result = humantic.validate_age(date_of_birth=date(1876, 5, 7))
    assert result["valid"] == False
    assert result["message"] == "age cannot exceed 50"

    result = humantic.validate_age(date_of_birth="hello")
    assert result["valid"] == False
    assert result["message"] == "Invalid date_of_birth format."


def test_validate_email(humantic):
    email = "johnstares@gmail.com"
    wrong_email = "johnstaresgmail.com"
    wrong_email_ii = "johnstares@gmail"

    result = humantic.validate_email(email)
    assert result["valid"] == True

    result = humantic.validate_email(wrong_email)
    assert result["valid"] == False

    result = humantic.validate_email(wrong_email_ii)
    assert result["valid"] == False


def test_disposable_email(humantic):
    humantic.add_disposable_domain("fakeinbox.com")

    scam_email = "johnstares@fakeinbox.com"

    result = humantic.validate_email(scam_email)
    assert result["valid"] == False


def test_allow_disposable_email(humantic):
    humantic.configure(allow_disposable_email=True)

    humantic.add_disposable_domain("fakeinbox.com")

    scam_email = "johnstares@fakeinbox.com"

    result = humantic.validate_email(scam_email)
    assert result["valid"] == True


def test_human_profile(humantic):
    settings = {
        "min_name_length": 2, "max_name_length": 50,
        "allow_multinames": True
    }

    humantic.configure(**settings)

    data = {
        "name": "John Stares",
        "email": "johnstares@gmail.com",
        "age": 25
    }

    result = humantic.validate_profile(data)
    print(result)
    assert result["valid"] == True



def test_wrong_human_profile(humantic):
    settings = {
        "min_name_length": 2, "max_name_length": 50,
        "allow_multinames": True
    }

    humantic.configure(**settings)

    data = {
        "name": "John",
        "email": "johnstares@gmail.com",
        "age": 11
    }

    result = humantic.validate_profile(data)
    assert result["valid"] == False