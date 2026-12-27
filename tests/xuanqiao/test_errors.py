# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import http
import inspect
import mock
import pytest
from xuanqiao import errors
from xuanqiao import intents


class TestShardCloseCode:
    @pytest.mark.parametrize(("code", "expected"), [(1000, True), (1001, True), (4000, False), (4014, False)])
    def test_is_standard_property(self, code, expected):
        assert errors.ShardCloseCode(code).is_standard is expected


class TestComponentStateConflictError:
    @pytest.fixture
    def error(self):
        return errors.ComponentStateConflictError("some reason")

    def test_str(self, error):
        assert str(error) == "some reason"


class TestUnrecognisedEntityError:
    @pytest.fixture
    def error(self):
        return errors.UnrecognisedEntityError("some reason")

    def test_str(self, error):
        assert str(error) == "some reason"


class TestGatewayError:
    @pytest.fixture
    def error(self):
        return errors.GatewayError("some reason")

    def test_str(self, error):
        assert str(error) == "some reason"


class TestGatewayServerClosedConnectionError:
    @pytest.fixture
    def error(self):
        return errors.GatewayServerClosedConnectionError("some reason", 123)

    def test_str(self, error):
        assert str(error) == "Server closed connection with code 123 (some reason)"


class TestHTTPResponseError:
    @pytest.fixture
    def error(self):
        return errors.HTTPResponseError(
            "https://some.url", http.HTTPStatus.BAD_REQUEST, {}, "raw body", "message", 12345
        )

    def test_str(self, error):
        assert str(error) == "Bad Request 400: (12345) 'message' for https://some.url"

    def test_str_when_int_status_code(self, error):
        error.status = 699
        assert str(error) == "Unknown Status 699: (12345) 'message' for https://some.url"

    def test_str_when_message_is_None(self, error):
        error.message = None
        assert str(error) == "Bad Request 400: (12345) 'raw body' for https://some.url"

    def test_str_when_code_is_zero(self, error):
        error.code = 0
        assert str(error) == "Bad Request 400: 'message' for https://some.url"

    def test_str_when_code_is_not_zero(self, error):
        error.code = 100
        assert str(error) == "Bad Request 400: (100) 'message' for https://some.url"


class TestBadRequestError:
    @pytest.fixture
    def error(self):
        return errors.BadRequestError(
            "https://some.url",
            http.HTTPStatus.BAD_REQUEST,
            {},
            "raw body",
            errors={
                "": [{"code": "012", "message": "test error"}],
                "components": {
                    "0": {
                        "_errors": [
                            {"code": "123", "message": "something went wrong"},
                            {"code": "456", "message": "but more things too!"},
                        ]
                    }
                },
                "attachments": {"1": {"_errors": [{"code": "789", "message": "at this point, all wrong!"}]}},
            },
        )

    def test_str(self, error):
        assert str(error) == inspect.cleandoc(
            "\n            Bad Request 400: 'raw body' for https://some.url\n\n            root:\n             - test error\n\n            components.0:\n             - something went wrong\n             - but more things too!\n\n            attachments.1:\n             - at this point, all wrong!\n            "
        )

    def test_str_when_dump_error_errors(self, error):
        with mock.patch.object(errors, "_dump_errors", side_effect=KeyError):
            string = str(error)
        assert string == inspect.cleandoc(
            '\n            Bad Request 400: \'raw body\' for https://some.url\n\n            {\n              "": [\n                {\n                  "code": "012",\n                  "message": "test error"\n                }\n              ],\n              "components": {\n                "0": {\n                  "_errors": [\n                    {\n                      "code": "123",\n                      "message": "something went wrong"\n                    },\n                    {\n                      "code": "456",\n                      "message": "but more things too!"\n                    }\n                  ]\n                }\n              },\n              "attachments": {\n                "1": {\n                  "_errors": [\n                    {\n                      "code": "789",\n                      "message": "at this point, all wrong!"\n                    }\n                  ]\n                }\n              }\n            }\n            '
        )

    def test_str_when_cached(self, error):
        error._cached_str = "ok"
        with mock.patch.object(errors, "_dump_errors") as dump_errors:
            assert str(error) == "ok"
        dump_errors.assert_not_called()

    def test_str_when_no_errors(self, error):
        error.errors = None
        with mock.patch.object(errors, "_dump_errors") as dump_errors:
            assert str(error) == "Bad Request 400: 'raw body' for https://some.url"
        dump_errors.assert_not_called()


class TestRateLimitTooLongError:
    @pytest.fixture
    def error(self):
        return errors.RateLimitTooLongError(
            route="some route", is_global=False, retry_after=0, max_retry_after=60, reset_at=0, limit=0, period=0
        )

    def test_remaining(self, error):
        assert error.remaining == 0

    def test_str(self, error):
        assert (
            str(error)
            == "The request has been rejected, as you would be waiting for more than the max retry-after (60) on route 'some route' [is_global=False]"
        )


class TestBulkDeleteError:
    @pytest.fixture
    def error(self):
        return errors.BulkDeleteError(range(10))

    def test_str(self, error):
        assert str(error) == "Error encountered when bulk deleting messages (10 messages deleted)"


class TestSearchNotIndexedError:
    def test_str(self):
        error = errors.SearchNotIndexedError(documents_indexed=100, retry_after=2.0)
        assert str(error) == "The search index is not yet available, retry after 2.0s [documents_indexed=100]"


class TestMissingIntentError:
    @pytest.fixture
    def error(self):
        return errors.MissingIntentError(intents.Intents.GUILD_MEMBERS | intents.Intents.GUILD_EMOJIS)

    def test_str(self, error):
        assert str(error) == "You are missing the following intent(s): GUILD_EMOJIS, GUILD_MEMBERS"
