import argparse
import asyncio
import json
import time
import zlib
from typing import Any

from aiohttp import WSMsgType, web

BOT_USER = {
    "id": "100000000000000001",
    "username": "BenchBot",
    "discriminator": "0",
    "global_name": "BenchBot",
    "avatar": None,
    "bot": True,
    "system": False,
    "mfa_enabled": False,
    "banner": None,
    "accent_color": None,
    "locale": "en-US",
    "verified": True,
    "email": None,
    "flags": 0,
    "premium_type": 0,
    "public_flags": 0,
}
OTHER_USER = {
    "id": "100000000000000002",
    "username": "BenchUser",
    "discriminator": "0",
    "global_name": "BenchUser",
    "avatar": None,
    "bot": False,
    "system": False,
    "public_flags": 0,
}
GUILD_ID = "200000000000000001"
CHANNEL_ID = "400000000000000001"
APP_ID = "300000000000000001"
TOKEN = "MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus"

APPLICATION = {
    "id": APP_ID,
    "name": "BenchBot",
    "icon": None,
    "description": "Benchmark bot",
    "summary": "",
    "bot": BOT_USER,
    "bot_public": True,
    "bot_require_code_grant": False,
    "owner": BOT_USER,
    "verify_key": "a" * 64,
    "team": None,
    "flags": 282624,
    "flags_new": "282624",
    "approximate_guild_count": 1,
    "approximate_user_install_count": 0,
    "integration_types_config": {},
    "tags": [],
}

GUILD_CREATE = {
    "id": GUILD_ID,
    "name": "Bench Guild",
    "icon": None,
    "splash": None,
    "discovery_splash": None,
    "owner_id": BOT_USER["id"],
    "afk_channel_id": None,
    "afk_timeout": 300,
    "verification_level": 0,
    "default_message_notifications": 0,
    "explicit_content_filter": 0,
    "roles": [
        {
            "id": GUILD_ID,
            "name": "@everyone",
            "permissions": "104324673",
            "position": 0,
            "color": 0,
            "colors": {"primary_color": 0, "secondary_color": None, "tertiary_color": None},
            "hoist": False,
            "managed": False,
            "mentionable": False,
            "flags": 0,
        }
    ],
    "emojis": [],
    "features": [],
    "mfa_level": 0,
    "application_id": None,
    "system_channel_id": None,
    "system_channel_flags": 0,
    "rules_channel_id": None,
    "vanity_url_code": None,
    "description": None,
    "banner": None,
    "premium_tier": 0,
    "premium_subscription_count": 0,
    "preferred_locale": "en-US",
    "public_updates_channel_id": None,
    "safety_alerts_channel_id": None,
    "joined_at": "2026-01-01T00:00:00+00:00",
    "max_members": 100,
    "nsfw_level": 0,
    "stickers": [],
    "premium_progress_bar_enabled": False,
    "members": [
        {
            "user": BOT_USER,
            "nick": None,
            "avatar": None,
            "roles": [],
            "joined_at": "2026-01-01T00:00:00+00:00",
            "deaf": False,
            "mute": False,
            "flags": 0,
            "pending": False,
            "permissions": "104324673",
        },
        {
            "user": OTHER_USER,
            "nick": None,
            "avatar": None,
            "roles": [],
            "joined_at": "2026-01-01T00:00:00+00:00",
            "deaf": False,
            "mute": False,
            "flags": 0,
            "pending": False,
        },
    ],
    "channels": [
        {
            "id": CHANNEL_ID,
            "type": 0,
            "guild_id": GUILD_ID,
            "name": "general",
            "position": 0,
            "permission_overwrites": [],
            "nsfw": False,
            "parent_id": None,
            "rate_limit_per_user": 0,
            "topic": None,
            "last_message_id": None,
        }
    ],
    "threads": [],
    "presences": [],
    "voice_states": [],
    "stage_instances": [],
    "guild_scheduled_events": [],
    "member_count": 2,
    "large": False,
    "unavailable": False,
}

READY = {
    "v": 10,
    "user": BOT_USER,
    "guilds": [{"id": GUILD_ID, "unavailable": True}],
    "session_id": "bench-session",
    "resume_gateway_url": "ws://127.0.0.1:{port}/gateway",
    "shard": [0, 1],
    "application": APPLICATION,
}


def json_response(payload: Any, *, status: int = 200, headers: dict[str, str] | None = None) -> web.Response:
    merged = {"Content-Type": "application/json"}
    if headers:
        merged.update(headers)
    return web.Response(
        body=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
        status=status,
        headers=merged,
    )


