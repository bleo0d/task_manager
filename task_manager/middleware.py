import logging
import time

http_logger = logging.getLogger('http')


class HTTPLoggingMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        start_time = time.time()

        response = self.get_response(request)

        duration = time.time() - start_time

        http_logger.info(
            '%s %s | Status: %s | Time: %.3f sec',
            request.method,
            request.path,
            response.status_code,
            duration
        )

        return response