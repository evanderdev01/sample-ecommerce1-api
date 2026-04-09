from rest_framework.response import Response


def base_response_error(message: str, status: int):
    return Response(
        data={
            "error": {
                "message": message,
                "code": status
            },
        },
        status=status
    )