def make_message(i: int) -> dict[str, Any]:
    return {
        "id": str(500000000000000000 + i),
        "channel_id": CHANNEL_ID,
        "guild_id": GUILD_ID,
        "author": OTHER_USER,
        "member": {
            "user": OTHER_USER,
            "nick": None,
            "avatar": None,
            "roles": [],
            "joined_at": "2026-01-01T00:00:00+00:00",
            "deaf": False,
            "mute": False,
            "flags": 0,
            "pending": False,
        },
        "content": f"benchmark message {i}",
        "timestamp": "2026-01-01T00:00:00+00:00",
        "edited_timestamp": None,
        "tts": False,
        "mention_everyone": False,
        "mentions": [],
        "mention_roles": [],
        "attachments": [],
        "embeds": [
            {
                "title": "Benchmark embed",
                "description": "A representative embed payload",
                "type": "rich",
                "color": 5793266,
                "fields": [
                    {"name": "field", "value": "value", "inline": True},
                ],
            }
        ],
        "pinned": False,
        "type": 0,
        "flags": 0,
    }


def make_member_update(i: int) -> dict[str, Any]:
    return {
        "guild_id": GUILD_ID,
        "roles": [],
        "user": OTHER_USER,
        "nick": f"nick-{i}",
        "avatar": None,
        "banner": None,
        "joined_at": "2026-01-01T00:00:00+00:00",
        "premium_since": None,
        "deaf": False,
        "mute": False,
        "flags": 0,
        "pending": False,
        "communication_disabled_until": None,
    }


def make_interaction(i: int) -> dict[str, Any]:
    return {
        "id": str(600000000000000000 + i),
        "application_id": APP_ID,
        "type": 2,
        "data": {
            "id": "700000000000000001",
            "name": "bench",
            "type": 1,
            "options": [{"name": "text", "type": 3, "value": f"hello-{i}"}],
        },
        "guild_id": GUILD_ID,
        "channel_id": CHANNEL_ID,
        "member": {
            "user": OTHER_USER,
            "roles": [],
            "premium_since": None,
            "permissions": "104324673",
            "pending": False,
            "nick": None,
            "mute": False,
            "joined_at": "2026-01-01T00:00:00+00:00",
            "deaf": False,
            "avatar": None,
            "flags": 0,
            "communication_disabled_until": None,
        },
        "token": f"bench-token-{i}",
        "version": 1,
        "app_permissions": "104324673",
        "locale": "en-US",
        "guild_locale": "en-US",
        "channel": {
            "id": CHANNEL_ID,
            "type": 0,
            "guild_id": GUILD_ID,
            "name": "general",
            "permissions": "104324673",
        },
        "entitlements": [],
        "authorizing_integration_owners": {"0": GUILD_ID},
        "context": 0,
        "attachment_size_limit": 8388608,
    }


