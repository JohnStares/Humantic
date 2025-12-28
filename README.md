# Humantic

A singleton validator for validating of human real names, email and ages

## Installation

```bash

pip install git+https://github.com/JohnStares/humantic.git

```

## Basic Usage

### Configuations
```python
from humantic import get_validator

validator = get_validator()

# Call the get_config method to see the avialable set up keys to make configurations with
print(validator.get_config()) # Returns a dictionary that you can override

# If some settings doesn't align with your project specifications, here is how you change it
# For multi settings best to use a dictionary
settings = {
    "min_age": 10, "max_age": 70, "allow_multinames": True, "allow_initial": True,
    "min_name_length": 2, "max_name_length": 25
}

# Call the configure method, pass settings to it to override the default values
validator.configure(**settings)

# If its just a few configurations
validator.configure(min_age=10, max_age=70) # This overrides the default values for min_age and max_age
```

### Validate Name

```python

from humantic import get_validator

validator = get_validator()

validator.configure(min_name_length=2, max_name_length=15) # Set the range of name length you want to accept

# Returns a dictionary (sucessful or not)
result = validator.validate_name("John")

print(result) # Output: {'valid': True, 'message': 'name is fine', 'suggestions': [], 'field': 'name', 'value': 'John'}

if result["valid"]:
    return result["value"]

print(result["message"]) # This tells you what the error is.
```
Your most important key in the dictionary is "valid". It tells you if that validation was successful or not

The first example above just validates a single name. 
```python
from humantic import get_validator

validator = get_validator()

# To validates mutliple names e.g "John Stares"

validator.configure(allow_multinames=True)

validator.validate_name("John Stares")

# To accept initials with the name e.g "John C Stares"
validator.configure(allow_multinames=True, allow_initial=True)

validator.validator_name("John C Stares")

# Valid initial patterns
name = "John C Stares" # Valid
name = "J Carl Stares" # Invalid
name = "John Carl S" # Valid
name = "John .C. Stares" # Invalid. dots are not allowed

```

### Validate Age

```python
from humantic import get_validator
from datetime import date

validator = get_validator()

validator.configure(min_age=13, max_age=70) # Set the age range you want

result = validator.validate_age(age=47) # Way 1
result = validator.validate_age(age="47") # Way 2
result = validator.validate_age(date_of_birth="05-07-2000") # Way 3
result = validator.validate_age(date_of_birth=date(2000, 7, 5)) # Way 4

if result["valid"]:
    ...
else:
    print(result["message"]) # or do whatever you want to do here
```

### Validate Email

```python
from humantic import get_validator

validator = get_validator()

validator.configure(strict_email_check=True, screen_unwanted_tlds=False, allow_disposable_email=False) # These are the settings for email

# strict_email_check: Apply a very strict validation on the email
# screen_unwanted_tlds: Screen against domain names e.g (com, org, net) that you have specified you don't want
# allow_disposable_email: If set to True, it allow specific domains names which you have specified e.g (gmail.com, fakeinbox.com)

result = validator.validate_email("johnstares@gmail.com")

if result["valid"]:
    ...
else:
    print(result["message"]) # or do whatever you want to do here
```

To add tlds or domain names that you don't want to accept

```python
from humantic import get_validator

validator = get_validator()

# Add tlds you don't want to accept
validator.add_unwanted_tlds(["com", "org", "net"]) # Add by using a list
validator.add_unwanted_tlds("com") # Add just a single tld

# Add domain you don't want to accept
validator.add_disposable_domain(["fakeinbox.com", "scam.net", "argn.org"]) # Add by grouping them in a list
validator.add_disposable_domain("fakeinbox.com") # Add just a single domain name
```

### Validate a Profile
```python
from humantic import get_validator

validator = get_validator()

validator.configure(allow_multinames=True)

profile = {
    "name": "John Stares",
    "email": "johnstares@gmail.com",
    "age": 26
}

result = validator.validate_profile(profile)

if result["valid"]:
    ... # Do something
else:
    print(result["errors"]) # Or do something else
```

# Issues

If you have an issue, suggestions or questions, please don't be afraid to create an issue or email me at "wisdom8achor24@gmail.com

# Contributions
If you feel you can add something meaningful to help this package create more impact to the community follow these steps:

    1. Open an issue or Pull Request: Start by creating an issue to discuss your idea, or fork this repository, code your idea, write tests, create a branch, push to your branch and then create a pull request.
    
    2. Get Credit: If your contribution is approved and merged, you will be credited and your name will added at the bottom of the contributions section of the README.md file alongside what you contributed.

Thank you for your contributions in advance.