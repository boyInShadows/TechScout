import unittest
from urllib.error import URLError
from unittest.mock import patch

from techscout.network import MAX_BYTES, NoRedirects, RemoteError, request


class NetworkTests(unittest.TestCase):
    def test_connection_errors_do_not_expose_request_url(self):
        secret_url = "https://api.telegram.org/bot123456:" + "x" * 35 + "/getMe"
        with patch("techscout.network.build_opener") as opener:
            opener.return_value.open.side_effect = URLError(secret_url)
            with self.assertRaises(RemoteError) as caught:
                request(secret_url)
        self.assertNotIn(secret_url, str(caught.exception))
        self.assertNotIn("123456", str(caught.exception))

    def test_oversized_payload_is_rejected(self):
        with patch("techscout.network.build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b"x" * (MAX_BYTES + 1)
            with self.assertRaisesRegex(RemoteError, "size limit"):
                request("https://api.github.com/search/repositories")

    def test_redirect_cannot_forward_a_token_or_reach_a_private_host(self):
        with self.assertRaisesRegex(RemoteError, "redirect refused"):
            NoRedirects().redirect_request(None, None, 302, "Found", {}, "http://127.0.0.1/")


if __name__ == "__main__":
    unittest.main()