class MockDiscord:
    def __init__(self, scenario: str, count: int, ready_delay: float = 0.35):
        self.scenario = scenario
        self.count = count
        self.ready_delay = ready_delay
        self.port = 0
        self.ws: web.WebSocketResponse | None = None
        self.sent_count = 0
        self.callback_count = 0
        self.callback_messages: dict[str, dict[str, Any]] = {}
        self.rest_requests = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.done = asyncio.Event()

    def base_headers(self, remaining: int = 1000) -> dict[str, str]:
        return {
            "X-RateLimit-Limit": "1000",
            "X-RateLimit-Remaining": str(remaining),
            "X-RateLimit-Reset": str(time.time() + 1.0),
            "X-RateLimit-Reset-After": "1.0",
            "X-RateLimit-Bucket": "bench-bucket",
            "Via": "1.1 google",
        }

    async def users_me(self, request: web.Request) -> web.Response:
        return json_response(BOT_USER, headers=self.base_headers())

    async def application_me(self, request: web.Request) -> web.Response:
        return json_response(APPLICATION, headers=self.base_headers())

    async def gateway(self, request: web.Request) -> web.Response:
        payload = {
            "url": f"ws://127.0.0.1:{self.port}/gateway",
            "shards": 1,
            "session_start_limit": {
                "total": 1000,
                "remaining": 999,
                "reset_after": 14400000,
                "max_concurrency": 1,
            },
        }
        return json_response(payload, headers=self.base_headers())

    async def gateway_plain(self, request: web.Request) -> web.Response:
        return json_response({"url": f"ws://127.0.0.1:{self.port}/gateway"}, headers=self.base_headers())

    async def interaction_callback(self, request: web.Request) -> web.Response:
        raw = await request.read()
        self.callback_count += 1
        self.end_time = time.perf_counter()
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except Exception:
            body = {}
        data = body.get("data") if isinstance(body, dict) else None
        self.callback_messages[request.match_info["token"]] = {
            "interaction_id": request.match_info["id"],
            "type": body.get("type", 4) if isinstance(body, dict) else 4,
            "content": (data or {}).get("content", "") if isinstance(data, dict) else "",
            "flags": (data or {}).get("flags", 0) if isinstance(data, dict) else 0,
        }
        if request.query.get("with_response", "").lower() in {"true", "1"}:
            payload = {
                "interaction": {
                    "id": request.match_info["id"],
                    "type": 2,
                    "response_message_loading": False,
                    "response_message_ephemeral": False,
                },
                "resource": {"type": 4},
            }
            return json_response(payload, status=200)
        return web.Response(status=204)

    async def webhook_message(self, request: web.Request) -> web.Response:
        token = request.match_info["token"]
        stored = self.callback_messages.get(token, {})
        index = sum(ord(c) for c in token) % 100000
        if request.method == "DELETE":
            return web.Response(status=204)
        message = make_message(index)
        message["id"] = str(800000000000000000 + index)
        message["author"] = BOT_USER
        message["content"] = stored.get("content", "")
        message["embeds"] = []
        message["flags"] = stored.get("flags", 0)
        message["interaction"] = {
            "id": stored.get("interaction_id", "600000000000000000"),
            "type": 2,
            "name": "bench",
            "user": OTHER_USER,
            "member": {
                "roles": [],
                "premium_since": None,
                "permissions": "104324673",
                "pending": False,
                "nick": None,
                "mute": False,
                "joined_at": "2026-01-01T00:00:00+00:00",
                "deaf": False,
                "avatar": None,
                "flags": 0,
                "communication_disabled_until": None,
            },
        }
        return json_response(message, headers=self.base_headers())

    async def create_message(self, request: web.Request) -> web.Response:
        body = await request.read()
        self.rest_requests += 1
        if self.scenario == "rest":
            # Generous bucket headers (so throughput is not throttled) plus a periodic 429 so
            # every client has to exercise retry handling at least twice per 200 requests.
            remaining = max(1, 500 - (self.rest_requests % 500))
            headers = {
                "X-RateLimit-Limit": "500",
                "X-RateLimit-Remaining": str(remaining),
                "X-RateLimit-Reset": str(time.time() + 0.05),
                "X-RateLimit-Reset-After": "0.05",
                "X-RateLimit-Bucket": "bench-rest",
                "Via": "1.1 google",
            }
            if self.rest_requests % 100 == 0:
                return json_response(
                    {"message": "You are being rate limited.", "retry_after": 0.02, "global": False},
                    status=429,
                    headers={
                        **headers,
                        "X-RateLimit-Remaining": "0",
                        "Retry-After": "0.02",
                        "Via": "1.1 google",
                        "X-RateLimit-Scope": "user",
                    },
                )
            return json_response({**make_message(self.rest_requests), "content": body.decode()}, headers=headers)
        return json_response(make_message(self.rest_requests), headers=self.base_headers())

    async def ws_handler(self, request: web.Request) -> web.WebSocketResponse:
        ws = web.WebSocketResponse(autoping=True, max_msg_size=0)
        await ws.prepare(request)
        self.ws = ws
        compress_mode = request.query.get("compress")
        compressor = zlib.compressobj() if compress_mode == "zlib-stream" else None
        zstd_compressor = None
        if compress_mode == "zstd-stream":
            from compression import zstd

            zstd_compressor = zstd.ZstdCompressor()
        send_lock = asyncio.Lock()

        async def send_payload(payload: dict[str, Any]) -> None:
            async with send_lock:
                raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                if compressor is not None:
                    data = compressor.compress(raw) + compressor.flush(zlib.Z_SYNC_FLUSH)
                    await ws.send_bytes(data)
                elif zstd_compressor is not None:
                    data = zstd_compressor.compress(raw) + zstd_compressor.flush(zstd_compressor.FLUSH_BLOCK)
                    await ws.send_bytes(data)
                else:
                    await ws.send_str(raw.decode("utf-8"))

        await send_payload({"op": 10, "s": None, "t": None, "d": {"heartbeat_interval": 45000}})
        seq = 0
        async for msg in ws:
            if msg.type is WSMsgType.TEXT:
                payload = json.loads(msg.data)
            elif msg.type is WSMsgType.BINARY:
                raw = msg.data
                try:
                    payload = json.loads(raw.decode("utf-8"))
                except Exception:
                    payload = json.loads(zlib.decompress(raw).decode("utf-8"))
            else:
                continue
            op = payload.get("op")
            if op == 1:
                await send_payload({"op": 11, "s": None, "t": None, "d": None})
            elif op == 2:
                seq += 1
                ready = dict(READY)
                ready["resume_gateway_url"] = f"ws://127.0.0.1:{self.port}/gateway"
                await send_payload({"op": 0, "s": seq, "t": "READY", "d": ready})
                seq += 1
                await send_payload({"op": 0, "s": seq, "t": "GUILD_CREATE", "d": GUILD_CREATE})
                asyncio.create_task(self.run_burst(send_payload))
            elif op == 6:
                seq += 1
                await send_payload({"op": 0, "s": seq, "t": "RESUMED", "d": {}})
        return ws

    async def run_burst(self, send_payload: Any) -> None:
        await asyncio.sleep(self.ready_delay)
        self.start_time = time.perf_counter()
        for i in range(self.count):
            seq = 1000 + i
            if self.scenario == "messages":
                payload = {"op": 0, "s": seq, "t": "MESSAGE_CREATE", "d": make_message(i)}
            elif self.scenario == "members":
                payload = {"op": 0, "s": seq, "t": "GUILD_MEMBER_UPDATE", "d": make_member_update(i)}
            elif self.scenario == "commands":
                payload = {"op": 0, "s": seq, "t": "INTERACTION_CREATE", "d": make_interaction(i)}
            else:
                break
            await send_payload(payload)
            self.sent_count += 1
            if i % 100 == 99:
                await asyncio.sleep(0)
        self.end_time = time.perf_counter()
        self.done.set()

    async def empty_list(self, request: web.Request) -> web.Response:
        return json_response([], headers=self.base_headers())

    async def application_emojis(self, request: web.Request) -> web.Response:
        return json_response({"items": []}, headers=self.base_headers())

    async def app_commands(self, request: web.Request) -> web.Response:
        if request.method == "GET":
            return json_response([], headers=self.base_headers())
        body = await request.json()
        items = body if isinstance(body, list) else [body]
        out = []
        for index, item in enumerate(items):
            payload = dict(item)
            payload.setdefault("id", str(700000000000000000 + index))
            payload.setdefault("type", 1)
            payload.setdefault("application_id", request.match_info.get("application_id", APP_ID))
            payload.setdefault("version", "1")
            out.append(payload)
        return json_response(out if isinstance(body, list) else out[0], headers=self.base_headers())


    async def stats(self, request: web.Request) -> web.Response:
        return json_response(
            {
                "sent": self.sent_count,
                "callbacks": self.callback_count,
                "rest_requests": self.rest_requests,
                "done": self.done.is_set(),
            }
        )


