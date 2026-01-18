from typing import Any, Optional, Dict, Self, List
from datetime import date, datetime
from threading import Lock
import re

from src.humantic.hints import HumanticSettings, _Humantic
from src.humantic.exception import InvalidTlds, InvalidDomain

class Humantic(_Humantic):
    """
    A class of that contains methods used to validate human real names, emails and age
    """
    __instance = None
    __lock: Lock = Lock()
    _initialized: bool = False

    def __new__(cls) -> Self:
        with cls.__lock:
            if cls.__instance is None:
                cls.__instance = super().__new__(cls)
            return cls.__instance

    def __init__(self) -> None:
        if not self._initialized:
            self._initialize_pattern()
            self._initialize_setting()
            self._initialized: bool = True

    def _initialize_pattern(self) -> None:
        """
        Initialize name and email patterns, set tlds(common and unwanted), set disposable domains
        """
        # Name Pattern (Suppport for international name) 
        self.name_pattern: re.Pattern[str] = re.compile(
            r'^[^\W\d_\-\'.]+(?:[\s\-\'.]+[^\W\d_\-\'.]+)*$', re.UNICODE
        )

        # Email Pattern (RFC 5322 Complaint)
        self.email_pattern: re.Pattern[str] = re.compile(
            r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        )

        # Commond TLDS for email validation
        self.common_tlds: set[str] = {
            'com', 'org', 'net', 'gov', 'io', 'co', 'uk',
            'de', 'fr', 'jp', 'in', 'br', 'ru', 'cn', 'au',
            'ca'
        }

        # Common disposable email domains
        self.disposable_domains = {
            'tempmail.com', 'mailinator.com', 'guerrillamail.com',
            '10minutemail.com', 'throwaway.com', 'fakeinbox.com',
            'yopmail.com', 'trashmail.com', 'temp-mail.org'
        }

        # tlds you don't want
        self.unwanted_tlds: set[str] = set()

    def _initialize_setting(self) -> None:
        """
        Initialise validation settings
        """
        self.setting: HumanticSettings = {
            "min_age": 13,
            "max_age": 120,
            "min_name_length": 2,
            "max_name_length": 50,
            "allowed_name_char": "letter, hyphen, apostrophe, spaces, dots",
            "allow_multinames": False,
            "allow_initial": False,
            "strict_email_check": True,
            "screen_unwanted_tlds": False,
            "allow_disposable_email": False,
            "age_calculation_base": date.today()
        }

    def add_unwanted_tlds(self, tlds: List[str] | str) -> None:
        """
        Add tld you don't want so you can validate against it.
        
        :param tlds: Tlds such as com, org, uk and the likes of it.
        :type tlds: Optional[List[str] | str]
        """

        if isinstance(tlds, list):
            for tld in tlds:
                if len(tld) < 2 or len(tld) > 6:
                    raise InvalidTlds("TLDS must have a length between 2 adn 6")
                
            self.unwanted_tlds.update(tuple(tlds))

        else:
            if len(tlds) < 2 or len(tlds) > 6:
                raise InvalidTlds("TLDS must have a length between 2 adn 6")
            
            self.unwanted_tlds.add(tlds)

    def _strict_email_validation(self, email: str) -> bool:
        """
        This uses a well tested library to strictly validate email
        
        :param email: The email you want to validate
        :type email: str
        :return: A True if it passes else a False
        :rtype: bool
        """
        from email_validator import validate_email, EmailNotValidError

        try:
            validate_email(email, strict=True)
            return True
        except EmailNotValidError:
            return False
        
    def add_disposable_domain(self, domains: List[str] | str) -> None:
        """
        Add disposable domains that will be validated against
        
        :param domains: domains either a list ir single e.g., fakeinbox.com
        :type domains: List[str] | str
        """

        if isinstance(domains, list):
            for domain in domains:
                if not isinstance(domain, str):
                    raise InvalidDomain("Invalid Domain. A string is required")
            self.disposable_domains.update(domains)
        else:
            if not isinstance(domains, str):
                raise InvalidDomain("Invalid Domain. A string is required")
            self.disposable_domains.add(domains)

    def add_more_common_tlds(self, tlds: List[str] | str) -> None:
        """
        Add more tlds to common tlds used for validation
        
        :param tlds: List or a single tlds.
        :type tlds: List[str] | str
        """

        if isinstance(tlds, list):
            for tld in tlds:
                if len(tld) < 2 or len(tld) > 6:
                    raise InvalidTlds("TLDS must have a length between 2 and 6")
            
            self.common_tlds.update(tlds)
        else:
            if len(tlds) < 2 or len(tlds) > 6:
                raise InvalidTlds("TLDS must have a length between 2 and 6")
            else:
                self.common_tlds.add(tlds)

    def configure(self, **kwargs: Dict[str, Any]) -> None:
        """
        Update validator settings, using keyword arguments or best, use a dictionary
        
        :param kwargs: A dictonary that key matches that of the inbuilt settings and value for that key. None is not acceptable
        :type kwargs: Dict[str, Any]
        :return: Description
        :rtype: Self
        """
        for key, value in kwargs.items():
            if key in self.setting:
                self.setting[key] = value
            else:
                raise KeyError(f"{key} is not a known key for this class. Call get_config() method to see available keys")

    def get_common_tlds(self) -> set[str]:
        """
        Returns all available TLDS that is valid for validation
        """
        return self.common_tlds.copy()

    def get_unwanted_tlds(self) -> set[str]:
        """
        Returns all TLDS that is to be validated against
        
        """
        return self.unwanted_tlds.copy()
    
    def get_config(self) -> HumanticSettings:
        """
        Returns the settings of the class
        """
        return self.setting.copy()
    
    def validate_name(self, name: str, field_name: str = "name") -> Dict[str, Any]:
        """
        Validate a name string provided
        
        :param name: Name you want to validate in strings
        :type name: str
        :param field_name: key name to the value provided e.g {"name": "value"}
        :type field_name: str
        :return: A dictionary with keys: valid, message, suggestions, field, value
        :rtype: Dict[str, Any]
        """
        
        validity = {
            "valid": False,
            "message": None,
            "suggestions": [],
            "field_name": field_name,
            "value": ""
        }

        # Split the name
        part_names = name.split(" ")

        # Check if allow_multinames is set to True
        if self.setting["allow_multinames"]:
            validity = self._allow_multinames(part_names, validity, field_name)
            return validity
            
        elif not self.setting["allow_multinames"] and self.setting["allow_initial"]:
            validity["message"] = "'allow_initials' only work if 'allow_multinames' is turned on"
            validity["suggestions"].append(f"Please turn off allow_initial if allow_multinames is turned off")

            return validity

        else:
            if len(part_names) > 1:
                validity["message"] = f"{field_name} is expected to be a single name"
                validity["suggestions"].append("Make 'allow_multinames' True if you expect a multiname")

                return validity
            
            result = self._validate_name(name)

            return result
        
    def _allow_multinames(self, part_names: List[str], validity: Dict[str, Any], field_name: str) -> Dict[str, Any]:
        if len(part_names) > 1:
            for name in part_names:
                result = self._validate_name(name)

                if not result["valid"]:
                    return result
                
                # Merge each name after validation togethe
                validity["value"] = " ".join([validity["value"], result["value"]]).strip()
                validity["suggestions"].append(result["suggestions"])

                # Convert validity["value"] to a list for further validation
                result = self._initials_validation(validity["value"], validity)
                if result:
                    return result

            # Name is now clean
            validity["valid"] = True
            return validity
        
        else:
            validity["message"] = f"{field_name} is expected to be a multiname"
            validity["suggestions"].append("Make 'allow_multinames' False if you expect a single name")

            return validity
        
    def _initials_validation(self, parted_names: str, validity: Dict[str, Any]) -> Dict[str, Any] | None:
        """
        Ensures that the first name is not an initials e.g J Stares is not acceptable
        """
        parted_names = validity["value"].split(" ")

        if len(parted_names[0]) < 2:
            validity["message"] = f"{parted_names[0]} cannot be an initial as the first name"
            validity["value"] = ""
            return validity

    def _validate_name(self, name: str, field_name: str = "name") -> Dict[str, Any]:
        result: Dict[str, Any] = {
            "valid": False,
            "message": None,
            "suggestions": [],
            "field": field_name,
            "value": name
        }

        if not name or not isinstance(name, str):
            result["message"] = f"{field_name}: {result["value"]} is required and must be a string"
            return result
        
        # Remove any leading and trailing whitespaces
        name = name.strip()

        # Ensure name meets the required length provided
        if len(name) < self.setting["min_name_length"] and not self.setting["allow_initial"]:
            result['message'] = f"{field_name}: {result["value"]} must be at least {self.setting["min_name_length"]} characters long"
            return result
        
        if len(name) > self.setting["max_name_length"] and not self.setting["allow_initial"]:
            result["message"] = f"{field_name}: {result["value"]} cannot exceed {self.setting["max_name_length"]} characters"
            return result
        
        # Check name for valid characters
        if not self.name_pattern.match(name):
            result["message"] = f"{field_name}: {result["value"]} contains invalid characters"
            result["suggestions"].append(f"Only {self.setting["allowed_name_char"]} are allowed in between names")
            return result
        
        # Check name for double special characters and other types of special characters
        if re.search(r'[-\.\'\s]{2,}', name):
            result["message"] = f"{field_name}: {result["value"]} should not contain more that one special characters"
            result["suggestions"].append(f"Remove double whitespaces, dots, hypens, or apostrophes")
            return result

        if re.search(r'[#$%?><+=!~`@&*()^[\]{}|\\/_:;,"]', name):
            result["message"] = f"{field_name}: {result["value"]} should not contain special characters"
            result["suggestions"].append(f"Remove special characters like #$@!(&%><?) and the likes of it")
            return result
        
        # Check for leading or trailing special characters
        if name[0] in "-.' " or name[-1] in "-.' ":
            result["message"] = f"{field_name}: {result["value"]} cannot start or end with special characters"
            result["suggestions"].append(f"Remove leading or trailing special characters like dot, hypens, spaces, apostrophe")
            return result
        
                
        result["message"] = f"{field_name} is fine"
        result["valid"] = True

        # Check if name is Titled
        import string
        if string.capwords(name)!= name:
            result["suggestions"].append("Next time, consider proper capitalization of name (e.g. John Stares)")

            result["value"] = string.capwords(name)

        # Return result
        return result

    def validate_age(self, *, age: Optional[int] = None, date_of_birth: Optional[date | str] = None, field_name: str = "age") -> Dict[str, Any]:
        """
        Validate age or calculate age from date_of_birth
        
        :param age: An integer representing the age you want to validate
        :type age: Optional[int]
        :param date_of_birth: Optional date or str if age is not provided
        :type date_of_birth: Optional[date | str]
        :param field_name: key name to the value provided. default is age
        :type field_name: str
        :return: A dictionary with validation results such as valid, message, suggestions, field_name, value
        :rtype: Dict[str, Any]
        """

        result: Dict[str, Any] = {
            "valid": False,
            "message": None,
            "suggestions": [],
            "field": field_name,
            "value": age,
            "calculated_age": None
        }

        # Validate date_of_birth value if provided
        if date_of_birth:
            try:
                if isinstance(date_of_birth, str):
                    date_of_birth = datetime.strptime(date_of_birth, "%d-%m-%Y").date()

                today = self.setting["age_calculation_base"]

                calculated_age = today.year - date_of_birth.year - (
                    (today.month, today.day) < (date_of_birth.month, date_of_birth.day)
                )

                result["calculated_age"] = calculated_age
                age = calculated_age
            except (ValueError, TypeError):
                result["message"] = "Invalid date_of_birth format."
                result["suggestions"].append(f"Use DD-MM-YYYY format.")
                return result
            
        # Validate age
        if age is not None:
            try:
                age = int(age)
            except (ValueError, TypeError):
                result["message"] = f"{field_name} must be an integer"
                return result
            
            # Check age range
            if age < self.setting["min_age"]:
                result["message"] = f"{field_name} must be at least {self.setting["min_age"]}"
                return result
            if age > self.setting["max_age"]:
                result["message"] = f"{field_name} cannot exceed {self.setting["max_age"]}"
                return result
        
        # Age must be valid
        result["valid"] = True
        result["message"] = f"{field_name} is valid"
        result["value"] = age

        return result
        
    def validate_email(self, email: str, field_name: str = "email") -> Dict[str, Any]:
        """
        Validates email
        
        :param email: email input to be validated
        :type email: str
        :param email_field: Key name to the value provided
        :type email_field: str
        :return: Dictionary with validation result such as valid, message, suggestions, field_name
        :rtype: Dict[str, Any]
        """

        result: Dict[str, Any] = {
            "valid": False,
            "message": None,
            "suggestions": [],
            "field_name": field_name,
            "value": email,
            "username": None,
            "domain": None
        }
        if not email and not isinstance(email, str):
            result["message"] = f"{field_name} is required and it must be a string"
            return result
        
        # Convert email to lower case
        email = email.lower()

        if not self.email_pattern.match(email):
            result["message"] = f"{field_name} is not a valid email"
            result["suggestions"].append(f"Try inputing an email with this format e.g., johnstares@gmail.com")
            return result
        

        # Extract email parts
        username, domain = email.split("@")
        result["username"] = username
        result["domain"] = domain
        
        # Check domain
        domain_name = domain.split(".")
        if len(domain_name) < 2:
            result["message"] = f"{domain_name} is not a valid domain name"
            return result
        
        # Check for disposable email
        if (
            not self.setting["allow_disposable_email"] and
            domain in self.disposable_domains
        ):
            result["message"] = f"{field_name} contains domain that is not allowed"
            return result
        
        tld = domain_name[-1].lower()

        if (
            self.setting["strict_email_check"] and
            tld not in self.common_tlds and not tld.isalpha() or len(tld) < 2 or
            len(tld) > 6
        ):
            result["message"] = f"{field_name} has an unusual domain extension"
            result["suggestions"].append("Double check that domain name")
            return result
        
        if self.setting["strict_email_check"]:
            if not self._strict_email_validation(email=email):
                result["message"] = f"{field_name} is Invalid"
                result["suggestions"].append("Double check the email")
                return result
        
        if self.setting["screen_unwanted_tlds"]:
            if tld in self.unwanted_tlds:
                result["message"] = f"{field_name} contains a domain extension that is not allowed"
                return result 
            
        # All check passed
        result["valid"] = True
        result["value"] = email

        return result

    def validate_profile(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates multiple fields of a profile. 
        
        :param data: A dictionary containing any or all of the following keys; name, email, age/date_of_birth
        :type data: Dict[str, Any]
        :return: A dictionary containing result of the validation
        :rtype: Dict[str, Any]
        """

        result: Dict[str, Any] = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "fields": {}
        } 

        # Checks if the data provided is a dictionary
        if not isinstance(data, Dict):
            raise TypeError(f"Validate_profile method expects a dictionary as an agument but got {type(data)}")
        
        # Check for name
        if 'name' in data:
            name = self.validate_name(data["name"])
            result["fields"]["name"] = name
            if not name["valid"]:
                result["valid"] = False
                result["errors"].append(name["message"])
                return result
        
        # Check for age
        if 'age' in data:
            age = self.validate_age(age=data["age"])
        elif 'date_of_birth' in data:
            age = self.validate_age(date_of_birth=data["date_of_birth"])
        else:
            age = None

        if age:
            result["fields"]["age"] = age
            if not age["valid"]:
                result["valid"] = False
                result["errors"].append(age["message"])
                return result
            
        # Check for email
        if 'email' in data:
            email = self.validate_email(data["email"])
            result["fields"]["email"] = email

            if not email["valid"]:
                result["valid"] = False
                result["errors"].append(email["message"])


        # Add warning from the suggestions
        for field_names in result["fields"].values():
            if "suggestions" in field_names:
                result["warnings"].extend(field_names["suggestions"])

        return result


_validator_instance = None 

def get_validator() -> _Humantic:
    """
    The recommended way of using the Humantic class\n
    e.g., from humantic import get_validator

    \tvalidator = get_validator()
    
    :return: A singleton Humantic instance
    :rtype: Humantic
    """
    global _validator_instance

    if _validator_instance is None:
        _validator_instance = Humantic()

    return _validator_instance

