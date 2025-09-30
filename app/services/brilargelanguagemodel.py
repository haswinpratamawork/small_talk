import requests
from typing import List, Dict, Any, Optional
from aiohttp import ClientSession
from json import JSONDecodeError
from aiohttp.client_exceptions import ContentTypeError

class BRILargeLanguageModel:
    """
    A client class for interacting with the BRI Large Language Model (LLM) API, allowing both synchronous and asynchronous
    requests to generate responses from the model.

    Attributes:
        url (str): The base URL of the BRI LLM API.
        api_key (str): An API key for authenticating requests to the BRI LLM API.
        proxy (Optional[str]): The proxy URL to route HTTP requests through.
    """
    def __init__(
        self,
        url: str,
        api_key: str,
        proxy: Optional[str] = None
    ) -> None:
        """
        Initializes the LLMClient with the specified API URL and optional proxy.

        Args:
            url (str): The base URL of the BRI LLM API.
            api_key (str): An API key for authenticating requests to the BRI LLM API.
            proxy (Optional[str], optional): The proxy URL to route HTTP requests through.
        """
        self.url = url
        self.api_key = api_key
        self.proxy = proxy
    

    def create_response(
        self,
        messages: List[Dict[str, str]],
        functions: Optional[List[Dict[str, Any]]] = None,
        sampling_params: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Sends a synchronous request to the LLM API to generate a response based on the provided messages,
        optional functions, and sampling parameters.

        Args:
            messages (List[Dict[str, str]]): A list of message dictionaries containing the conversation history.
            functions (Optional[List[Dict[str, Any]]], optional): A list of optional functions the LLM can call.
            sampling_params (Optional[Dict[str, Any]], optional): Optional parameters for response generation, such as temperature or max tokens.

        Returns:
            chat_completion (Optional[Dict[str, Any]]): The response from the LLM API if successful, otherwise raises an exception.

        Raises:
            Exception: If the API returns an error or the request fails.
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": self.api_key
        }

        request_body = {
            "messages": messages,
            "functions": functions,
            "sampling_params": sampling_params,
        }

        # Set up the proxies dictionary if a proxy is provided
        proxies = None
        if self.proxy:
            proxies = {
                "http": self.proxy,
                "https": self.proxy,
            }

        response = requests.post(
            self.url,
            json=request_body,
            headers=headers,
            proxies=proxies,
        )

        if response.status_code == 200:
            response_json = response.json()
            chat_completion = response_json.get("data")
            return chat_completion
        else:
            try:
                response_json = response.json()
                error_message = response_json.get('error_message', 'Unknown error')
                raise Exception(f"Error occurred when calling API ({self.url}): {error_message}")
            except JSONDecodeError:
                error_message = response.text
                raise Exception(f"Error occurred when calling API ({self.url}): {error_message}")
    

    async def async_create_response(
        self,
        messages: List[Dict[str, str]],
        functions: Optional[List[Dict[str, Any]]] = None,
        sampling_params: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Sends an asynchronous request to the LLM API to generate a response based on the provided messages,
        optional functions, and sampling parameters.

        Args:
            messages (List[Dict[str, str]]): A list of message dictionaries containing the conversation history.
            functions (Optional[List[Dict[str, Any]]], optional): A list of optional functions the LLM can call.
            sampling_params (Optional[Dict[str, Any]], optional): Optional parameters for response generation, such as temperature or max tokens.

        Returns:
            chat_completion (Optional[Dict[str, Any]]): The response from the LLM API if successful, otherwise raises an exception.

        Raises:
            Exception: If the API returns an error or the request fails.
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": self.api_key
        }

        request_body = {
            "messages": messages,
            "functions": functions,
            "sampling_params": sampling_params,
        }

        # Prepare the proxy parameter for aiohttp
        proxy = None
        if self.proxy:
            proxy = self.proxy

        async with ClientSession() as session:
            async with session.post(
                url=self.url,
                json=request_body,
                headers=headers,
                proxy=proxy
            ) as response:
                if response.status == 200:
                    response_json = await response.json()
                    chat_completion = response_json.get("data")
                    return chat_completion
                else:
                    try:
                        response_json = await response.json()
                        error_message = response_json.get('error_message', 'Unknown error')
                        raise Exception(f"Error occurred when calling API ({self.url}): {error_message}")
                    except ContentTypeError:
                        error_message = await response.text()
                        raise Exception(f"Error occurred when calling API ({self.url}): {error_message}")