def build_app(server: MockDiscord) -> web.Application:
    app = web.Application()
    app.router.add_get("/api/v10/users/@me", server.users_me)
    app.router.add_get("/api/v10/applications/@me", server.application_me)
    app.router.add_get("/api/v10/oauth2/applications/@me", server.application_me)
    app.router.add_get("/api/v10/gateway", server.gateway_plain)
    app.router.add_get("/api/v10/gateway/bot", server.gateway)
    app.router.add_route("*", "/api/v10/applications/{application_id}/guilds/{guild_id}/commands", server.app_commands)
    app.router.add_get("/api/v10/soundboard-default-sounds", server.empty_list)
    app.router.add_get("/api/v10/applications/{application_id}/emojis", server.application_emojis)
    app.router.add_route("*", "/api/v10/applications/{application_id}/commands", server.app_commands)
    app.router.add_post("/api/v10/interactions/{id}/{token}/callback", server.interaction_callback)
    app.router.add_route("*", "/api/v10/webhooks/{application_id}/{token}/messages/{message_id}", server.webhook_message)
    app.router.add_post("/api/v10/channels/{channel_id}/messages", server.create_message)
    app.router.add_get("/__stats", server.stats)
    app.router.add_get("/gateway", server.ws_handler)
    return app


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--scenario", default="messages")
    parser.add_argument("--count", type=int, default=1000)
    args = parser.parse_args()
    state = MockDiscord(args.scenario, args.count)
    app = build_app(state)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", args.port)
    await site.start()
    state.port = site._server.sockets[0].getsockname()[1]
    print(json.dumps({"port": state.port}), flush=True)
    try:
        await asyncio.Event().wait()
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
