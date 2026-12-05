import pytest

from password import User, password_validator


@pytest.fixture
def user():
    """A user with a valid password."""
    return User("Giorgi", "Beridze", 25, "gio_b", "Xk9#mPq2!")


@pytest.fixture
def password(user):
    """The password taken from the user object."""
    return user.password


@pytest.fixture
def make_user(user):
    """Factory: build a copy of the default user with some fields replaced."""

    def _make(**overrides):
        data = {
            "name": user.name,
            "lastname": user.lastname,
            "age": user.age,
            "username": user.username,
            "password": user.password,
        }
        data.update(overrides)
        return User(**data)

    return _make


def test_user_attributes(user):
    assert user.name == "Giorgi"
    assert user.lastname == "Beridze"
    assert user.age == 25
    assert user.username == "gio_b"
    assert user.password == "Xk9#mPq2!"


def test_password_fixture_comes_from_user(user, password):
    assert password == user.password


def test_default_user_password_is_valid(user, password):
    assert password == "Xk9#mPq2!"
    assert password_validator(user) is True


def test_validator_returns_bool(user):
    assert isinstance(password_validator(user), bool)

@pytest.mark.parametrize("pwd, expected", [
    ("Ab1!xyz", False),    
    ("Ab1!xyzq", True),   
    ("", False),           
    ("Aa1!", False),       
])
def test_length(make_user, pwd, expected):
    assert password_validator(make_user(password=pwd)) is expected

@pytest.mark.parametrize("pwd, expected", [
    ("xk9#mpq2!", False),  
    ("xk9#mPq2!", True),   
])
def test_uppercase(make_user, pwd, expected):
    assert password_validator(make_user(password=pwd)) is expected

@pytest.mark.parametrize("pwd, expected", [
    ("XK9#MPQ2!", False),  
    ("XK9#MPq2!", True),  
])
def test_lowercase(make_user, pwd, expected):
    assert password_validator(make_user(password=pwd)) is expected


@pytest.mark.parametrize("pwd, expected", [
    ("Xk#mPq!w", False),   
    ("Xk1#mPq!w", True),   
])
def test_digit(make_user, pwd, expected):
    assert password_validator(make_user(password=pwd)) is expected

@pytest.mark.parametrize("symbol", list("!@#$%^&*()"))
def test_each_allowed_symbol(make_user, symbol):
    pwd = f"Xk9{symbol}mPq2"
    assert password_validator(make_user(password=pwd)) is True


@pytest.mark.parametrize("pwd", [
    "Xk9mPq2wz",          
    "Xk9-mPq2",            
])
def test_missing_or_invalid_symbol(make_user, pwd):
    assert password_validator(make_user(password=pwd)) is False

@pytest.mark.parametrize("pwd, expected", [
    ("Aa1!Aa1!", True),      
    ("Aaa1!xyz", True),      
    ("Aaaa1!xy", False),    
    ("Xk9#mPq2!k", True),   
    ("Xk9#kPq2!k", False),  
    ("Ab1!Ab1!A", False),    
])
def test_repeated_characters(make_user, pwd, expected):
    assert password_validator(make_user(password=pwd)) is expected


@pytest.mark.parametrize("pwd, expected", [
    ("Giorgi1!Xz", False),  
    ("xgiorgi1!X", False),   
    ("XGIORGI1!a", False),   
    ("Beridze1!X", False),   
    ("Xberidze1!", False),   
    ("Xk#mPq25!", False),    
    ("Xk#mPq52!", True),     
])
def test_personal_data(make_user, pwd, expected):
    assert password_validator(make_user(password=pwd)) is expected


def test_other_user_name_is_checked(make_user):
    assert password_validator(make_user(name="Ana", password="Ana9#kPq2!")) is False


def test_name_inside_default_password(make_user):
    assert password_validator(make_user(name="Xk9")) is False


def test_empty_name_is_ignored(make_user):
    assert password_validator(make_user(name="", lastname="")) is True


@pytest.mark.parametrize("age, expected", [
    (9, False),    
    (2, False),    
    (7, True),    
])
def test_age_in_password(make_user, age, expected):
    assert password_validator(make_user(age=age)) is expected


@pytest.mark.parametrize("pwd", [None, 12345678, ["Xk9#mPq2!"]])
def test_non_string_password(make_user, pwd):
    assert password_validator(make_user(password=pwd)) is False
