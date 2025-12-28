from typing import TypedDict, Protocol, Dict, Any, Optional, List
from datetime import date

class HumanticSettings(TypedDict):
    min_age: int
    max_age: int
    min_name_length: int
    max_name_length: int
    allowed_name_char: str
    allow_multinames: bool
    allow_initial: bool
    strict_email_check: bool
    screen_unwanted_tlds: bool
    allow_disposable_email: bool
    age_calculation_base: date


class _Humantic(Protocol):
    """An abstract class that serves as the base class for Humantic class"""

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
        ...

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
        ...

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
        ...

    def add_unwanted_tlds(self, tlds: List[str] | str) -> None:
        """
        Add tld you don't want so you can validate against it.
        
        :param tlds: Tlds such as com, org, uk and the likes of it.
        :type tlds: Optional[List[str] | str]
        """
        ...

    def add_disposable_domain(self, domains: List[str] | str) -> None:
        """
        Add disposable domains that will be validated against
        
        :param domains: domains either a list ir single e.g., fakeinbox.com
        :type domains: List[str] | str
        """
        ...

    def add_more_common_tlds(self, tlds: List[str] | str) -> None:
        """
        Add more tlds to common tlds used for validation
        
        :param tlds: List or a single tlds.
        :type tlds: List[str] | str
        """
        ...

    def configure(self, **kwargs: Dict[str, Any]) -> None:
       """
        Update validator settings, using keyword arguments or best, use a dictionary
        
        :param kwargs: A dictonary that key matches that of the inbuilt settings and value for that key. None is not acceptable
        :type kwargs: Dict[str, Any]
        :return: Description
        :rtype: Self
        """
       ...

    def get_common_tlds(self) -> set[str]:
        """
        Returns all available TLDS that is valid for validation
        """
        ...

    def get_unwanted_tlds(self) -> set[str]:
        """
        Returns all TLDS that is to be validated against
        
        """
        ...

    def get_config(self) -> HumanticSettings:
        """
        Returns the settings of the class
        """
        ...

    def validate_profile(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates multiple fields of a profile. 
        
        :param data: A dictionary containing any or all of the following keys; name, email, age/date_of_birth
        :type data: Dict[str, Any]
        :return: A dictionary containing result of the validation
        :rtype: Dict[str, Any]
        """
        ...
