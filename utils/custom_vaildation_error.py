from rest_framework.exceptions import APIException

class CustomValidationError(APIException):
    def __init__(self, detail=None, status_code=None):
        if status_code is not None:
            self.status_code = status_code
        self.detail = detail
        super().__init__(detail, code=None)

def raise_custom_error(detail, status_code):
    raise CustomValidationError(detail=detail, status_code=status_code)

ERROR_MESSAGES = {
    400: "Bad Request. Please check the content type and URL encoding.",
    401: "Unauthorized. Access Token is missing, invalid, or expired.",
    403: "Forbidden. You don't have permission to access this resource.",
    404: "Not Found. The resource could not be found.",
    409: "Conflict. The resource is already updated with the same data.",
    422: "Unprocessable Entity. Missing or invalid parameters.",
    429: "Too Many Requests. You have exceeded the API request limit.",
    500: "Internal Server Error. Please try again later.",
    503: "Service Unavailable. The server is currently unavailable.",
    504: "Gateway Timeout. The request timed out."
}
